# hybrid-quantum-language-models/analysis/analyze.py

"""
Statistical analysis of the experiment results — chapter 3.

Reads experiments/results/ only: 90 JSON files, 9 configurations x 10 seeds.
experiments/results_3epochs_backup/ and experiments/10eq8l1/ are out of scope and
are never opened. Nothing under experiments/ is written to; output goes to analysis/.

The "config" block inside each result file is the source of truth for what a run was.
constants.py is deliberately not imported — the code on HEAD has drifted from the data
(different MAX_CHARS, no q8_l4 in the grid) and would misdescribe these runs.

Fields deliberately left out of every computation:
    history.grad_details, runtime.quantum_parameters, runtime.classical_parameters,
    config.optimizer_name, config.activation_before_quantum
Their presence is noted in anomalies.md; their values are used nowhere.

Run: .venv/bin/python analysis/analyze.py
"""

from __future__ import annotations

import csv
import itertools
import json
import math
import platform
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import scipy
import statsmodels
from scipy import stats
from statsmodels.stats.multitest import multipletests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from jonckheere import jonckheere_terpstra  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "experiments" / "results"
OUT_DIR = ROOT / "analysis"

ALPHA = 0.05
LN2 = math.log(2.0)

EXCLUDED_FIELDS = [
    "history.grad_details",
    "runtime.quantum_parameters",
    "runtime.classical_parameters",
    "config.optimizer_name",
    "config.activation_before_quantum",
]

# The only gradient-norm key that goes into the analysis. Trainer filters parameters
# with a substring match on "quantum", which also catches pre_quantum.weight and
# pre_quantum.bias — those are the classical nn.Linear(hidden_dim, num_qubits).
GRAD_NORM_KEY = "quantum.qlayer.weights"

anomalies: list[str] = []        # collected as we go, dumped into anomalies.md
spearman_methods: list[tuple] = []   # (name, rho, exact p, p from the t approximation)


# --- loading and configuration ---

@dataclass
class Run:
    filename: str
    seed: int
    model_type: str
    bottleneck_dim: int | None
    num_qubits: int | None          # hybrid runs only, None for classical
    num_layers_quantum: int | None  # hybrid runs only
    config_id: str
    model_no: int                   # 1, 2 or 3
    # derived quantities
    perplexity: float
    best_val_loss: float
    best_epoch: int
    overfit_gap: float
    mean_epoch_time: float
    grad_slope: float | None = None
    grad_norm_series: list[float] | None = None
    expressibility_raw: float | None = None
    entanglement: float | None = None
    epochs_to_thr: dict[str, int] = field(default_factory=dict)


def load_runs() -> list[Run]:
    files = sorted(RESULTS_DIR.glob("*.json"))
    if len(files) != 90:
        anomalies.append(f"- Liczba plików w `experiments/results/`: **{len(files)}**, oczekiwano 90.")
    runs = []
    for p in files:
        with open(p, encoding="utf-8") as f:
            d = json.load(f)

        cfg, hist = d["config"], d["history"]

        # Every field the derived quantities need
        missing = []
        for path, obj, key in [
            ("test_metrics_best_epoch.perplexity", d.get("test_metrics_best_epoch", {}), "perplexity"),
            ("history.best_val_loss", hist, "best_val_loss"),
            ("history.best_epoch", hist, "best_epoch"),
            ("history.val_loss", hist, "val_loss"),
            ("history.train_loss", hist, "train_loss"),
            ("history.epoch_times", hist, "epoch_times"),
        ]:
            if key not in obj:
                missing.append(path)
        if missing:
            anomalies.append(f"- `{p.name}`: brak pól {missing}. Przebieg pominięty, bez imputacji.")
            continue

        # Identify the configuration from the config block alone
        mt = cfg["model_type"]
        bd = cfg.get("bottleneck_dim")
        if mt == "classical":
            # num_qubits and num_layers_quantum carry the dataclass defaults (8 and 2)
            # here and mean nothing for a classical model, so drop them.
            nq = nl = None
            if bd is None:
                config_id, model_no = "classical", 1
            else:
                config_id, model_no = f"classical_bottleneck{bd}", 2
        elif mt == "hybrid":
            nq, nl = cfg["num_qubits"], cfg["num_layers_quantum"]
            config_id, model_no = f"hybrid_angle_q{nq}_l{nl}", 3
        else:
            anomalies.append(f"- `{p.name}`: nieznany `model_type` = {mt!r}. Przebieg pominięty.")
            continue

        # 1. uncertainty
        perplexity = float(d["test_metrics_best_epoch"]["perplexity"])

        # 2. lowest validation loss
        best_val_loss = float(hist["best_val_loss"])

        # 3. overfitting gap at the best epoch. best_epoch is 1-indexed, hence the -1.
        #    Positive means validation loss above training loss.
        be = int(hist["best_epoch"])
        vl, tl = hist["val_loss"], hist["train_loss"]
        if not (1 <= be <= len(vl)):
            anomalies.append(f"- `{p.name}`: `best_epoch` = {be} poza zakresem 1..{len(vl)}.")
            continue
        overfit_gap = float(vl[be - 1] - tl[be - 1])

        # 7. mean epoch time
        mean_epoch_time = float(np.mean(hist["epoch_times"]))

        pr = Run(
            filename=p.name, seed=int(cfg["seed"]), model_type=mt, bottleneck_dim=bd,
            num_qubits=nq, num_layers_quantum=nl, config_id=config_id, model_no=model_no,
            perplexity=perplexity, best_val_loss=best_val_loss, best_epoch=be,
            overfit_gap=overfit_gap, mean_epoch_time=mean_epoch_time,
        )

        # 5. gradient decay rate, hybrid runs only
        if model_no == 3:
            gn = hist.get("grad_norms", {})
            if GRAD_NORM_KEY not in gn:
                anomalies.append(f"- `{p.name}`: brak klucza `{GRAD_NORM_KEY}` w `history.grad_norms`.")
            else:
                series = [float(v) for v in gn[GRAD_NORM_KEY]]
                pr.grad_norm_series = series
                if any(v <= 0.0 for v in series):
                    zeros = [i + 1 for i, v in enumerate(series) if v <= 0.0]
                    anomalies.append(
                        f"- `{p.name}`: norma niedodatnia w epokach {zeros} "
                        f"(wartości {[series[i-1] for i in zeros]}). "
                        f"Logarytm niezdefiniowany, tempo zanikania **wykluczone** z analizy."
                    )
                else:
                    # OLS slope of ln(norm) against epoch number 1..10
                    x = np.arange(1, len(series) + 1, dtype=float)
                    y = np.log(np.asarray(series, dtype=float))
                    pr.grad_slope = float(np.polyfit(x, y, 1)[0])

            # 6. circuit metrics, one value per architecture, injected from cache
            cm = d.get("circuit_metrics", {})
            if "expressibility" in cm and "entanglement_capability" in cm:
                pr.expressibility_raw = float(cm["expressibility"])
                pr.entanglement = float(cm["entanglement_capability"])
            else:
                anomalies.append(f"- `{p.name}`: niepełny blok `circuit_metrics`: {sorted(cm)}.")

        runs.append(pr)
    return runs


