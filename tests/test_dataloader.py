import torch
from hqml.data.dataset import TextDataset
from hqml.data.dataloader import create_dataloader
from hqml.config.constants import ENCODING


def test_dataloader_batch_shapes_polish(tmp_path):

    text = 'Zażółć gęślą jaźń' * 3
    file_path = tmp_path / 'text.txt'
    file_path.write_text(text, encoding=ENCODING)

    dataset = TextDataset(
        file_path=file_path,
        block_size=4,
        split='train',
        normalize=False
    )

    loader = create_dataloader(
        dataset=dataset,
        batch_size=2,
        shuffle=False,
    )

    x, y = next(iter(loader))

    assert isinstance(x, torch.Tensor)
    assert isinstance(y, torch.Tensor)

    assert x.shape == (2, 4)
    assert y.shape == (2, 4)


def test_dataloader_no_shuffle_deterministic_polish(tmp_path):

    text = 'Zażółć gęślą jaźń' * 4
    file_path = tmp_path / 'text.txt'
    file_path.write_text(text, encoding=ENCODING)

    dataset = TextDataset(
        file_path=file_path,
        block_size=4,
        split='train',
        normalize=False
    )

    loader1 = create_dataloader(dataset, batch_size=2, shuffle=False)
    loader2 = create_dataloader(dataset, batch_size=2, shuffle=False)

    batches1 = list(loader1)
    batches2 = list(loader2)

    for (x1, y1), (x2, y2) in zip(batches1, batches2):
        assert torch.equal(x1,x2)
        assert torch.equal(y1,y2)