# hybrid-quantum-language-models/src/hqml/experiments/reevaluate.py
#
# Re-evaluates test metrics for all completed runs using their best-val-epoch
# checkpoint, and renames the existing (final-epoch) test_metrics field.
#
# Updates each JSON in-place:
#   - "test_metrics"              → renamed to "test_metrics_final_epoch"
#   - "test_metrics_best_epoch"   → new field from checkpoint evaluation
#
# Safe to re-run: skips files that already have "test_metrics_best_epoch".

import json
import torch
from pathlib import Path

from hqml.config.constants import PROCESSED_CORPUS_PATH, TRAIN_SIZE, VAL_SIZE, MAX_CHARS
from hqml.data.corpus import TextCorpus
from hqml.data.dataset import TextDataset
from hqml.data.dataloader import build_dataloader
from hqml.models.classical.lstm import CharLSTM
from hqml.models.quantum.hybrid_lstm import HybridCharLSTM
from hqml.training.evaluator import Evaluator


def build_model(config: dict, vocab_size: int):
    if config["model_type"] == "classical":
        return CharLSTM(
            vocab_size=vocab_size,
            embedding_dim=config["embedding_dim"],
            hidden_dim=config["hidden_dim"],
            num_layers=config["num_layers_classical"],
            bottleneck_dim=config.get("bottleneck_dim"),
        )
    elif config["model_type"] == "hybrid":
        return HybridCharLSTM(
            vocab_size=vocab_size,
            embedding_dim=config["embedding_dim"],
            hidden_dim=config["hidden_dim"],
            num_layers=config["num_layers_classical"],
            encoding_type=config["encoding_type"],
            num_qubits=config["num_qubits"],
            num_layers_quantum=config["num_layers_quantum"],
        )
    else:
        raise ValueError(f"Unknown model_type: {config['model_type']}")


def main():
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Device: {device}")

    corpus = TextCorpus(PROCESSED_CORPUS_PATH)
    truncated = corpus.encoded[:MAX_CHARS]
    splits = corpus.split(train_ratio=TRAIN_SIZE, val_ratio=VAL_SIZE, data=truncated)
    test_ids = splits["test"]

    results_dir = Path("experiments/results")
    checkpoint_dir = Path("experiments/checkpoints")

    json_files = sorted(results_dir.glob("*.json"))
    total = len(json_files)

    skipped, updated, missing_ckpt = 0, 0, 0

    for i, json_path in enumerate(json_files):
        data = json.load(open(json_path))
        config = data["config"]
        run_id = config["run_id"]

        if "test_metrics_best_epoch" in data:
            print(f"[{i+1}/{total}] Already done: {run_id}")
            skipped += 1
            continue

        checkpoint_path = checkpoint_dir / f"{run_id}.pt"
        if not checkpoint_path.exists():
            print(f"[{i+1}/{total}] NO CHECKPOINT — cannot re-evaluate: {run_id}")
            missing_ckpt += 1
            continue

        print(f"[{i+1}/{total}] Re-evaluating: {run_id} (best_epoch={data['history']['best_epoch']})")

        test_dataset = TextDataset(test_ids, config["block_size"])
        test_loader = build_dataloader(test_dataset, config["batch_size"], shuffle=False)

        model = build_model(config, corpus.vocab_size)
        state = torch.load(checkpoint_path, map_location=device)
        model.load_state_dict(state)

        evaluator = Evaluator(model, test_loader, device)
        test_metrics_best = evaluator.evaluate_full()

        # Rename existing field, add new one
        if "test_metrics" in data:
            data["test_metrics_final_epoch"] = data.pop("test_metrics")
        data["test_metrics_best_epoch"] = test_metrics_best

        with open(json_path, "w") as f:
            json.dump(data, f, indent=2)

        gap = data["test_metrics_final_epoch"]["avg_loss"] - test_metrics_best["avg_loss"]
        print(
            f"  final_loss={data['test_metrics_final_epoch']['avg_loss']:.4f}  "
            f"best_loss={test_metrics_best['avg_loss']:.4f}  "
            f"gap={gap:+.4f}"
        )
        updated += 1

    print(f"\nDone. Updated: {updated} | Skipped: {skipped} | Missing checkpoint: {missing_ckpt}")


if __name__ == "__main__":
    main()
