from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ENCODING = 'utf-8'
CORPUS_URL = 'https://wolnelektury.pl/media/book/txt/pan-tadeusz.txt'
CORPUS_RAW_DIR = ROOT / 'data' / 'raw'
CORPUS_RAW_PATH = CORPUS_RAW_DIR / 'corpus.txt'
PROCESSED_CORPUS_DIR = ROOT / 'data' / 'processed'
PROCESSED_CORPUS_PATH = PROCESSED_CORPUS_DIR / 'corpus.txt'