# hybrid-quantum-language-models/tests/test_lstm.py

import torch
from hqml.models.classical.lstm import CharLSTM

def test_lstm_output_shape():
    """Forward pass must return logits of shape (batch_size, block_size, vocab_size)."""
    vocab_size = 10
    block_size = 4
    batch_size = 2

    model = CharLSTM(vocab_size=vocab_size)

    x = torch.randint(0, vocab_size, (batch_size, block_size))

    logits = model(x)

    assert logits.shape == (batch_size, block_size, vocab_size)


def test_lstm_deterministic_eval_mode():
    """Model in eval mode must produce identical outputs for the same input."""
    vocab_size = 15

    model = CharLSTM(vocab_size=vocab_size)

    model.eval()

    x = torch.randint(0, vocab_size, (1, 5))

    y1 = model(x)
    y2 = model(x)

    assert torch.equal(y1, y2)


def test_lstm_backward_pass():
    """All model parameters must receive gradients after a backward pass."""
    vocab_size = 20

    model = CharLSTM(vocab_size=vocab_size)

    x = torch.randint(0, vocab_size, (2, 5))

    logits = model(x)
    loss = logits.mean()
    loss.backward()

    for param in model.parameters():
        assert param.grad is not None
