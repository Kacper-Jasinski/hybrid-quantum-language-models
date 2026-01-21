import torch
import pytest
from hqml.data.dataset import TextDataset
from hqml.config.constants import ENCODING


def test_dataset_handles_polish_characters(tmp_path):
    """Polish diacritics must be preserved"""

    text = 'Zażółć gęślą jaźń' * 3
    file_path = tmp_path / 'text.txt'
    file_path.write_text(text, encoding=ENCODING)

    dataset = TextDataset(
        file_path=file_path,
        block_size=4,
        split='train',
        normalize=False
    )

    for char in 'żółęśąźćń':
        assert char in dataset.vocab


def test_normalization_removes_polish_diacritics(tmp_path):
    """Polish diacritics must be removed"""
    text = 'Zażółć gęślą jaźń'
    file_path = tmp_path / 'text.txt'
    file_path.write_text(text, encoding=ENCODING)

    dataset = TextDataset(
        file_path=file_path,
        block_size=4,
        split='train',
        normalize=True
    )

    for char in 'żółęśąźćń':
        assert char not in dataset.vocab


def test_next_token_shift(tmp_path):

    text = 'gęśla'
    file_path = tmp_path / 'text.txt'
    file_path.write_text(text, encoding=ENCODING)

    dataset = TextDataset(
        file_path=file_path,
        block_size=3,
        split='train',
    )

    x, y = dataset[0]

    assert torch.equal(x[1:], y[:-1])


def test_dataset_deterministic(tmp_path):

    text = 'Zażółć gęślą jaźń' * 5
    file_path = tmp_path / 'text.txt'
    file_path.write_text(text, encoding=ENCODING)

    ds1 = TextDataset(
        file_path=file_path,
        block_size=5,
        split='train',
        normalize=False
    )

    ds2 = TextDataset(
        file_path=file_path,
        block_size=5,
        split='train',
        normalize=False
    )

    assert len(ds1) == len(ds2)

    for i in range(len(ds1)):
        x1, y1 = ds1[i]
        x2, y2 = ds2[i]

        assert torch.equal(x1, x2)
        assert torch.equal(y1, y2)


def test_invalid_split_raises_error(tmp_path):
    """_apply_split should raise ValueError if split is incorrect value"""

    file_path=tmp_path / 'text.txt'
    file_path.write_text('abc', encoding=ENCODING)

    with pytest.raises(ValueError):
        TextDataset(
            file_path=file_path,
            block_size=2,
            split='invalid'
        )


def test_apply_split_train_val_sum_greater_than_one(tmp_path, monkeypatch):
    """_apply_split should raise ValueError if train_size + val_size > 1"""

    text = 'abc'
    file_path = tmp_path / 'text.txt'
    file_path.write_text(text, encoding=ENCODING)

    with pytest.raises(ValueError):
        TextDataset(
            file_path=file_path,
            block_size=2,
            split='train',
            train_size=0.8,
            val_size=0.3
        )


def test_apply_split_none_returns_full_dataset(tmp_path):
    """_apply_split should return the entire text when split=None"""

    text = 'abcdefghij'
    file_path = tmp_path / 'text.txt'
    file_path.write_text(text, encoding='utf-8')

    dataset = TextDataset(file_path=file_path)

    result = dataset._apply_split(text, split=None, train_size=0.8, val_size=0.2)

    assert result == text, "Expected full text when split=None"
    assert len(result) == len(text), "Length of result should match input text"
