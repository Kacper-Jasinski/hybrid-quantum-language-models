# hybrid-quantum-language-models/src/hqml/analysis/cross_seed_analysis.py
#
# Computes cross-seed gradient statistics for each hybrid config.
# For each epoch, collects the quantum.qlayer.weights grad norm across all 10 seeds,
# then computes mean, std, and variance — the key barren plateau signal.
#
# Outputs one JSON per hybrid config to experiments/analysis/.
# Run after all seeds for a config are complete.

import json
import numpy as np
from pathlib import Path


HYBRID_CONFIGS = [
    "hybrid_angle_q4_l1",
    "hybrid_angle_q4_l2",
    "hybrid_angle_q4_l4",
    "hybrid_angle_q8_l1",
    "hybrid_angle_q8_l2",
    "hybrid_angle_q8_l4",
]

GRAD_KEY = "quantum.qlayer.weights"


def analyse_config(config_name: str, results_dir: Path) -> dict | None:
    """Load all seed JSONs for a config and compute cross-seed grad norm stats."""

    seed_files = sorted(results_dir.glob(f"{config_name}_seed*.json"))
    if not seed_files:
        return None

    per_seed_norms = []  # list of lists, one per seed

    for path in seed_files:
        data = json.load(open(path))
        grad_norms = data["history"].get("grad_norms", {})
        norms = grad_norms.get(GRAD_KEY)
        if norms is None:
            print(f"  WARNING: {GRAD_KEY} not found in {path.name} — skipping seed")
            continue
        per_seed_norms.append(norms)

    if not per_seed_norms:
        return None

    # All seeds must have the same number of epochs
    num_epochs = len(per_seed_norms[0])
    if not all(len(n) == num_epochs for n in per_seed_norms):
        print(f"  WARNING: inconsistent epoch counts in {config_name} — using min")
        num_epochs = min(len(n) for n in per_seed_norms)
        per_seed_norms = [n[:num_epochs] for n in per_seed_norms]

    arr = np.array(per_seed_norms)  # (num_seeds, num_epochs)

    return {
        "config": config_name,
        "num_seeds": len(per_seed_norms),
        "num_epochs": num_epochs,
        "grad_key": GRAD_KEY,
        "cross_seed_gradient_analysis": {
            "epochs": list(range(1, num_epochs + 1)),
            "quantum_grad_norm_mean": arr.mean(axis=0).tolist(),
            "quantum_grad_norm_std": arr.std(axis=0).tolist(),
            "quantum_grad_norm_variance": arr.var(axis=0).tolist(),
            "quantum_grad_norm_min": arr.min(axis=0).tolist(),
            "quantum_grad_norm_max": arr.max(axis=0).tolist(),
        },
    }


def main():
    results_dir = Path("experiments/results")
    analysis_dir = Path("experiments/analysis")
    analysis_dir.mkdir(parents=True, exist_ok=True)

    for config_name in HYBRID_CONFIGS:
        print(f"Analysing: {config_name}")
        result = analyse_config(config_name, results_dir)

        if result is None:
            print(f"  No data found — skipping")
            continue

        out_path = analysis_dir / f"{config_name}_grad_analysis.json"
        with open(out_path, "w") as f:
            json.dump(result, f, indent=2)

        mean = result["cross_seed_gradient_analysis"]["quantum_grad_norm_mean"]
        print(f"  Seeds: {result['num_seeds']} | Epochs: {result['num_epochs']}")
        print(f"  Grad norm (epoch 1→last): {mean[0]:.4f} → {mean[-1]:.6f}")
        print(f"  Saved: {out_path.name}")


if __name__ == "__main__":
    main()
