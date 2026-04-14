# hybrid-quantum-language-models\src\hqml\data\dataloader.py
from torch.utils.data import DataLoader
from hqml.data.dataset import TextDataset

def build_dataloader(
    dataset: TextDataset,
    batch_size: int,
    shuffle: bool,
    num_workers: int = 0,
    drop_last: bool = True
) -> DataLoader:
    """An iterator that batches, shuffles, and loads Dataset samples efficiently during model training and evaluation."""

    return DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=shuffle,
        num_workers=num_workers,
        drop_last=drop_last
    )