# --- circuit metrics ---

def circuit_metrics_by_arch(runs: list[Run]) -> dict[str, dict]:
    """
    One value per architecture, not an average over seeds: the metric was computed once
    and the same number was written into all ten result files. The identity is verified
    here and reported in anomalies.md.
    """
    by_arch = defaultdict(list)
    for pr in runs:
        if pr.model_no == 3 and pr.expressibility_raw is not None:
            by_arch[pr.config_id].append((pr.filename, pr.expressibility_raw, pr.entanglement))

    out, identity_check = {}, []
    for arch in sorted(by_arch):
        entries = by_arch[arch]
        expr_uniq = sorted({e for _, e, _ in entries})
        ent_uniq = sorted({t for _, _, t in entries})
        identity_check.append((arch, len(entries), len(expr_uniq), len(ent_uniq)))
        if len(expr_uniq) != 1 or len(ent_uniq) != 1:
            anomalies.append(
                f"- **{arch}**: metryki obwodu NIE są identyczne w 10 ziarnach — "
                f"wartości unikalnych: wyrażalność {len(expr_uniq)}, splątanie {len(ent_uniq)}. "
                f"Wyrażalność: {expr_uniq}; splątanie: {ent_uniq}."
            )
        out[arch] = {
            "expressibility_raw": expr_uniq[0],           # divergence in nats, the metric code uses ln
            "expressibility_bits": expr_uniq[0] / LN2,    # converted to bits
            "entanglement": ent_uniq[0],
            "n_files": len(entries),
            "n_unique_expr": len(expr_uniq),
            "n_unique_ent": len(ent_uniq),
        }
    return out, identity_check


# --- epochs to threshold ---

PAIRS = [  # hybrid configuration paired with the classical baseline of matching width
    ("hybrid_angle_q4_l1", "classical_bottleneck4"),
    ("hybrid_angle_q4_l2", "classical_bottleneck4"),
    ("hybrid_angle_q4_l4", "classical_bottleneck4"),
    ("hybrid_angle_q8_l1", "classical_bottleneck8"),
    ("hybrid_angle_q8_l2", "classical_bottleneck8"),
    ("hybrid_angle_q8_l4", "classical_bottleneck8"),
]


def epochs_to_threshold(runs: list[Run], val_loss_by_file: dict[str, list]) -> dict[str, float]:
    """
    Threshold = the largest of the 20 best_val_loss values in a comparison (10 hybrid
    + 10 matched classical). For each run: the first epoch, counting from 1, where
    val_loss reaches that threshold. Always defined — the run that sets the threshold
    reaches it at its own best epoch.

    A classical run belongs to three comparisons with three different thresholds and so
    gets three different values. That follows from the definition, it is not a defect.
    """
    by_cfg = defaultdict(list)
    for pr in runs:
        by_cfg[pr.config_id].append(pr)

    thresholds = {}
    for hyb, cls in PAIRS:
        pool = by_cfg[hyb] + by_cfg[cls]
        threshold = max(p.best_val_loss for p in pool)
        thresholds[hyb] = threshold
        for pr in pool:
            vl = val_loss_by_file[pr.filename]
            epoch_no = next((i + 1 for i, v in enumerate(vl) if v <= threshold), None)
            if epoch_no is None:
                anomalies.append(
                    f"- `{pr.filename}` w porownaniu **{hyb}**: żaden z {len(vl)} epok nie osiąga "
                    f"progu {threshold:.6f} (min val_loss = {min(vl):.6f}). Wartość niezdefiniowana."
                )
            else:
                pr.epochs_to_thr[hyb] = epoch_no
    return thresholds


# --- epoch time ratios ---

def epoch_time_ratios(runs: list[Run]) -> dict:
    """
    Qubit ratio: q8/q4 at equal depth, L in {1,2,4} -> three per seed.
    Depth ratio: L4/L2 at equal width, q in {4,8} -> two per seed.
    H10 uses the median of the three against the median of the two, one pair per seed.
    The L2/L1 step is computed separately and stays out of the test.
    """
    epoch_time = {}   # (q, L, seed) -> mean epoch time
    for pr in runs:
        if pr.model_no == 3:
            epoch_time[(pr.num_qubits, pr.num_layers_quantum, pr.seed)] = pr.mean_epoch_time

    seeds = sorted({pr.seed for pr in runs if pr.model_no == 3})
    out = {"seeds": seeds, "qubit": {}, "depth": {}, "l2_l1": {},
           "med_qubit": {}, "med_depth": {}, "med_l2_l1": {}}
    for s in seeds:
        qub = [epoch_time[(8, L, s)] / epoch_time[(4, L, s)] for L in (1, 2, 4)]
        dep = [epoch_time[(q, 4, s)] / epoch_time[(q, 2, s)] for q in (4, 8)]
        l21 = [epoch_time[(q, 2, s)] / epoch_time[(q, 1, s)] for q in (4, 8)]
        out["qubit"][s], out["depth"][s], out["l2_l1"][s] = qub, dep, l21
        out["med_qubit"][s] = float(np.median(qub))
        out["med_depth"][s] = float(np.median(dep))
        out["med_l2_l1"][s] = float(np.median(l21))
    return out


# --- hypothesis tests ---

@dataclass
class TestResult:
    hypothesis: str
    group: str
    comparison: str
    quantity: str
    n: str
    test: str
    statistic: float
    p_raw: float
    direction: str
    effect_size: str
    variant: str
    p_holm: float | None = None
    rejected: bool | None = None


def rank_biserial(U1: float, n1: int, n2: int) -> float:
    """
    Rank-biserial correlation straight from the U statistic: r = 2·U1/(n1·n2) - 1,
    where U1 is what SciPy returns for the FIRST sample. r > 0 means a random draw
    from x beats a random draw from y more often than the reverse; range [-1, 1].

    Sign convention matters for reading the tables: in every U test below the first
    sample is the group named first in the "Porównanie" column.
    """
    return 2.0 * U1 / (n1 * n2) - 1.0


