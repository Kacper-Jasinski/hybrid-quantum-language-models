# hybrid-quantum-language-models/tests/test_corpus.py

import torch
import pytest
from hqml.data.corpus import TextCorpus
from hqml.config.constants import ENCODING


def test_corpus_handles_polish_characters(tmp_path):
    """Corpus must preserve Polish characters in the vocabulary when normalize=False."""
    text = 'Zażółć gęślą jaźń' * 3
    file_path = tmp_path / 'text.txt'
    file_path.write_text(text, encoding=ENCODING)

    corpus = TextCorpus(
        text_path=file_path,
        normalize=False
    )

    for char in 'żółęśąźćń':
        assert char in corpus.stoi


def test_corpus_normalization_removes_polish_diacritics(tmp_path):
    """Normalization must remove all Polish diacritics from the vocabulary."""
    text = 'Zażółć gęślą jaźń'
    file_path = tmp_path / 'text.txt'
    file_path.write_text(text, encoding=ENCODING)

    corpus = TextCorpus(
        text_path=file_path,
        normalize=True
    )

    for char in 'żółęśąźćń':
        assert char not in corpus.stoi


def test_corpus_encoding_deterministic(tmp_path):
    """Encoding the same text twice must produce identical token sequences."""
    text = 'abcabcabc'
    file_path = tmp_path / 'text.txt'
    file_path.write_text(text, encoding=ENCODING)

    c1 = TextCorpus(file_path)
    c2 = TextCorpus(file_path)

    assert torch.equal(c1.encoded, c2.encoded)


def test_corpus_split_sizes(tmp_path):
    """split() must produce train, val, and test sets of the correct sizes."""
    text = 'abcdefghijklmnopqrstuvwxyz'
    file_path = tmp_path / 'text.txt'
    file_path.write_text(text, encoding=ENCODING)

    corpus = TextCorpus(file_path)
    splits = corpus.split(train_ratio=0.6, val_ratio=0.2)

    n = len(corpus.encoded)

    assert len(splits["train"]) == int(n * 0.6)
    assert len(splits["val"]) == int(n * 0.2)
    assert len(splits["test"]) == n - int(n * 0.8)


def test_corpus_invalid_split_ratios_raise(tmp_path):
    """split() must raise AssertionError when train and val ratios sum to more than 1."""
    text = 'abc'
    file_path = tmp_path / 'text.txt'
    file_path.write_text(text, encoding=ENCODING)

    corpus = TextCorpus(file_path)

    with pytest.raises(AssertionError):
        corpus.split(train_ratio=0.8, val_ratio=0.3)
