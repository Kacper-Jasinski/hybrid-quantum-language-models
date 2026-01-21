# hybrid-quantum-language-models\src\hqml\config\constants.py
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
ENCODING = 'utf-8'
BLOCK_SIZE = 4
TRAIN_SIZE = 0.8
VAL_SIZE = 0.1
CORPUS_URL = 'https://wolnelektury.pl/media/book/txt/pan-tadeusz.txt'
SRC_PATH = ROOT / "src"
RAW_CORPUS_DIR = ROOT / 'data' / 'raw'
RAW_CORPUS_PATH = RAW_CORPUS_DIR / 'corpus.txt'
PROCESSED_CORPUS_DIR = ROOT / 'data' / 'processed'
PROCESSED_CORPUS_PATH = PROCESSED_CORPUS_DIR / 'corpus.txt'
EXPLICIT_REPLACEMENTS = {
    'ł': 'l',
    'Ł': 'L',
    'ß': 'ss',
    'ø': 'o',
    'Ø': 'O',
}
