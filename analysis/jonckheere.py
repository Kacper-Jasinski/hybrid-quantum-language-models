# hybrid-quantum-language-models/analysis/jonckheere.py
# Jonckheere-Terpstra trend test. SciPy has no implementation (checked in 1.17.1),
# so this is a local one. Validated in test_jonckheere.py.

from dataclasses import dataclass
from typing import Literal, Sequence

import numpy as np
from scipy import stats


@dataclass
class JonckheereResult:
    statistic: float        # J
    z: float
    pvalue: float           # one-sided, per the 'alternative' argument
    expectation: float      # E[J] under H0
    variance: float         # Var[J], tie-corrected
    n_total: int
    group_sizes: tuple
    n_tied_groups: int      # tie groups of size > 1 in the pooled sample
    n_tied_values: int      # observations involved in ties


def _count_pairs(a: np.ndarray, b: np.ndarray) -> float:
    """U_ij = #{b > a} + 0.5 · #{b == a}, counted directly."""

    greater = float(np.sum(b[None, :] > a[:, None]))
    equal = float(np.sum(b[None, :] == a[:, None]))
    return greater + 0.5 * equal


def jonckheere_terpstra(
        groups: Sequence[Sequence[float]],
        alternative: Literal["increasing", "decreasing"] = "increasing"
    ) -> JonckheereResult:
    """
    Tests for a monotone trend across ordered groups.

    J = Σ_{i<j} U_ij, where U_ij counts pairs (a, b) with a in group i, b in group j
        and b > a, giving half weight to ties.
    E[J] = (N² - Σ n_i²) / 4

    Variance with the tie correction (t_j are tie group sizes in the pooled sample);
    same shape as the variance of Kendall's tau-b:

        Var[J] = [ N(N-1)(2N+5) - Σ n_i(n_i-1)(2n_i+5) - Σ t_j(t_j-1)(2t_j+5) ] / 72
               + [ Σ n_i(n_i-1)(n_i-2) · Σ t_j(t_j-1)(t_j-2) ] / [ 36 N(N-1)(N-2) ]
               + [ Σ n_i(n_i-1) · Σ t_j(t_j-1) ] / [ 8 N(N-1) ]

    Without ties the t_j terms vanish and this reduces to the textbook
    [N²(2N+3) - Σ n_i²(2n_i+3)] / 72 — checked in test T6.

    No continuity correction: with ties J takes half-integer values, so the usual
    ±0.5 shift has no clean interpretation here. At ten observations per group this
    moves p in the third significant digit.

    Args:
        groups: Observations per group, in the order the alternative assumes.
        alternative: 'increasing' or 'decreasing' trend along that order.

    Returns:
        JonckheereResult with J, the normal approximation and the one-sided p-value.
    """

    if alternative not in ("increasing", "decreasing"):
        raise ValueError("alternative must be 'increasing' or 'decreasing'")

    gs = [np.asarray(g, dtype=float) for g in groups]
    if len(gs) < 2:
        raise ValueError("need at least two groups")
    if any(g.size == 0 for g in gs):
        raise ValueError("empty group")

    n = np.array([g.size for g in gs], dtype=float)
    N = float(n.sum())

    J = 0.0
    for i in range(len(gs)):
        for j in range(i + 1, len(gs)):
            J += _count_pairs(gs[i], gs[j])

    E = (N**2 - np.sum(n**2)) / 4.0

    # Tie group sizes in the pooled sample
    _, counts = np.unique(np.concatenate(gs), return_counts=True)
    t = counts.astype(float)

    term1 = (
        N * (N - 1) * (2 * N + 5)
        - np.sum(n * (n - 1) * (2 * n + 5))
        - np.sum(t * (t - 1) * (2 * t + 5))
    ) / 72.0
    term2 = (
        np.sum(n * (n - 1) * (n - 2)) * np.sum(t * (t - 1) * (t - 2))
    ) / (36.0 * N * (N - 1) * (N - 2)) if N > 2 else 0.0
    term3 = np.sum(n * (n - 1)) * np.sum(t * (t - 1)) / (8.0 * N * (N - 1))
    V = term1 + term2 + term3

    if V <= 0:
        raise ValueError("non-positive variance — degenerate sample (all values equal?)")

    z = (J - E) / np.sqrt(V)
    p = stats.norm.sf(z) if alternative == "increasing" else stats.norm.cdf(z)

    return JonckheereResult(
        statistic=float(J),
        z=float(z),
        pvalue=float(p),
        expectation=float(E),
        variance=float(V),
        n_total=int(N),
        group_sizes=tuple(int(x) for x in n),
        n_tied_groups=int(np.sum(t > 1)),
        n_tied_values=int(np.sum(t[t > 1])),
    )
