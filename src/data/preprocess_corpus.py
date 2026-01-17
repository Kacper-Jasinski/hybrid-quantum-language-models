# Import libraries
from pathlib import Path
from download_corpus import RAW_PATH, ROOT

# Define global variables
PROCESSED_DIR = ROOT / 'data' / 'processed'
PROCESSED_PATH = PROCESSED_DIR / 'corpus.txt'


def main():
    text = load_text()
    save_text(text)


# Function checking if RAW_PATH exists then reads it and returns text with standardized ends of lines. Else raise FileNotFoundError
def load_text():

    if RAW_PATH.exists():
        with open(RAW_PATH, 'r', encoding='utf-8') as f:
            text = f.read()

        text.replace('\r\n', '\n').replace('\r', '\n')
        print(f'{RAW_PATH.name} successfully loaded.')
        return text
    else:
        raise FileNotFoundError('Raw corpus not found. Try running download_corpus.py first.')


# Function creating PROCESSED_DIR directory and writing text to PROCESSED_PATH
def save_text(text):

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    with open(PROCESSED_PATH, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f'{PROCESSED_PATH.name} saved in {PROCESSED_DIR.name} directory.')


if __name__ == '__main__':
    main()
