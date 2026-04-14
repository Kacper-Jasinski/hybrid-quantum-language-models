# hybrid-quantum-language-models/tests/test_dataloader.py

import torch
from hqml.data.dataset import TextDataset
from hqml.data.dataloader import build_dataloader


def test_dataloader_batch_shapes():
    """Each batch must contain input and target tensors of shape (batch_size, block_size)."""
    data = torch.arange(50)
    dataset = TextDataset(data, block_size=4)

    loader = build_dataloader(
        dataset=dataset,
        batch_size=2,
        shuffle=False
    )

    x, y = next(iter(loader))

    assert x.shape == (2, 4)
    assert y.shape == (2, 4)


def test_dataloader_no_shuffle_deterministic():
    """Two dataloaders with shuffle=False must yield identical batches in the same order."""
    data = torch.arange(50)
    dataset = TextDataset(data, block_size=4)

    loader1 = build_dataloader(dataset, batch_size=2, shuffle=False)
    loader2 = build_dataloader(dataset, batch_size=2, shuffle=False)

    for (x1, y1), (x2, y2) in zip(loader1, loader2):
        assert torch.equal(x1, x2)
        assert torch.equal(y1, y2)
