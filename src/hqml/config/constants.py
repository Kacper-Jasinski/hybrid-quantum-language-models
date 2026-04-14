# hybrid-quantum-language-models\src\hqml\config\constants.py
from pathlib import Path

# paths
ROOT = Path(__file__).resolve().parents[3]
SRC_PATH = ROOT / "src"
RAW_CORPUS_DIR = ROOT / "data" / "raw"
RAW_CORPUS_PATH = RAW_CORPUS_DIR / "corpus.txt"
PROCESSED_CORPUS_DIR = ROOT / "data" / "processed"
PROCESSED_CORPUS_PATH = PROCESSED_CORPUS_DIR / "corpus.txt"

# data
ENCODING = "utf-8"
TRAIN_SIZE = 0.8
VAL_SIZE = 0.1
MAX_CHARS = 20_000   # truncate corpus for quantum simulation feasibility

# corpus
CORPUS_URL = "https://wolnelektury.pl/media/book/txt/pan-tadeusz.txt"

# normalization
EXPLICIT_REPLACEMENTS = {
    "ł": "l",
    "Ł": "L",
    "ß": "ss",
    "ø": "o",
    "Ø": "O",
}

# model
BLOCK_SIZE = 8
BATCH_SIZE = 8
EMBEDDING_DIM = 128
HIDDEN_DIM = 256
NUM_LAYERS = 2
DROPOUT = 0.1
EPOCHS = 3
LEARNING_RATE = 3e-4

# quantum model
NUM_QUBITS = EMBEDDING_DIM // 16
NUM_LAYERS_QUANTUM = 2

# Quantum simulation backend — resolved at import time, fastest available wins:
#   lightning.gpu   — GPU simulation, Linux+CUDA only, requires custatevec-cu12
#   lightning.qubit — C++ CPU simulation, cross-platform fallback
def _resolve_quantum_device() -> str:
    try:
        import pennylane as qml
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            qml.device("lightning.gpu", wires=1)
        return "lightning.gpu"
    except Exception:
        return "lightning.qubit"

QUANTUM_DEVICE = _resolve_quantum_device()

ENCODING_TYPE = "angle"
