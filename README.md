# Hybrid Quantum-Classical Language Models

Master's thesis project by Kacper Jasiński, Warsaw School of Economics.

## Zawartość

- `experiments/results/` — dziewięćdziesiąt plików przebiegów, po jednym na przebieg uczenia
- `analysis/derived_per_run.csv` — wielkości wyprowadzone z plików przebiegów
- `analysis/analyze.py` — skrypt analityczny: trzydzieści dziewięć testów istotności
  z korektą Holma w obrębie czterech grup hipotez
- kod modeli i procedury uczenia

## Zakres odtwarzalności

Pliki przebiegów wraz ze skryptem analitycznym pozwalają odtworzyć wszystkie
trzydzieści dziewięć testów oraz wartości podane w tabelach rozdziału trzeciego
pracy.

Historia tego repozytorium nie zachowała wersji kodu, która wygenerowała pliki
przebiegów. Kod treningowy obecny w repozytorium pochodzi z wersji późniejszej
i tamtych przebiegów nie odtwarza. Ograniczenie to jest opisane w podrozdziale
3.1 pracy.

## Objective

Comparison of a classical and a hybrid quantum-classical model for next-token prediction on a small-vocabulary dataset. The core research question: can hybrid LSTM+PQC (Parametric Quantum Circuit) models offer measurable advantages over purely classical LSTM models?

## Technologies

- Python 3.11
- PyTorch — classical LSTM model and training infrastructure
- PennyLane — quantum circuit simulation and hybrid model integration
- PennyLane Lightning — accelerated quantum simulation backend

## Project structure

```text
hybrid-quantum-language-models/
├── src/
│   └── hqml/
│       ├── config/
│       │   ├── constants.py          — hyperparameters and device configuration
│       │   └── experiment_config.py  — experiment configuration dataclass
│       │
│       ├── data/
│       │   ├── download.py
│       │   ├── preprocess.py
│       │   ├── corpus.py
│       │   ├── dataset.py
│       │   └── dataloader.py
│       │
│       ├── models/
│       │   ├── classical/
│       │   │   └── lstm.py
│       │   │
│       │   └── quantum/
│       │       ├── quantum_layer.py  — PennyLane variational circuit (QNode + TorchLayer)
│       │       └── hybrid_lstm.py    — LSTM+PQC hybrid model
│       │
│       ├── training/
│       │   ├── trainer.py            — training loop with gradient variance tracking
│       │   ├── evaluator.py          — loss and perplexity evaluation
│       │   ├── train_lstm.py         — classical LSTM training script
│       │   └── train_hybrid_lstm.py  — hybrid model training script
│       │
│       ├── analysis/
│       │   └── circuit_analysis.py  — expressibility and entanglement capability metrics
│       │
│       └── experiments/
│           └── run_experiments.py   — 65-config experiment grid (classical vs hybrid)
│
├── tests/
│   ├── test_corpus.py
│   ├── test_dataset.py
│   ├── test_dataloader.py
│   ├── test_lstm.py
│   ├── test_train_lstm.py
│   ├── test_trainer.py
│   ├── test_evaluator.py
│   ├── test_hybrid_lstm.py
│   ├── test_train_hybrid_lstm.py
│   └── test_circuit_analysis.py
│
├── requirements.txt
└── pyproject.toml
```

## Installation

```bash
# Clone the repository
git clone https://github.com/Kacper-Jasinski/hybrid-quantum-language-models.git
cd hybrid-quantum-language-models

# Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / macOS

# Install PyTorch with CUDA 12.8 support (skip --index-url for CPU-only)
pip install torch --index-url https://download.pytorch.org/whl/cu128

# Install all remaining dependencies
pip install -r requirements.txt

# Install the package in editable mode
pip install -e .
```

## Quantum device configuration

The quantum simulation backend is resolved automatically at import time by `_resolve_quantum_device()` in `src/hqml/config/constants.py`. No manual configuration is needed — the fastest available backend is selected:

| Priority | Device | Description | Requirement |
|---|---|---|---|
| 1 | `"lightning.gpu"` | GPU simulation, fastest | Linux+CUDA only — see install below |
| 2 | `"lightning.qubit"` | C++ CPU simulation, ~10x faster than default | Included in requirements |
| 3 | `"default.qubit"` | Pure Python simulation, slowest | None |

To enable GPU simulation on Linux with a CUDA-capable GPU:

```bash
pip install "pennylane-lightning[gpu]==0.44.0" custatevec-cu12
```

On Windows or macOS, or when the GPU packages are not installed, the project falls back to `lightning.qubit` automatically and runs without any changes.

> **Note:** `lightning.gpu` and the statevector-based circuit analysis metrics (`expressibility`, `entanglement_capability`) require quantum simulation and are not compatible with real quantum hardware. Real hardware support for the training pipeline is possible via PennyLane device plugins (e.g. `pennylane-qiskit` for IBM Quantum).

## Running experiments

The full experiment grid (65 configurations) is defined in `src/hqml/experiments/run_experiments.py`. It compares classical LSTM against hybrid LSTM+PQC across encoding types, circuit depths, qubit counts, and 5 random seeds.

```bash
python src/hqml/experiments/run_experiments.py
```

Results are saved to `experiments/results/<run_id>.json` as each run completes. Each file contains the full config, training history, and test metrics.

For a quick single-run test:

```bash
python -c "
from hqml.data.corpus import TextCorpus
from hqml.config.constants import PROCESSED_CORPUS_PATH
from hqml.config.experiment_config import ExperimentConfig
from hqml.experiments.run_experiments import run_single_experiment

corpus = TextCorpus(PROCESSED_CORPUS_PATH)
config = ExperimentConfig(run_id='test', model_type='classical', seed=42, epochs=1)
results = run_single_experiment(config, corpus)
print(results['test_metrics'])
"
```

## Status

All implementation tasks complete — ready for experiments:

- Classical LSTM baseline with full training pipeline
- Hybrid LSTM+PQC with angle and amplitude encoding
- Gradient variance tracking for barren plateau analysis
- Circuit analysis: expressibility (Sim et al. 2019) and entanglement capability (Meyer-Wallach measure)
- Full test coverage across all modules
- Experiment runner with 65-config grid (5 seeds × classical + hybrid variants)
