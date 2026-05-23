# hybrid-quantum-language-models-src/hqml/experiments/run_experiments.py

import json
import random
import sys
import dataclasses
import numpy as np
import torch
import pennylane as qml
from pathlib import Path

from hqml.config.constants import PROCESSED_CORPUS_PATH, TRAIN_SIZE, VAL_SIZE, MAX_CHARS, QUANTUM_DEVICE
from hqml.config.experiment_config import ExperimentConfig
from hqml.data.corpus import TextCorpus
from hqml.data.dataset import TextDataset
from hqml.models.classical.lstm import CharLSTM
from hqml.models.quantum.hybrid_lstm import HybridCharLSTM
from hqml.training.trainer import Trainer
from hqml.training.evaluator import Evaluator
from hqml.data.dataloader import build_dataloader
from hqml.analysis.circuit_analysis import expressibility, entanglement_capability


SEEDS = [42, 21, 4, 1999, 2026, 7, 13, 99, 314, 1001]


_RUNTIME_VERSIONS = {
    "pennylane_version": qml.__version__,
    "pytorch_version": torch.__version__,
    "python_version": sys.version.split()[0],
}


def run_single_experiment(
        config: ExperimentConfig,
        corpus: TextCorpus,
        circuit_metrics_cache: dict,
        checkpoint_dir: Path
    ) -> dict:
    """
    Python, NumPy, PyTorch CPU, and PyTorch CUDA have separate random number generators.
    To ensure reproducibility, need to set the seed for all of them.
    """

    random.seed(config.seed)
    np.random.seed(config.seed)
    torch.manual_seed(config.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(config.seed)

    # Prefer GPU over CPU
    device = 'cuda' if torch.cuda.is_available() else 'cpu'

    # Load corpus and extract ids for splitting
    truncated = corpus.encoded[:MAX_CHARS]
    splits = corpus.split(train_ratio=TRAIN_SIZE, val_ratio=VAL_SIZE, data=truncated)
    train_ids = splits['train']
    val_ids = splits['val']
    test_ids = splits['test']

    train_dataset = TextDataset(train_ids, config.block_size)
    val_dataset = TextDataset(val_ids, config.block_size)
    test_dataset = TextDataset(test_ids, config.block_size)

    train_loader = build_dataloader(
        train_dataset,
        config.batch_size,
        shuffle=True)

    val_loader = build_dataloader(
        val_dataset,
        config.batch_size,
        shuffle=False)

    test_loader = build_dataloader(
        test_dataset,
        config.batch_size,
        shuffle=False)

    vocab_size = corpus.vocab_size

    if config.model_type == "classical":
        model = CharLSTM(
            vocab_size=vocab_size,
            embedding_dim=config.embedding_dim,
            hidden_dim=config.hidden_dim,
            num_layers=config.num_layers_classical,
            bottleneck_dim=config.bottleneck_dim,
        )
    elif config.model_type == "hybrid":
        model = HybridCharLSTM(
            vocab_size=vocab_size,
            embedding_dim=config.embedding_dim,
            hidden_dim=config.hidden_dim,
            num_layers=config.num_layers_classical,
            encoding_type=config.encoding_type,
            num_qubits=config.num_qubits,
            num_layers_quantum=config.num_layers_quantum,
        )

    circuit_metrics = {}
    if config.model_type == "hybrid":
        cache_key = (config.num_qubits, config.num_layers_quantum)
        circuit_metrics = circuit_metrics_cache[cache_key]

    total_params = sum(p.numel() for p in model.parameters())
    quantum_params = sum(
        p.numel() for n, p in model.named_parameters()
        if "quantum" in n or "qlayer" in n
    )

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=config.learning_rate)

    checkpoint_path = checkpoint_dir / f"{config.run_id}.pt"

    trainer = Trainer(
        model,
        train_loader,
        val_loader,
        optimizer,
        device,
        track_gradients=(config.model_type == "hybrid"),
        checkpoint_path=checkpoint_path)

    history = trainer.train(config.epochs)

    # Evaluate on final-epoch model (currently in memory)
    evaluator = Evaluator(model, test_loader, device)
    test_metrics_final = evaluator.evaluate_full()

    # Load best-val-epoch checkpoint and evaluate again
    state = torch.load(checkpoint_path, map_location=device)
    model.load_state_dict(state)
    model.to(device)
    test_metrics_best = evaluator.evaluate_full()

    return {
        "config": dataclasses.asdict(config),
        "runtime": {
            **_RUNTIME_VERSIONS,
            "pytorch_device": device,
            "vocab_size": vocab_size,
            "num_train_sequences": len(train_dataset),
            "num_val_sequences": len(val_dataset),
            "num_test_sequences": len(test_dataset),
            "total_parameters": total_params,
            "quantum_parameters": quantum_params,
            "classical_parameters": total_params - quantum_params,
        },
        "history": history,
        "circuit_metrics": circuit_metrics,
        "test_metrics_best_epoch": test_metrics_best,
        "test_metrics_final_epoch": test_metrics_final,
        "num_parameters": total_params,
    }


