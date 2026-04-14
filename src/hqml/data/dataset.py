# hybrid-quantum-language-models\hqml\data\dataset.py
import torch
from torch.utils.data import Dataset


class TextDataset(Dataset):
    """A PyTorch Dataset that generates fixed-length input–target token sequences for next-token prediction."""

    def __init__(
        self,
        data: torch.Tensor,
        block_size: int,
    ) -> None:

        self.data = data
        self.block_size = block_size

    def __len__(self) -> int:
        return len(self.data) - self.block_size


    def __getitem__(self, idx: int) -> tuple[torch.Tensor, torch.Tensor]:
        x = self.data[idx: idx + self.block_size]
        y = self.data[idx + 1: idx + self.block_size + 1]
        return x, y
