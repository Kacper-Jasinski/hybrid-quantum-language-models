import torch
from torch.utils.data import Dataset
from pathlib import Path
from hqml.config.constants import ENCODING, BLOCK_SIZE, PROCESSED_CORPUS_PATH


class TextDataset(Dataset):
    """
    Dataset for next-token prediction on a character-level language model.
    """

    def __init__(self, 
                 corpus_path: Path = PROCESSED_CORPUS_PATH, 
                 block_size: int = BLOCK_SIZE, 
                 encoding: str = ENCODING
                 ) -> None:
        """
        Creates dataset from the corpus .txt file.
        Assigns itself block size for next token prediction.
        Assigns attributes mapping string to index and index to string.
        Then encodes it to tensor.
        """

        self.block_size = block_size
        text = self._load_text(corpus_path, encoding)
        self.stoi, self.itos = self._build_vocab(text)
        self.data = self._encode(text)

        self.stoi: dict[str, int]
        self.itos: dict[int, str]
        self.data: torch.Tensor
        self.vocab_size: int


    def _load_text(self, corpus_path: Path, encoding: str) -> str:
        """
        Internal method used to load passed .txt corpus and return it as str.
        """

        with open(corpus_path, 'r', encoding=encoding) as f:
            return f.read()


    def _build_vocab(self, 
                     text: str
                     ) -> tuple[dict[str, int], dict[int, str]]:
        """
        Internal method builds vocabulary from passed string.
        Locally creates a sorted list of unique characters from text.
        Saves length of the list to attribute.
        Returns a tuple of dictionaries containing two mappings.
        string to index maping (stoi) and index to string (itos).
        """

        chars = sorted(list(set(text)))
        self.vocab_size = len(chars)
        stoi = {ch: i for i, ch in enumerate(chars)}
        itos = {i: ch for ch, i in stoi.items()}
        return stoi, itos


    def _encode(self, text: str) -> torch.Tensor:
        """
        Internal method encodes text to a token sequence.
        """

        encoded = [self.stoi[ch] for ch in text]
        return torch.tensor(encoded, dtype=torch.long)


    def __len__(self) -> int:
        return len(self.data) - self.block_size


    def __getitem__(self, idx: int) -> tuple[torch.Tensor, torch.Tensor]:
        x = self.data[idx: idx + self.block_size]
        y = self.data[idx + 1: idx + self.block_size + 1]
        return x, y
