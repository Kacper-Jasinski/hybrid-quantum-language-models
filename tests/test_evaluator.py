# hybrid-quantum-language-models/tests/test_evaluator.py

import math
import torch
import torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader

from hqml.training.evaluator import Evaluator


class TinyModel(nn.Module):
    """Minimal sequence model that outputs (B, T, vocab_size) logits."""

    def __init__(self, vocab_size=5):
        super().__init__()
        self.embed = nn.Embedding(vocab_size, 8)
        self.fc = nn.Linear(8, vocab_size)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.fc(self.embed(x))


def make_loader(vocab_size=5, block_size=4, batch_size=2, n_samples=8):
    x = torch.randint(0, vocab_size, (n_samples, block_size))
    y = torch.randint(0, vocab_size, (n_samples, block_size))
    return DataLoader(TensorDataset(x, y), batch_size=batch_size)


def make_evaluator(vocab_size=5):
    model = TinyModel(vocab_size)
    loader = make_loader(vocab_size)
    return Evaluator(model, loader, device='cpu')


def test_evaluate_returns_two_values():
    """evaluate() must return exactly two values: (avg_loss, perplexity)."""
    evaluator = make_evaluator()
    result = evaluator.evaluate()
    assert len(result) == 2


def test_evaluate_loss_is_float():
    """The returned average loss must be a Python float (not a tensor)."""
    evaluator = make_evaluator()
    loss, _ = evaluator.evaluate()
    assert isinstance(loss, float)


def test_evaluate_perplexity_is_float():
    """The returned perplexity must be a Python float (not a tensor)."""
    evaluator = make_evaluator()
    _, perplexity = evaluator.evaluate()
    assert isinstance(perplexity, float)


def test_evaluate_loss_is_positive():
    """Cross-entropy loss is always strictly positive."""
    evaluator = make_evaluator()
    loss, _ = evaluator.evaluate()
    assert loss > 0


def test_evaluate_perplexity_equals_exp_loss():
    """Perplexity is defined as exp(avg_loss); verify the computation is correct."""
    evaluator = make_evaluator()
    loss, perplexity = evaluator.evaluate()
    assert math.isclose(perplexity, math.exp(loss), rel_tol=1e-5)


def test_evaluate_perplexity_gte_1():
    """Since loss >= 0, perplexity = exp(loss) must be >= 1."""
    evaluator = make_evaluator()
    _, perplexity = evaluator.evaluate()
    assert perplexity >= 1.0


def test_model_in_eval_mode_after_evaluate():
    """evaluate() must leave the model in eval mode (no dropout / batchnorm effects)."""
    evaluator = make_evaluator()
    evaluator.evaluate()
    assert not evaluator.model.training


def test_weights_unchanged_after_evaluate():
    """evaluate() must not modify model weights (no gradient updates)."""
    evaluator = make_evaluator()
    params_before = [p.clone() for p in evaluator.model.parameters()]
    evaluator.evaluate()
    params_after = list(evaluator.model.parameters())
    unchanged = all(torch.equal(b, a) for b, a in zip(params_before, params_after))
    assert unchanged


def test_top_k_accuracy_returns_float():
    """top_k_accuracy() must return a float in range[0, 1]"""
    evaluator = make_evaluator()
    acc = evaluator.top_k_accuracy(1)
    assert isinstance(acc, float)
    assert 0.0 <= acc <= 1.0


def test_top_5_accuracy_gte_top_1_accuracy():
    """top_k_accuracy(5) must always be greater or equal to top_k_accuracy(1)."""
    evaluator = make_evaluator()
    acc1 = evaluator.top_k_accuracy(1)
    acc5 = evaluator.top_k_accuracy(5)
    assert acc5 >= acc1


def test_evaluate_full_returns_correct_keys():
    """evaluate_full() must return a dict with the avg_loss, perplexity, top1_acc, top5_acc keys."""
    evaluator = make_evaluator()
    result = evaluator.evaluate_full()
    assert set(result.keys()) == {"avg_loss", "perplexity", "top1_acc", "top5_acc"}
