# hybrid-quantum-language-models\hqml\data\download.py
import requests
from pathlib import Path
from hqml.config.constants import ENCODING, CORPUS_URL, RAW_CORPUS_DIR, RAW_CORPUS_PATH


def main():
    download_corpus()


def download_corpus(
    url: str = CORPUS_URL, 
    file_dir: Path = RAW_CORPUS_DIR, 
    file_path: Path = RAW_CORPUS_PATH, 
    encoding: str = ENCODING    # Used in file saving only
) -> None:
    """Downloads a raw text corpus from a URL and saves it locally if not already present."""

    file_dir.mkdir(parents=True, exist_ok=True)

    if file_path.exists():
        print(f'{file_path.name} already exists in {file_dir} directory.')
        return

    response = requests.get(url)
    response.raise_for_status()
    text = response.text

    with open(file_path, 'w', encoding=encoding) as f:
        f.write(text)

    print(f'{file_path.name} downloaded successfully and saved in {file_dir} directory.')


if __name__ == '__main__':
    main()
