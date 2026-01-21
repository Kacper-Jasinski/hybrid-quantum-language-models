import unicodedata
import torch
from torch.utils.data import Dataset
from pathlib import Path
from hqml.config.constants import ENCODING, BLOCK_SIZE, PROCESSED_CORPUS_PATH, EXPLICIT_REPLACEMENTS, TRAIN_SIZE, VAL_SIZE


class TextDataset(Dataset):
    """
    Dataset for next-token prediction on a character-level language model.
    """

    def __init__(
        self, 
        file_path: Path = PROCESSED_CORPUS_PATH, 
        block_size: int = BLOCK_SIZE, 
        encoding: str = ENCODING,
        split: str = None,
        normalize: bool = False,
        train_size: float = TRAIN_SIZE,
        val_size: float = VAL_SIZE,
        explicit_replacements: None = None
    ) -> None:
        """
        Creates dataset from the corpus .txt file.
        Assigns itself block size for next token prediction.
        Assigns attributes mapping string to index and index to string.
        Then encodes it to tensor.
        """

        if explicit_replacements is None:
            explicit_replacements = EXPLICIT_REPLACEMENTS.copy()

        text = self._load_text(file_path, encoding)
        text = self._apply_split(text, split, train_size, val_size)

        if normalize:
            text = self._normalize_text(text, explicit_replacements)

        self.block_size = block_size
        self.stoi, self.itos = self._build_vocab(text)
        self.vocab = list(self.stoi.keys())
        self.vocab_size = len(self.vocab)
        self.data = self._encode(text)

        self.block_size: int
        self.stoi: dict[str, int]
        self.itos: dict[int, str]
        self.vocab: list
        self.vocab_size: int
        self.data: torch.Tensor


    def _load_text(self, corpus_path: Path, encoding: str) -> str:
        """
        Internal method used to load passed .txt corpus and return it as str.
        """

        with open(corpus_path, 'r', encoding=encoding) as f:
            return f.read()


    def _build_vocab(
        self, 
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
    

    def _normalize_text(self, text: str, explicit_replacements: dict) -> str:
        
        text = unicodedata.normalize('NFD', text)
        text = ''.join(c for c in text if unicodedata.category(c) != 'Mn')
        text = ''.join(explicit_replacements.get(c, c) for c in text)
        return text
    

    def _apply_split(
        self, 
        text: str, 
        split: str, 
        train_size: float, 
        val_size: float) -> str:
        """
        Internal method to slice text according to split.
        Uses constants train_size and val_size to determine sizes.
        Supports 'train', 'val', 'test'.
        Raises ValueError for invalid splits or if train_size + val_size > 1.
        """
        if split is None:
            return text
    
        if train_size + val_size > 1.0:
            raise ValueError(
                f"train_size + val_size must be <= 1. "
                f"Got train_size={train_size}, val_size={val_size}"
            )

        valid_splits = {"train", "val", "test"}
        if split not in valid_splits:
            raise ValueError(f"Invalid split '{split}'. Must be one of {valid_splits}.")

        n = len(text)
        train_end = int(train_size * n)
        val_end = train_end + int(val_size * n)

        if split == "train":
            return text[:train_end]
        elif split == "val":
            return text[train_end:val_end]
        else:
            return text[val_end:]


    def __len__(self) -> int:
        return len(self.data) - self.block_size


    def __getitem__(self, idx: int) -> tuple[torch.Tensor, torch.Tensor]:
        x = self.data[idx: idx + self.block_size]
        y = self.data[idx + 1: idx + self.block_size + 1]
        return x, y
