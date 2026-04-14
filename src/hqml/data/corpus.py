# hybrid-quantum-language-models\hqml\data\corpus.py
from pathlib import Path
import torch
import unicodedata
from typing import Tuple, Dict
from hqml.config.constants import ENCODING, EXPLICIT_REPLACEMENTS


class TextCorpus():
    """Represents a raw text corpus responsible for loading, preprocessing, vocabulary construction, encoding, and dataset splitting."""

    def __init__(
        self,
        text_path: Path,
        encoding: str = ENCODING,
        normalize: bool = False,    # WARNING: Applies Unicode normalization and alters the original text if True
    ) -> None:

        self.text = self._load_text(text_path, encoding)
        if normalize:
            self.explicit_replacements = EXPLICIT_REPLACEMENTS.copy()
            self.text = self._normalize_text(self.text, self.explicit_replacements)

        self.stoi, self.itos = self._build_vocab(self.text)
        self.encoded = self._encode(self.text)


    def _load_text(self, corpus_path: Path, encoding: str) -> str:
        """Reads corpus and returns it as a str."""

        with open(corpus_path, 'r', encoding=encoding) as f:
            return f.read()
        

    def _normalize_text(self, text: str, explicit_replacements: dict) -> str:
        """Applies Unicode normalization to text."""
        
        text = unicodedata.normalize('NFD', text)
        text = ''.join(c for c in text if unicodedata.category(c) != 'Mn')
        text = ''.join(explicit_replacements.get(c, c) for c in text)
        return text
    

    def _build_vocab(
        self, 
        text: str
        ) -> Tuple[dict[str, int], dict[int, str]]:
        """Maps string to index (stoi) and index to string (itos)."""

        chars = sorted(list(set(text)))
        self.vocab_size = len(chars)
        stoi = {ch: i for i, ch in enumerate(chars)}
        itos = {i: ch for ch, i in stoi.items()}
        return stoi, itos
    

    def _encode(self, text: str) -> torch.Tensor:
        """Encodes text to a token sequence on character level."""

        encoded = [self.stoi[ch] for ch in text]
        return torch.tensor(encoded, dtype=torch.long)


    def split(
        self,
        train_ratio: float = 0.8,
        val_ratio: float = 0.1,
        data: torch.Tensor = None
    ) -> Dict[str, torch.Tensor]:
        """Splits the corpus to train, val and test sets.

        Args:
            train_ratio (float): Fraction of data for training.
            val_ratio (float): Fraction of data for validation.
            data (torch.Tensor): Optional tensor to split. Defaults to self.encoded.
                Pass a truncated slice to limit corpus size.
        """

        assert train_ratio + val_ratio < 1.0, "Invalid split ratios"

        encoded = data if data is not None else self.encoded
        n = len(encoded)
        train_end = int(n * train_ratio)
        val_end = train_end + int(n * val_ratio)

        return {
            "train": encoded[:train_end],
            "val": encoded[train_end:val_end],
            "test": encoded[val_end:],
        }