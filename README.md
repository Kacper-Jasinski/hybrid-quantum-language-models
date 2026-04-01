# Hybrid Quantum-Classical Language Models

Master's thesis project by Kacper Jasiński, Warsaw School of Economics.

## Objective
Comparison of a classical and a hybrid quantum-classical model
for next-token prediction on a small-vocabulary dataset.

## Technologies
- Python
- PyTorch
- PennyLane

## Project structure
The project follows a modular, pipeline-oriented structure:
```text
hybrid-quantum-language-models/
├── src/
│   └── hqml/
│       ├── config/
│       │   └── constants.py
│       │
│       ├── data/
│       │   ├── download.py
│       │   ├── transform.py
│       │   ├── corpus.py
│       │   ├── dataset.py
│       │   └── dataloader.py
│       │
│       ├── models/
│       │   ├── classical/
│       │   │   └── lstm.py
│       │   │
│       │   └── quantum/
│       │       ├── quantum_layer.py
│       │       └── hybrid_lstm.py
│       │
│       └── training/
│           ├── train_lstm.py
│           ├── trainer.py
│           ├── evaluator.py
│           └── train_hybrid_lstm.py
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
│   └── test_train_hybrid_lstm.py
│
└── pyproject.toml
```

## Status
Classical LSTM baseline and hybrid quantum-classical model complete, both with full test coverage.