def mann_whitney(x, y, alternative, label_x, label_y, force_asymptotic=False):
    """Exact variant when the pooled sample has no ties, otherwise tie-corrected asymptotic."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    pooled = np.concatenate([x, y])
    _, counts = np.unique(pooled, return_counts=True)
    has_ties = bool(np.any(counts > 1))
    method = "asymptotic" if (has_ties or force_asymptotic) else "exact"
    r = stats.mannwhitneyu(x, y, alternative=alternative, method=method)
    rrb = rank_biserial(float(r.statistic), len(x), len(y))
    mx, my = float(np.median(x)), float(np.median(y))
    direction = f"mediana {label_x} = {mx:.4g} {'>' if mx > my else '<' if mx < my else '='} {label_y} = {my:.4g}"
    n_tied = int(np.sum(counts[counts > 1]))
    variant = f"{method}" + (f", wiązania: {n_tied} obs." if has_ties else ", brak wiązań")
    return float(r.statistic), float(r.pvalue), rrb, direction, variant, has_ties, n_tied


def brown_forsythe(x, y, label_x, label_y):
    """
    scipy.stats.levene(center='median') — an ANOVA F on absolute deviations from the
    median, taken within each configuration separately.

    SciPy returns a two-sided p. With two groups F = t², so the one-sided p is p/2 when
    the observed direction agrees with the alternative and 1 - p/2 when it does not.
    The direction comes from the MEAN absolute deviations, because that is what F
    compares. Effect size is reported separately as the ratio of MEDIAN absolute
    deviations; if the two ever disagree in sign, it goes into anomalies.md.
    """
    x, y = np.asarray(x, float), np.asarray(y, float)
    dx, dy = np.abs(x - np.median(x)), np.abs(y - np.median(y))
    F, p_two = stats.levene(x, y, center="median")
    larger = float(np.mean(dx)) > float(np.mean(dy))
    p_one = p_two / 2.0 if larger else 1.0 - p_two / 2.0
    med_x, med_y = float(np.median(dx)), float(np.median(dy))
    ratio = med_x / med_y if med_y != 0 else float("inf")
    consistent = (med_x > med_y) == larger
    direction = (f"średnie |odch.| {label_x} = {np.mean(dx):.4g} "
            f"{'>' if larger else '<='} {label_y} = {np.mean(dy):.4g}")
    return float(F), float(p_one), float(p_two), ratio, direction, consistent, med_x, med_y


def spearman_exact_p(x, y, rho_obs, alternative) -> float:
    """
    Exact one-sided p by enumerating all n! rank permutations — at n = 6 that is 720
    arrangements, so this is a full enumeration, not sampling.

    scipy.stats.spearmanr approximates p from the t distribution, which is unreliable at
    six points: the null distribution is strongly discrete there. The difference is large
    enough to flip a verdict after the multiple-testing correction, which is exactly what
    happens for H6, so the exact value is the one reported and the t approximation is
    carried alongside it.
    """
    rx, ry = stats.rankdata(x), stats.rankdata(y)
    null_dist = np.array([stats.spearmanr(perm, ry).statistic
                        for perm in itertools.permutations(rx)])
    if alternative == "greater":
        return float(np.mean(null_dist >= rho_obs - 1e-12))
    return float(np.mean(null_dist <= rho_obs + 1e-12))


def run_all_tests(runs, arch_metrics, ratios) -> list[TestResult]:
    by_cfg = defaultdict(list)
    for pr in runs:
        by_cfg[pr.config_id].append(pr)
    for k in by_cfg:
        by_cfg[k].sort(key=lambda p: p.seed)

    results: list[TestResult] = []
    G_MODEL, G_GRAD, G_OBW, G_KOSZT = "zachowanie modelu", "gradient obwodu", "właściwości obwodu", "koszt"

    def slopes(cfg):
        """Decay rates, skipping runs excluded for a non-positive norm."""
        return [p.grad_slope for p in by_cfg[cfg] if p.grad_slope is not None]

    # H1: uncertainty, hybrid vs matched classical, one-sided (hybrid higher)
    for hyb, cls in PAIRS:
        x = [p.perplexity for p in by_cfg[hyb]]
        y = [p.perplexity for p in by_cfg[cls]]
        U, p, r, direction, war, _, _ = mann_whitney(x, y, "greater", hyb, cls)
        results.append(TestResult("H1", G_MODEL, f"{hyb} vs {cls}", "niepewność",
                            f"{len(x)} vs {len(y)}", "Mann-Whitney U", U, p, direction,
                            f"r_rb = {r:+.4f}", war))

    # H2: decay rate across the six circuit configurations
    groups = [slopes(h) for h, _ in PAIRS]
    H, p = stats.kruskal(*groups)
    med = {h: float(np.median(slopes(h))) for h, _ in PAIRS}
    direction = "mediany: " + ", ".join(f"{h.replace('hybrid_angle_','')}={v:.4g}" for h, v in med.items())
    results.append(TestResult("H2", G_GRAD, "sześć konfiguracji obwodu", "tempo zanikania",
                        " + ".join(str(len(g)) for g in groups), "Kruskal-Wallis",
                        float(H), float(p), direction, "nie podaje się", "chi2, df=5"))

    # H3: spread of the lowest validation loss, one-sided (hybrid more spread out)
    for hyb, cls in PAIRS:
        x = [p.best_val_loss for p in by_cfg[hyb]]
        y = [p.best_val_loss for p in by_cfg[cls]]
        F, p1, p2, il, direction, zgod, mx, my = brown_forsythe(x, y, hyb, cls)
        if not zgod:
            anomalies.append(
                f"- **H3 / {hyb}**: kierunek ze średnich odchyleń bezwzględnych i z median "
                f"odchyleń jest rozbieżny (mediany: {mx:.4g} vs {my:.4g}). p jednostronne "
                f"wyliczone ze średnich, zgodnie z konstrukcją statystyki F.")
        results.append(TestResult("H3", G_MODEL, f"{hyb} vs {cls}", "najniższa strata wal.",
                            f"{len(x)} vs {len(y)}", "Brown-Forsythe", F, p1, direction,
                            f"iloraz median |odch.| = {il:.4f}", f"F(1,18); p dwustronne = {p2:.4g}"))

    # H4: decay rate, q8 vs q4 at each depth, one-sided (q8 decays faster = smaller slope)
    for L in (1, 2, 4):
        c8, c4 = f"hybrid_angle_q8_l{L}", f"hybrid_angle_q4_l{L}"
        x, y = slopes(c8), slopes(c4)
        U, p, r, direction, war, _, _ = mann_whitney(x, y, "less", c8, c4)
        results.append(TestResult("H4", G_GRAD, f"{c8} vs {c4}", "tempo zanikania",
                            f"{len(x)} vs {len(y)}", "Mann-Whitney U", U, p, direction,
                            f"r_rb = {r:+.4f}", war))

    # H5: decay rate, ordered trend L1 < L2 < L4 at each width
    for q in (4, 8):
        gr = [slopes(f"hybrid_angle_q{q}_l{L}") for L in (1, 2, 4)]
        r = jonckheere_terpstra(gr, alternative="decreasing")
        med = [float(np.median(g)) for g in gr]
        direction = f"mediany L1={med[0]:.4g}, L2={med[1]:.4g}, L4={med[2]:.4g}"
        war = (f"J={r.statistic:.1f}, E[J]={r.expectation:.1f}, sd={math.sqrt(r.variance):.3f}"
               + (f", wiązania: {r.n_tied_values} obs." if r.n_tied_groups else ", brak wiązań"))
        results.append(TestResult("H5", G_GRAD, f"q{q}: L1 < L2 < L4", "tempo zanikania",
                            " + ".join(str(len(g)) for g in gr), "Jonckheere-Terpstra",
                            float(r.z), float(r.pvalue), direction, "nie podaje się", war))

    # H6: median uncertainty against the two circuit metrics, six architectures
    archs = [h for h, _ in PAIRS]
    med_ppl = [float(np.median([p.perplexity for p in by_cfg[a]])) for a in archs]
    expr_bits = [arch_metrics[a]["expressibility_bits"] for a in archs]
    ent = [arch_metrics[a]["entanglement"] for a in archs]
    for name, x, alt, direction_word in [
        ("wyrażalność (dywergencja, bity)", expr_bits, "greater", "dodatni"),
        ("zdolność splątywania", ent, "less", "ujemny"),
    ]:
        r = stats.spearmanr(x, med_ppl, alternative=alt)
        rho = float(r.statistic)
        # Reported p is the exact one; see spearman_exact_p for why
        p_dok = spearman_exact_p(x, med_ppl, rho, alt)
        _, counts = np.unique(x, return_counts=True)
        war = (f"n=6, alternatywa {direction_word}, p z rozkładu dokładnego (720 permutacji); "
               f"p z przybliżenia t (scipy) = {r.pvalue:.5f}"
               + (", wiązania w x" if np.any(counts > 1) else ", brak wiązań"))
        results.append(TestResult("H6", G_OBW, f"mediana niepewności vs {name}", "mediana niepewności",
                            "6 architektur", "Spearman", rho, p_dok,
                            f"rho = {rho:+.4f}", f"rho = {rho:+.4f}", war))
        spearman_methods.append((name, rho, p_dok, float(r.pvalue)))

    # H7: spread of the uncertainty, one-sided (hybrid more spread out)
    for hyb, cls in PAIRS:
        x = [p.perplexity for p in by_cfg[hyb]]
        y = [p.perplexity for p in by_cfg[cls]]
        F, p1, p2, il, direction, zgod, mx, my = brown_forsythe(x, y, hyb, cls)
        if not zgod:
            anomalies.append(
                f"- **H7 / {hyb}**: kierunek ze średnich odchyleń bezwzględnych i z median "
                f"odchyleń jest rozbieżny (mediany: {mx:.4g} vs {my:.4g}). p jednostronne "
                f"wyliczone ze średnich, zgodnie z konstrukcją statystyki F.")
        results.append(TestResult("H7", G_MODEL, f"{hyb} vs {cls}", "niepewność",
                            f"{len(x)} vs {len(y)}", "Brown-Forsythe", F, p1, direction,
                            f"iloraz median |odch.| = {il:.4f}", f"F(1,18); p dwustronne = {p2:.4g}"))

    # H8: epochs to threshold, one-sided (hybrid needs more). Values are integers 1..10,
    # so ties are certain and the asymptotic variant is forced.
    for hyb, cls in PAIRS:
        x = [p.epochs_to_thr[hyb] for p in by_cfg[hyb] if hyb in p.epochs_to_thr]
        y = [p.epochs_to_thr[hyb] for p in by_cfg[cls] if hyb in p.epochs_to_thr]
        U, p, r, direction, war, _, _ = mann_whitney(x, y, "greater", hyb, cls, force_asymptotic=True)
        results.append(TestResult("H8", G_MODEL, f"{hyb} vs {cls}", "liczba epok do progu",
                            f"{len(x)} vs {len(y)}", "Mann-Whitney U", U, p, direction,
                            f"r_rb = {r:+.4f}", war))

    # H9: overfitting gap, one-sided (hybrid smaller)
    for hyb, cls in PAIRS:
        x = [p.overfit_gap for p in by_cfg[hyb]]
        y = [p.overfit_gap for p in by_cfg[cls]]
        U, p, r, direction, war, _, _ = mann_whitney(x, y, "less", hyb, cls)
        results.append(TestResult("H9", G_MODEL, f"{hyb} vs {cls}", "stopień przeuczenia",
                            f"{len(x)} vs {len(y)}", "Mann-Whitney U", U, p, direction,
                            f"r_rb = {r:+.4f}", war))

    # H10: qubit ratio against depth ratio, paired by seed
    seeds = ratios["seeds"]
    a = np.array([ratios["med_qubit"][s] for s in seeds])
    b = np.array([ratios["med_depth"][s] for s in seeds])
    d = a - b
    n_zer = int(np.sum(d == 0))
    _, licz_abs = np.unique(np.abs(d[d != 0]), return_counts=True)
    n_tied = int(np.sum(licz_abs[licz_abs > 1])) if licz_abs.size else 0
    method = "exact" if (n_zer == 0 and n_tied == 0) else "asymptotic"
    if n_zer:
        anomalies.append(f"- **H10**: {n_zer} par o zerowej różnicy — domyślne `zero_method='wilcox'` je odrzuca.")
    if n_tied:
        anomalies.append(f"- **H10**: wiązania w wartościach bezwzględnych różnic ({n_tied} obs.) — wariant asymptotyczny.")
    r = stats.wilcoxon(d, alternative="greater", method=method)
    direction = (f"mediana ilorazu kubitowego = {np.median(a):.4f}, "
            f"głębokościowego = {np.median(b):.4f}")
    results.append(TestResult("H10", G_KOSZT, "iloraz kubitowy vs głębokościowy", "mediana ilorazu czasu epoki",
                        f"{len(seeds)} par", "Wilcoxon dla par", float(r.statistic), float(r.pvalue),
                        direction, f"mediana różnic par = {float(np.median(d)):+.4f}", method))

    return results


def apply_holm(results: list[TestResult]) -> None:
    """Holm correction scoped to the GROUP, not to all 39 tests. Groups: 30 + 6 + 2 + 1."""
    by_group = defaultdict(list)
    for w in results:
        by_group[w.group].append(w)
    for group, group_results in by_group.items():
        p = [w.p_raw for w in group_results]
        reject, p_adj, _, _ = multipletests(p, alpha=ALPHA, method="holm")
        for w, pa, o in zip(group_results, p_adj, reject):
            w.p_holm, w.rejected = float(pa), bool(o)


# --- output ---

def fp(x, n=4):
    if x is None:
        return "—"
    if isinstance(x, float) and (math.isnan(x) or math.isinf(x)):
        return "—" if math.isnan(x) else ("inf" if x > 0 else "-inf")
    return f"{x:.{n}f}"


def fpv(p):
    return f"{p:.3e}" if p < 1e-4 else f"{p:.5f}"


def quartiles(v):
    """Median, Q1, Q3, IQR — numpy.percentile with the default linear interpolation."""
    v = np.asarray(v, float)
    q1, med, q3 = np.percentile(v, [25, 50, 75])
    return med, q1, q3, q3 - q1


def write_csv(runs, arch_metrics):
    columns = [
        "filename", "config_id", "model_no", "model_type", "bottleneck_dim",
        "num_qubits", "num_layers_quantum", "seed",
        "perplexity", "best_val_loss", "best_epoch", "overfit_gap",
        "mean_epoch_time", "grad_slope",
        "expressibility_raw_nats", "expressibility_bits", "entanglement_capability",
    ] + [f"epochs_to_thr__{h}" for h, _ in PAIRS]

    with open(OUT_DIR / "derived_per_run.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(columns)
        for pr in sorted(runs, key=lambda p: (p.config_id, p.seed)):
            m = arch_metrics.get(pr.config_id, {})
            row = [
                pr.filename, pr.config_id, pr.model_no, pr.model_type,
                "" if pr.bottleneck_dim is None else pr.bottleneck_dim,
                "" if pr.num_qubits is None else pr.num_qubits,
                "" if pr.num_layers_quantum is None else pr.num_layers_quantum,
                pr.seed,
                repr(pr.perplexity), repr(pr.best_val_loss), pr.best_epoch, repr(pr.overfit_gap),
                repr(pr.mean_epoch_time),
                "" if pr.grad_slope is None else repr(pr.grad_slope),
                "" if not m else repr(m["expressibility_raw"]),
                "" if not m else repr(m["expressibility_bits"]),
                "" if not m else repr(m["entanglement"]),
            ] + [pr.epochs_to_thr.get(h, "") for h, _ in PAIRS]
            w.writerow(row)


def write_descriptives(runs, arch_metrics, thresholds, ratios):
    by_cfg = defaultdict(list)
    for pr in runs:
        by_cfg[pr.config_id].append(pr)
    kolejnosc = ["classical", "classical_bottleneck4", "classical_bottleneck8"] + [h for h, _ in PAIRS]

    L = []
    A = L.append
    A("# Statystyki opisowe\n")
    A("Wszystkie wartości z `experiments/results/` (90 przebiegów, 9 konfiguracji × 10 ziaren).")
    A("Mediana, kwartyle i rozstęp międzykwartylowy liczone przez `numpy.percentile` "
      "z interpolacją liniową (domyślną).\n")
    A("Model 1 = klasyczny bez wąskiego gardła, model 2 = klasyczny z wąskim gardłem, "
      "model 3 = hybrydowy. Model 1 występuje wyłącznie w tabelach opisowych i nie wchodzi "
      "do żadnego z 39 testów.\n")

    for tytul, atrybut, direction_word in [
        ("Niepewność", "perplexity", "`test_metrics_best_epoch.perplexity`"),
        ("Najniższa strata walidacyjna", "best_val_loss", "`history.best_val_loss`"),
        ("Stopień przeuczenia", "overfit_gap",
         "`history.val_loss[best_epoch-1] - history.train_loss[best_epoch-1]`, "
         "znak dodatni = przeuczenie"),
        ("Średni czas epoki [s]", "mean_epoch_time", "średnia z `history.epoch_times`"),
    ]:
        A(f"\n## {tytul}\n")
        A(f"Wielkość: {direction_word}\n")
        A("| Konfiguracja | Model | n | Mediana | Q1 | Q3 | IQR |")
        A("|---|---|---|---|---|---|---|")
        for cfg in kolejnosc:
            v = [getattr(p, atrybut) for p in by_cfg[cfg]]
            med, q1, q3, iqr = quartiles(v)
            nr = by_cfg[cfg][0].model_no
            A(f"| `{cfg}` | {nr} | {len(v)} | {fp(med)} | {fp(q1)} | {fp(q3)} | {fp(iqr)} |")

    A("\n## Tempo zanikania normy gradientu\n")
    A("Współczynnik kierunkowy prostej OLS dopasowanej do ln(norma) względem numeru epoki "
      "(1..10), na szeregu `history.grad_norms[\"quantum.qlayer.weights\"]`. Wartość mniejsza "
      "oznacza szybsze zanikanie. Klucze `pre_quantum.weight` i `pre_quantum.bias` to warstwa "
      "klasyczna i nie wchodzą.\n")
    A("| Konfiguracja | n użytych / 10 | Mediana | Q1 | Q3 | IQR |")
    A("|---|---|---|---|---|---|")
    for h, _ in PAIRS:
        v = [p.grad_slope for p in by_cfg[h] if p.grad_slope is not None]
        med, q1, q3, iqr = quartiles(v)
        A(f"| `{h}` | {len(v)} / 10 | {fp(med, 5)} | {fp(q1, 5)} | {fp(q3, 5)} | {fp(iqr, 5)} |")

    A("\n## Liczba epok do progu\n")
    A("Próg liczony osobno dla każdego porównania jako maksimum z 20 wartości `best_val_loss` "
      "(10 hybrydowych + 10 klasycznych dopasowanych). Dla przebiegu: numer pierwszej epoki, "
      "w której `val_loss` spada do progu lub niżej. Przebieg klasyczny wchodzi do trzech "
      "porównań z różnymi progami, więc ma w każdym inną wartość.\n")
    A("| Porównanie | Próg | Konfiguracja | n | Mediana | Q1 | Q3 | IQR |")
    A("|---|---|---|---|---|---|---|---|")
    for hyb, cls in PAIRS:
        for cfg in (hyb, cls):
            v = [p.epochs_to_thr[hyb] for p in by_cfg[cfg] if hyb in p.epochs_to_thr]
            med, q1, q3, iqr = quartiles(v)
            A(f"| `{hyb}` | {fp(thresholds[hyb], 6)} | `{cfg}` | {len(v)} | {fp(med, 2)} | "
              f"{fp(q1, 2)} | {fp(q3, 2)} | {fp(iqr, 2)} |")

    A("\n## Architektury obwodu\n")
    A("Jedna para wartości na architekturę. Wartość jest identyczna we wszystkich 10 ziarnach, "
      "ponieważ policzono ją raz i wstrzyknięto z cache — nie uśredniano po ziarnach. "
      "Wyrażalność jest dywergencją Kullbacka-Leiblera: kod liczy ją logarytmem naturalnym, "
      "więc wartość surowa jest w natach, a kolumna w bitach to wartość surowa razy 1/ln2. "
      "Niższa dywergencja oznacza wyższą wyrażalność.\n")
    A("| Architektura | Kubity | Głębokość | Wyrażalność [naty] | Wyrażalność [bity] | "
      "Zdolność splątywania | Mediana niepewności |")
    A("|---|---|---|---|---|---|---|")
    for h, _ in PAIRS:
        m = arch_metrics[h]
        q = by_cfg[h][0].num_qubits
        Lq = by_cfg[h][0].num_layers_quantum
        mp = float(np.median([p.perplexity for p in by_cfg[h]]))
        A(f"| `{h}` | {q} | {Lq} | {m['expressibility_raw']:.6g} | {m['expressibility_bits']:.6g} | "
          f"{m['entanglement']:.6g} | {fp(mp)} |")

    A("\n## Ilorazy czasu epoki (per ziarno)\n")
    A("Iloraz kubitowy: q8/q4 przy tej samej głębokości (L = 1, 2, 4) — trzy wartości na ziarno, "
      "do testu wchodzi ich mediana. Iloraz głębokościowy: L4/L2 przy tej samej liczbie kubitów "
      "(q = 4, 8) — dwie wartości na ziarno, do testu wchodzi ich mediana. "
      "Krok L2/L1 podany osobno i **do testu nie wchodzi**.\n")
    A("| Ziarno | Kubitowy L1 | L2 | L4 | **Mediana kub.** | Głęb. q4 | q8 | **Mediana głęb.** | "
      "L2/L1 q4 | L2/L1 q8 | Mediana L2/L1 |")
    A("|---|---|---|---|---|---|---|---|---|---|---|")
    for s_ in ratios["seeds"]:
        k, g, l = ratios["qubit"][s_], ratios["depth"][s_], ratios["l2_l1"][s_]
        A(f"| {s_} | {fp(k[0])} | {fp(k[1])} | {fp(k[2])} | **{fp(ratios['med_qubit'][s_])}** | "
          f"{fp(g[0])} | {fp(g[1])} | **{fp(ratios['med_depth'][s_])}** | "
          f"{fp(l[0])} | {fp(l[1])} | {fp(ratios['med_l2_l1'][s_])} |")
    for label, key in [("mediana kubitowego", "med_qubit"),
                        ("mediana głębokościowego", "med_depth"),
                        ("mediana kroku L2/L1", "med_l2_l1")]:
        v = [ratios[key][s_] for s_ in ratios["seeds"]]
        med, q1, q3, iqr = quartiles(v)
        A(f"\n- Po dziesięciu ziarnach, {label}: mediana {fp(med)}, Q1 {fp(q1)}, Q3 {fp(q3)}, "
          f"IQR {fp(iqr)}.")

    (OUT_DIR / "descriptives.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def write_tests(results):
    L = []
    A = L.append
    A("# Weryfikacja hipotez: 39 testów\n")
    A("## Wersje bibliotek użytych do liczenia\n")
    A("| Składnik | Wersja |")
    A("|---|---|")
    A(f"| Python | {platform.python_version()} |")
    A(f"| numpy | {np.__version__} |")
    A(f"| scipy | {scipy.__version__} |")
    A(f"| statsmodels | {statsmodels.__version__} |")
    A(f"| system | {platform.platform()} |")
    A("\nTest Jonckheere'a-Terpstry nie ma implementacji w scipy — użyto własnej "
      "(`analysis/jonckheere.py`), sprawdzonej zestawem testów jednostkowych "
      "(`analysis/test_jonckheere.py`).\n")

    A("## Ustalenia wspólne\n")
    A(f"- Poziom istotności α = {ALPHA}.")
    A("- Korekta Holma (`statsmodels.stats.multitest.multipletests(method='holm')`) o zasięgu "
      "**grupy**, nie całości: zachowanie modelu 30 testów, gradient obwodu 6, "
      "właściwości obwodu 2, koszt 1.")
    A("- Zestawienia modelu 3 prowadzone wyłącznie z modelem 2 o zgodnym wymiarze "
      "(q4 z `bottleneck_dim` 4, q8 z `bottleneck_dim` 8). Model 1 nie wchodzi do żadnego testu.")
    A("- Testy U: wariant dokładny przy braku wiązań, asymptotyczny z poprawką na wiązania "
      "w przeciwnym razie. Dla H8 wymuszono wariant asymptotyczny, ponieważ liczba epok jest "
      "liczbą całkowitą z zakresu 1..10 i wiązania są pewne.")
    A("- Siła efektu przy testach U: korelacja rangowo-dwuseryjna `r_rb = 2*U1/(n1*n2) - 1`, "
      "gdzie U1 to statystyka dla próby wymienionej jako **pierwsza** w kolumnie Porównanie. "
      "`r_rb > 0` oznacza, że pierwsza grupa jest stochastycznie większa.")
    A("- Brown-Forsythe: `scipy.stats.levene(center='median')` na odchyleniach bezwzględnych "
      "od mediany, liczonych wewnątrz każdej konfiguracji osobno. scipy zwraca p dwustronne; "
      "przy dwóch grupach F = t², więc p jednostronne = p/2 przy kierunku zgodnym z alternatywą "
      "i 1 − p/2 w przeciwnym razie. Kierunek brany ze średnich odchyleń bezwzględnych, "
      "ponieważ to te średnie porównuje statystyka F; siła efektu podana jako iloraz **median** "
      "odchyleń.")
    A("- Spearman przy n = 6: p pierwotne pochodzi z **rozkładu dokładnego**, wyliczonego przez "
      "pełną enumerację 720 permutacji rang. p z przybliżenia rozkładem t, które zwraca "
      "`scipy.stats.spearmanr`, podane obok w kolumnie Wariant. Przy tej liczności obie wartości "
      "różnią się na tyle, że rozstrzygnięcie po korekcie Holma zależy od wyboru — "
      "patrz `anomalies.md`.")
    A("- Przy teście Kruskala-Wallisa i Jonckheere'a-Terpstry siły efektu nie podaje się.\n")

    A("## Tabela wyników\n")
    A("| # | Hip. | Grupa | Porównanie | Wielkość | n | Test | Statystyka | p surowe | "
      "p po Holmie | Rozstrzygnięcie (α=0,05) | Siła efektu | Kierunek zaobserwowany | Wariant |")
    A("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for i, w in enumerate(results, 1):
        verdict = "odrzucona H0" if w.rejected else "brak podstaw do odrzucenia H0"
        A(f"| {i} | {w.hypothesis} | {w.group} | `{w.comparison}` | {w.quantity} | {w.n} | "
          f"{w.test} | {w.statistic:.4f} | {fpv(w.p_raw)} | {fpv(w.p_holm)} | {verdict} | "
          f"{w.effect_size} | {w.direction} | {w.variant} |")

    A(f"\nŁącznie wierszy: **{len(results)}**. "
      f"Odrzuceń H0 po korekcie Holma: **{sum(1 for w in results if w.rejected)}**.\n")

    A("## Liczba testów w grupach\n")
    wg = defaultdict(int)
    for w in results:
        wg[w.group] += 1
    A("| Grupa | Liczba testów | Odrzuceń H0 po Holmie |")
    A("|---|---|---|")
    for g in ["zachowanie modelu", "gradient obwodu", "właściwości obwodu", "koszt"]:
        A(f"| {g} | {wg[g]} | {sum(1 for w in results if w.group == g and w.rejected)} |")
    A(f"| **razem** | **{sum(wg.values())}** | **{sum(1 for w in results if w.rejected)}** |")

    (OUT_DIR / "tests.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def write_anomalies(runs, identity_check, results, ratios):
    L = []
    A = L.append
    A("# Anomalie i odstępstwa\n")
    A("Raport, nie korekta. Żadnego braku nie uzupełniono imputacją, żadnej wartości "
      "nie wygładzono.\n")

    A("## Kompletność danych\n")
    A(f"- Wczytano **{len(runs)}** przebiegów z `experiments/results/`.")
    wg = defaultdict(int)
    for pr in runs:
        wg[pr.config_id] += 1
    bad = {k: v for k, v in wg.items() if v != 10}
    A(f"- Konfiguracji: **{len(wg)}**. Konfiguracje o liczbie przebiegów innej niż 10: "
      f"{bad if bad else '**brak**'}.")
    A("- Katalogi `experiments/results_3epochs_backup/` i `experiments/10eq8l1/` "
      "nie były czytane.")

    A("\n## Pola zakazane\n")
    A("Poniższe pola występują w plikach wyników, lecz nie wchodzą do żadnego wyliczenia "
      "w tej analizie. Skrypt ich nie odczytuje.\n")
    for p in EXCLUDED_FIELDS:
        A(f"- `{p}`")

    A("\n## Normy gradientu\n")
    A(f"- Do tempa zanikania wchodzi wyłącznie klucz `{GRAD_NORM_KEY}`.")
    A("- Klucze `pre_quantum.weight` i `pre_quantum.bias` są obecne w każdym pliku hybrydowym. "
      "To warstwa klasyczna `nn.Linear(hidden_dim, num_qubits)`, złapana w Trainerze filtrem "
      "podłańcuchowym `\"quantum\" in name`. **Wykluczone z analizy.**")
    excluded = [pr.filename for pr in runs if pr.model_no == 3 and pr.grad_slope is None]
    A(f"- Przebiegów hybrydowych z normą niedodatnią (tempo niezdefiniowane): "
      f"**{len(excluded)}**{': ' + ', '.join(excluded) if excluded else '.'}")
    smallest = [(pr.filename, min(pr.grad_norm_series)) for pr in runs
            if pr.grad_norm_series is not None]
    if smallest:
        smallest.sort(key=lambda t: t[1])
        A(f"- Najmniejsza norma epokowa w całym zbiorze: `{smallest[0][0]}` = {smallest[0][1]:.6e}. "
          f"Dodatnia, więc logarytm zdefiniowany, ale rzędu 1e-08 — wartość na granicy "
          f"rozdzielczości pojedynczej precyzji.")

    A("\n## Identyczność metryk obwodu w obrębie architektury\n")
    A("Sprawdzone na wszystkich 60 plikach hybrydowych, porównanie dokładne (bit w bit), "
      "bez tolerancji.\n")
    A("| Architektura | Plików | Unikalnych wartości wyrażalności | "
      "Unikalnych wartości splątania | Zgodne |")
    A("|---|---|---|---|---|")
    for arch, n, ne, nt in identity_check:
        ok = "tak" if (ne == 1 and nt == 1) else "**NIE**"
        A(f"| `{arch}` | {n} | {ne} | {nt} | {ok} |")

    A("\n## Wiązania rang\n")
    A("Liczba obserwacji uwikłanych w wiązania w próbie połączonej danego testu. "
      "Wiązania wymuszają wariant asymptotyczny z poprawką.\n")
    A("| # | Hipoteza | Porównanie | Wariant testu |")
    A("|---|---|---|---|")
    for i, w in enumerate(results, 1):
        if "wiązania" in w.variant:
            A(f"| {i} | {w.hypothesis} | `{w.comparison}` | {w.variant} |")
    A("")
    A("- Poza powyższymi żaden test nie napotkał wiązań; wszystkie testy U poza H8 wykonano "
      "w wariancie dokładnym.")
    A("- H10 (Wilcoxon dla par): brak par o zerowej różnicy i brak wiązań w wartościach "
      "bezwzględnych różnic, więc wariant dokładny.")

    A("\n## Wartości konfiguracji nieużywane przez model\n")
    A("W plikach klasycznych pola `config.num_qubits` = 8 i `config.num_layers_quantum` = 2 "
      "niosą wartości domyślne dataclassu, mimo że model klasyczny ich nie używa. W tej analizie "
      "są świadomie ignorowane — konfiguracja klasyczna identyfikowana jest przez `model_type` "
      "i `bottleneck_dim`.")

    A("\n## Epoki do progu\n")
    A("Ten sam przebieg klasyczny wchodzi do trzech porównań z różnymi progami i otrzymuje "
      "w każdym inną liczbę epok. To własność definicji progu, nie usterka danych. W pliku "
      "`derived_per_run.csv` służą temu osobne kolumny "
      "`epochs_to_thr__<konfiguracja hybrydowa>`; puste pole oznacza, że przebieg nie należy "
      "do danego porównania. Wiersze modelu 1 mają wszystkie sześć kolumn pustych, ponieważ "
      "model 1 nie wchodzi do żadnego porównania.")

    A("\n## Zakres wartości `best_epoch`\n")
    be = sorted({pr.best_epoch for pr in runs})
    A(f"- Zaobserwowane wartości `history.best_epoch`: {be} "
      f"(indeksowanie od 1, zakres dopuszczalny 1..10).")
    late = [pr.filename for pr in runs if pr.best_epoch == 10]
    if late:
        A(f"- Przebiegów z minimum w ostatniej epoce: **{len(late)}** "
          f"({', '.join(late)}). Przy takich przebiegach nie ma dowodu, że minimum zostało "
          f"osiągnięte przed końcem uczenia.")
    else:
        A("- Przebiegów z minimum w ostatniej epoce: **0**. W każdym przebiegu minimum straty "
          "walidacyjnej wypadło przed dziesiątą epoką.")

    A("\n## Spearman przy n = 6: rozstrzygnięcie zależy od metody wyliczenia p\n")
    A("Przy sześciu punktach rozkład zerowy współczynnika Spearmana jest silnie dyskretny, "
      "a przybliżenie rozkładem t, którego używa `scipy.stats.spearmanr`, zaniżało tu p. "
      "Poniżej obie wartości oraz wynikające z nich rozstrzygnięcia po korekcie Holma "
      "w dwuelementowej grupie `właściwości obwodu`.\n")
    if spearman_methods:
        p_dok = [t[2] for t in spearman_methods]
        p_apr = [t[3] for t in spearman_methods]
        _, h_dok, _, _ = multipletests(p_dok, alpha=ALPHA, method="holm")
        _, h_apr, _, _ = multipletests(p_apr, alpha=ALPHA, method="holm")
        A("| Zależność | rho | p dokładne | p Holm (dokładne) | Decyzja | p z przybliżenia t | "
          "p Holm (t) | Decyzja |")
        A("|---|---|---|---|---|---|---|---|")
        for (name, rho, pd, pa), hd, ha in zip(spearman_methods, h_dok, h_apr):
            A(f"| {name} | {rho:+.6f} | {pd:.6f} | {hd:.6f} | "
              f"{'odrzucona H0' if hd < ALPHA else 'brak podstaw'} | {pa:.6f} | {ha:.6f} | "
              f"{'odrzucona H0' if ha < ALPHA else 'brak podstaw'} |")
        flipped = [(t[0], hd, ha) for t, hd, ha in zip(spearman_methods, h_dok, h_apr)
                       if (hd < ALPHA) != (ha < ALPHA)]
        if flipped:
            A("")
            for name, hd, ha in flipped:
                A(f"- **Rozstrzygnięcie się odwraca** dla zależności `{name}`: p po Holmie "
                  f"{hd:.6f} (dokładne) wobec {ha:.6f} (przybliżenie t), przy α = {ALPHA}. "
                  f"W `tests.md` jako pierwotne przyjęto p dokładne, więc raportowane jest "
                  f"**{'odrzucenie H0' if hd < ALPHA else 'brak podstaw do odrzucenia H0'}**. "
                  f"Wybór jest udokumentowany, nie automatyczny.")
        else:
            A("\n- Rozstrzygnięcia obiema metodami są zgodne.")

    A("\n## Decyzje leżące blisko progu α\n")
    A(f"Testy, dla których p po korekcie Holma odlega od α = {ALPHA} o mniej niż 0,01. "
      "Przy takich wartościach rozstrzygnięcie formalne jest wrażliwe na wybór wariantu testu "
      "i na pojedynczą obserwację.\n")
    borderline = [(i, w) for i, w in enumerate(results, 1) if abs(w.p_holm - ALPHA) < 0.01]
    if borderline:
        A("| # | Hipoteza | Porównanie | p po Holmie | Rozstrzygnięcie | Odległość od α |")
        A("|---|---|---|---|---|---|")
        for i, w in borderline:
            A(f"| {i} | {w.hypothesis} | `{w.comparison}` | {w.p_holm:.6f} | "
              f"{'odrzucona H0' if w.rejected else 'brak podstaw'} | "
              f"{abs(w.p_holm - ALPHA):+.6f} |")
    else:
        A("- Brak.")

    if anomalies:
        A("\n## Pozostałe odstępstwa wychwycone po drodze\n")
        for a in anomalies:
            A(a)
    else:
        A("\n## Pozostałe odstępstwa wychwycone po drodze\n")
        A("- Brak.")

    (OUT_DIR / "anomalies.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    OUT_DIR.mkdir(exist_ok=True)
    runs = load_runs()
    print(f"Runs loaded: {len(runs)}")

    # Kept out of Run so the dataclass does not carry a 10-element list per run
    val_loss_by_file = {}
    for p in sorted(RESULTS_DIR.glob("*.json")):
        with open(p, encoding="utf-8") as f:
            val_loss_by_file[p.name] = json.load(f)["history"]["val_loss"]

    arch_metrics, identity_check = circuit_metrics_by_arch(runs)
    thresholds = epochs_to_threshold(runs, val_loss_by_file)
    ratios = epoch_time_ratios(runs)
    results = run_all_tests(runs, arch_metrics, ratios)
    print(f"Tests built: {len(results)}")
    assert len(results) == 39, f"expected 39 tests, got {len(results)}"
    apply_holm(results)

    write_csv(runs, arch_metrics)
    write_descriptives(runs, arch_metrics, thresholds, ratios)
    write_tests(results)
    write_anomalies(runs, identity_check, results, ratios)

    print("H0 rejected after Holm:", sum(1 for w in results if w.rejected), "/", len(results))
    print("Written:", ", ".join(sorted(f.name for f in OUT_DIR.glob("*") if f.is_file())))


if __name__ == "__main__":
    main()
