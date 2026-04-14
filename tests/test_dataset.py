# hybrid-quantum-language-models/tests/test_dataset.py

import torch
from hqml.data.dataset import TextDataset


def test_dataset_next_token_shift():
    """Target sequence must be the input sequence shifted by one position to the right."""
    data = torch.tensor([1, 2, 3, 4, 5])
    dataset = TextDataset(data=data, block_size=3)

    x, y = dataset[0]

    assert torch.equal(x[1:], y[:-1])


def test_dataset_length():
    """Dataset length must equal len(data) - block_size."""
    data = torch.arange(10)
    block_size = 4
    dataset = TextDataset(data, block_size)

    assert len(dataset) == 10 - block_size


def test_dataset_deterministic():
    """Indexing the same dataset twice must return identical (x, y) samples."""
    data = torch.arange(20)
    ds1 = TextDataset(data, block_size=5)
    ds2 = TextDataset(data, block_size=5)

    for i in range(len(ds1)):
        x1, y1 = ds1[i]
        x2, y2 = ds2[i]

        assert torch.equal(x1, x2)
        assert torch.equal(y1, y2)
