import requests
from pathlib import Path
from hqml.config.constants import ENCODING, CORPUS_URL, RAW_CORPUS_DIR, RAW_CORPUS_PATH


def main():
    download_corpus()


def download_corpus(url: str = CORPUS_URL, 
                    dir: Path = RAW_CORPUS_DIR, 
                    path: Path = RAW_CORPUS_PATH, 
                    encoding: str = ENCODING
                    ) -> None:
    """
    Creates a directory and checks if path already exists there.
    If yes prints informing message, else gets the text from given url.
    Then creates a path and prints informing message.
    """

    dir.mkdir(parents=True, exist_ok=True)

    if path.exists():
        print(f'{path.name} already exists in {dir} directory.')
        return

    response = requests.get(url)
    response.raise_for_status()
    text = response.text

    with open(path, 'w', encoding=encoding) as f:
        f.write(text)

    print(f'{path.name} downloaded successfully and saved in {dir} directory.')


if __name__ == '__main__':
    main()
