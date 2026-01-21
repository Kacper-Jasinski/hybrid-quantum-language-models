from pathlib import Path
from hqml.config.constants import ENCODING, RAW_CORPUS_PATH, PROCESSED_CORPUS_DIR, PROCESSED_CORPUS_PATH


def main():
    text = load_text()
    save_text(text)


def load_text(
    file_path: Path = RAW_CORPUS_PATH, 
    encoding: str = ENCODING
) -> str:
    """
    Checks if file_path already exists.
    If yes reads the file_path to text variable. Standardizes technical artifacts,
    prints informing message and returns cleaned text.
    Else raise error for missing file.
    """

    if not file_path.exists():
        raise FileNotFoundError('Raw corpus not found. Try running download_corpus.py first.')
    
    with open(file_path, 'r', encoding=encoding) as f:
        text = f.read()
    text.replace('\r\n', '\n').replace('\r', '\n')
    
    print(f'{file_path.name} successfully loaded.')

    return text


# Function creating PROCESSED_DIR directory and writing text to PROCESSED_PATH
def save_text(
    text: str, 
    dir: Path = PROCESSED_CORPUS_DIR, 
    file_path: Path = PROCESSED_CORPUS_PATH, 
    encoding: str = ENCODING
) -> None:
    """
    Creates a directory and writes text to the file.
    Prints informing message after action.
    """

    dir.mkdir(parents=True, exist_ok=True)

    with open(file_path, 'w', encoding=encoding) as f:
        f.write(text)
    print(f'{file_path.name} saved in {dir} directory.')


if __name__ == '__main__':
    main()
