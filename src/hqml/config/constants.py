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
TEST_SIZE = round(1.0 - TRAIN_SIZE - VAL_SIZE, 10)
MAX_CHARS = 60_000   # truncate corpus for quantum simulation feasibility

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
BLOCK_SIZE = 32
BATCH_SIZE = 16
EMBEDDING_DIM = 128
HIDDEN_DIM = 256
NUM_LAYERS = 2
DROPOUT = 0.1
EPOCHS = 10
LEARNING_RATE = 3e-4

# quantum model
NUM_QUBITS = EMBEDDING_DIM // 16
NUM_LAYERS_QUANTUM = 2

# Quantum simulation backend used for all training runs.
# default.qubit supports diff_method="backprop" (fastest for num_qubits < ~18 on simulator).
QUANTUM_DEVICE = "default.qubit"

ENCODING_TYPE = "angle"
