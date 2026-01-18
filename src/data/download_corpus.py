import requests
from constants import ENCODING, CORPUS_URL, CORPUS_RAW_DIR, CORPUS_RAW_PATH


def main():
    download_corpus(CORPUS_URL, 
                    CORPUS_RAW_DIR, 
                    CORPUS_RAW_PATH, 
                    ENCODING
                    )


def download_corpus(url, dir, path, encoding):
    """
    Creates a directory and checks if path already exists there.
    If yes prints informing message, else gets the text from given url.
    Then creates a path and prints informing message.
    
    Parameters:
        url (str): URL to resource containing .txt extension.
        dir (pathlib.WindowsPath): Directory where the file will be saved.
        path (pathlib.WindowsPath): Name of the file to be created.
        encoding (str): Created file encoding.
    
    Returns:
        None
    """

    dir.mkdir(parents=True, exist_ok=True)

    if path.exists():
        print(f'{path.name} already exists in {dir.name} directory.')
    else:
        response = requests.get(url)
        response.raise_for_status()
        text = response.text

        with open(path, 'w', encoding=encoding) as f:
            f.write(text)
        print(f'{path.name} downloaded successfully and saved in {path.name} directory.')


if __name__ == '__main__':
    main()
