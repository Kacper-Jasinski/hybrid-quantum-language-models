# Import libraries
import requests
from pathlib import Path

# Define global variables
ROOT = Path(__file__).resolve().parents[2]
URL = 'https://wolnelektury.pl/media/book/txt/pan-tadeusz.txt'
RAW_DIR = ROOT / 'data' / 'raw'
RAW_PATH = RAW_DIR / 'corpus.txt'


def main():
    download_corpus()


# Function creating RAW_DIR directory and checks if RAW_PATH exists there, else it downloads the file from URL and writes to RAW_PATH
def download_corpus():

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    if RAW_PATH.exists():
        print(f'{RAW_PATH.name} already exists in {RAW_DIR.name} directory.')
    else:
        response = requests.get(URL)
        response.raise_for_status()
        text = response.text

        with open(RAW_PATH, 'w', encoding='utf-8') as f:
            f.write(text)

        print(f'{RAW_PATH.name} downloaded successfully and saved in {RAW_DIR.name} directory.')


# Run script if called from __main__
if __name__ == '__main__':
    main()
