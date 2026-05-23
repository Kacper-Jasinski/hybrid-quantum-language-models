# hybrid-quantum-language-models/tests/test_trainer.py

import torch
import torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader

from hqml.training.trainer import Trainer


class TinyModel(nn.Module):
    """Minimal sequence model that outputs (B, T, vocab_size) logits."""

    def __init__(self, vocab_size=5):
        super().__init__()
        self.embed = nn.Embedding(vocab_size, 8)
        self.fc = nn.Linear(8, vocab_size)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.fc(self.embed(x))


class TinyQuantumModel(nn.Module):
    """Minimal sequence model with a 'quantum'-named layer for gradient tracking tests."""
    def __init__(self, vocab_size=5):
        super().__init__()
        self.embed = nn.Embedding(vocab_size, 8)
        self.quantum_fc = nn.Linear(8, vocab_size)

    def forward(self, x):
        return self.quantum_fc(self.embed(x))


def make_loader(vocab_size=5, block_size=4, batch_size=2, n_samples=8):
    x = torch.randint(0, vocab_size, (n_samples, block_size))
    y = torch.randint(0, vocab_size, (n_samples, block_size))
    return DataLoader(TensorDataset(x, y), batch_size=batch_size)


def make_trainer(vocab_size=5):
    model = TinyModel(vocab_size)
    optimizer = torch.optim.SGD(model.parameters(), lr=0.01)
    train_loader = make_loader(vocab_size)
    val_loader = make_loader(vocab_size)
    return Trainer(model, train_loader, val_loader, optimizer, device='cpu')


def make_quantum_trainer():
    """Returns a Trainer with a model that has a 'quantum' named parameter."""

    model = TinyQuantumModel()
    optimizer = torch.optim.SGD(model.parameters(), lr=0.01)
    train_loader = make_loader()
    val_loader = make_loader()
    return Trainer(model, train_loader, val_loader, optimizer,
                   device='cpu', track_gradients=True)


def test_train_epoch_returns_float():
    """train_epoch() must return a Python float (the average loss over all batches)."""
    trainer = make_trainer()
    loss, _, _ = trainer.train_epoch()
    assert isinstance(loss, float)


def test_validate_epoch_returns_float():
    """validate_epoch() must return a Python float (the average loss over all batches)."""
    trainer = make_trainer()
    loss = trainer.validate_epoch()
    assert isinstance(loss, float)


def test_train_epoch_loss_is_positive():
    """Cross-entropy loss is always strictly positive."""
    trainer = make_trainer()
    loss, _, _ = trainer.train_epoch()
    assert loss > 0


def test_validate_epoch_loss_is_positive():
    """Cross-entropy loss is always strictly positive."""
    trainer = make_trainer()
    loss = trainer.validate_epoch()
    assert loss > 0


def test_model_in_train_mode_after_train_epoch():
    """train_epoch() must leave the model in training mode for subsequent batches."""
    trainer = make_trainer()
    trainer.train_epoch()
    assert trainer.model.training


def test_model_in_eval_mode_after_validate_epoch():
    """validate_epoch() must switch the model to eval mode (disables dropout etc.)."""
    trainer = make_trainer()
    trainer.validate_epoch()
    assert not trainer.model.training


def test_weights_update_after_train_epoch():
    """Parameters must change after one training epoch (optimizer step is applied)."""
    trainer = make_trainer()
    params_before = [p.clone() for p in trainer.model.parameters()]
    trainer.train_epoch()
    params_after = list(trainer.model.parameters())
    changed = any(not torch.equal(b, a) for b, a in zip(params_before, params_after))
    assert changed


def test_weights_unchanged_after_validate_epoch():
    """validate_epoch() must not modify weights (no backward pass or optimizer step)."""
    trainer = make_trainer()
    params_before = [p.clone() for p in trainer.model.parameters()]
    trainer.validate_epoch()
    params_after = list(trainer.model.parameters())
    unchanged = all(torch.equal(b, a) for b, a in zip(params_before, params_after))
    assert unchanged


def test_train_prints_epoch_losses(capsys):
    """train() must print train and validation loss for every epoch."""
    trainer = make_trainer()
    trainer.train(epochs=2)
    captured = capsys.readouterr()
    assert 'Epoch: 001' in captured.out
    assert 'Epoch: 002' in captured.out
    assert 'Train Loss' in captured.out
    assert 'Validate Loss' in captured.out


def test_train_returns_history_dict():
    """train() must return a dict with train_loss, val_loss, epoch_times lists."""
    trainer = make_trainer()
    history = trainer.train(epochs=2)
    assert isinstance(history, dict)
    assert set(history.keys()) == {
        "train_loss", "val_loss", "epoch_times", "grad_norms",
        "total_training_time_seconds", "best_val_loss", "best_epoch", "grad_details"
    }
    assert len(history["train_loss"]) == 2
    assert len(history["val_loss"]) == 2
    assert len(history["epoch_times"]) == 2


def test_train_epoch_times_are_positive():
    """Each epoch wall-clock time must be strictly positive."""
    trainer = make_trainer()
    history = trainer.train(epochs=1)
    assert history["epoch_times"][0] > 0


def test_train_grad_norms_empty_by_default():
    """train() must return empty grad_norms when track_gradients=False."""
    trainer = make_trainer()
    history = trainer.train(epochs=1)
    assert history["grad_norms"] == {}


def test_train_grad_norms_tracked_for_quantum_params():
    """train() must return one norm per epoch per quantum parameter when track_gradients=True."""
    trainer = make_quantum_trainer()
    history = trainer.train(epochs=2)
    assert len(history["grad_norms"]) > 0
    for name, norms in history["grad_norms"].items():
        assert "quantum" in name or "qlayer" in name
        assert len(norms) == 2
        assert all(isinstance(n, float) for n in norms)