# Define a list of experiment configurations to run

configs = []

# Classical baseline — unconstrained, 10 seeds
for seed in SEEDS:
    configs.append(ExperimentConfig(
        run_id=f"classical_seed_{seed}",
        model_type="classical",
        seed=seed
    ))

# Classical bottleneck — matched to hybrid qubit widths, 10 seeds each
for num_qubits in [4, 8]:
    for seed in SEEDS:
        configs.append(ExperimentConfig(
            run_id=f"classical_bottleneck{num_qubits}_seed_{seed}",
            model_type="classical",
            bottleneck_dim=num_qubits,
            seed=seed
        ))

# Hybrid — angle encoding, q4 all depths, 10 seeds each
for num_layers_quantum in [1, 2, 4]:
    for seed in SEEDS:
        configs.append(ExperimentConfig(
            run_id=f"hybrid_angle_q4_l{num_layers_quantum}_seed{seed}",
            model_type="hybrid",
            encoding_type="angle",
            num_qubits=4,
            num_layers_quantum=num_layers_quantum,
            diff_method="backprop",
            activation_before_quantum="tanh_times_pi",
            seed=seed
        ))

# Hybrid — angle encoding, q8 l1, l2, l4, 10 seeds each
for num_layers_quantum in [1, 2, 4]:
    for seed in SEEDS:
        configs.append(ExperimentConfig(
            run_id=f"hybrid_angle_q8_l{num_layers_quantum}_seed{seed}",
            model_type="hybrid",
            encoding_type="angle",
            num_qubits=8,
            num_layers_quantum=num_layers_quantum,
            diff_method="backprop",
            activation_before_quantum="tanh_times_pi",
            seed=seed
        ))


def main():

    print(f"Quantum device: {QUANTUM_DEVICE}")
    print(f"PyTorch device: {'cuda' if torch.cuda.is_available() else 'cpu'}")

    corpus = TextCorpus(PROCESSED_CORPUS_PATH)
    print(f"Vocab size: {corpus.vocab_size}")

    results_dir = Path("experiments/results")
    checkpoint_dir = Path("experiments/checkpoints")
    circuit_metrics_dir = Path("experiments/circuit_metrics")
    results_dir.mkdir(parents=True, exist_ok=True)
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    circuit_metrics_dir.mkdir(parents=True, exist_ok=True)

    # Pre-compute circuit metrics once per unique architecture (not once per seed).
    # Results are cached to disk — skipped on subsequent runs.
    # 5000 samples per Sim et al. 2019 recommendation.
    print("Pre-computing circuit metrics...")
    circuit_metrics_cache = {}
    for num_qubits, num_layers_quantum in [(4, 1), (4, 2), (4, 4), (8, 1), (8, 2), (8, 4)]:
        key = (num_qubits, num_layers_quantum)
        cache_path = circuit_metrics_dir / f"circuit_q{num_qubits}_l{num_layers_quantum}.json"
        if cache_path.exists():
            with open(cache_path) as f:
                circuit_metrics_cache[key] = json.load(f)
            print(f"  Loaded from cache: {cache_path.name}")
        else:
            print(f"  Computing: {num_qubits} qubits, {num_layers_quantum} layers")
            metrics = {
                "expressibility": expressibility(num_qubits=num_qubits, num_layers=num_layers_quantum, num_samples=5000),
                "entanglement_capability": entanglement_capability(num_qubits=num_qubits, num_layers=num_layers_quantum, num_samples=5000)
            }
            with open(cache_path, "w") as f:
                json.dump(metrics, f, indent=2)
            circuit_metrics_cache[key] = metrics
            print(f"  Saved: {cache_path.name}")
    print("Circuit metrics done.")

    for i, config in enumerate(configs):
        result_path = results_dir / f"{config.run_id}.json"
        if result_path.exists():
            print(f"[{i+1}/{len(configs)}] Skipping (already done): {config.run_id}")
            continue
        print(f"[{i+1}/{len(configs)}] Running: {config.run_id}")
        try:
            results = run_single_experiment(config, corpus, circuit_metrics_cache, checkpoint_dir)
            with open(result_path, "w") as f:
                json.dump(results, f, indent=2)
            print(f"  Saved: {result_path}")
        except Exception as e:
            print(f"  FAILED: {e}")


if __name__ == "__main__":
    main()
