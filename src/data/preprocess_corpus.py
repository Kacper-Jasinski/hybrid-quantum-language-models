from constants import ENCODING, PROCESSED_CORPUS_DIR, PROCESSED_CORPUS_PATH


def main():
    text = load_text(PROCESSED_CORPUS_PATH, 
                     ENCODING
                     )
    save_text(PROCESSED_CORPUS_DIR, 
              PROCESSED_CORPUS_PATH,
              text, 
              ENCODING
              )


def load_text(path, encoding):
    """
    Checks if path already exists.
    If yes reads the path to text variable. Standardizes technical artifacts,
    prints informing message and returns cleaned text.
    Else raise error for missing file.

    Parameters:
        path (pathlib.WindowsPath): Name of the file to be read.
        encoding (str): Read file encoding.

    Returns:
        str
    """

    if path.exists():
        with open(path, 'r', encoding=encoding) as f:
            text = f.read()

        text.replace('\r\n', '\n').replace('\r', '\n')
        print(f'{path.name} successfully loaded.')
        return text
    else:
        raise FileNotFoundError('Raw corpus not found. Try running download_corpus.py first.')


# Function creating PROCESSED_DIR directory and writing text to PROCESSED_PATH
def save_text(dir, path, text, encoding):
    """
    Creates a directory and writes text to the file.
    Prints informing message after action.
    
    Parameters:
        dir (pathlib.WindowsPath): Directory where the file will be saved.
        path (pathlib.WindowsPath): Name of the file to be created.
        text (str): Cleared corpus for further processing.
        encoding (str): Saved file encoding.

    Returns:
        None
    """

    dir.mkdir(parents=True, exist_ok=True)

    with open(path, 'w', encoding=encoding) as f:
        f.write(text)
    print(f'{path.name} saved in {dir.name} directory.')


if __name__ == '__main__':
    main()
