# hybrid-quantum-language-models\src\hqml\models\classical\lstm.py

from typing import Optional
from hqml.config.constants import EMBEDDING_DIM, HIDDEN_DIM, NUM_LAYERS, DROPOUT
import torch
import torch.nn as nn

class CharLSTM(nn.Module):
    """
    Long Short-Term Memory character-level language model for next-token prediction.

    Architecture (no bottleneck):
        Embedding(vocab_size, embedding_dim)
        -> LSTM(embedding_dim, hidden_dim)
        -> Linear(hidden_dim, vocab_size)

    Architecture (with bottleneck):
        Embedding(vocab_size, embedding_dim)
        -> LSTM(embedding_dim, hidden_dim)
        -> Linear(hidden_dim, bottleneck_dim)
        -> Linear(bottleneck_dim, vocab_size)

    Args:
        vocab_size (int): Size of vocabulary.
        embedding_dim (int): Number of embedding dimensions.
        hidden_dim (int): Number of hidden layer dimensions.
        num_layers (int): Number of stacked LSTM layers.
        dropout (float): Dropout probability applied between LSTM layers,
            only active when num_layers > 1.
        bottleneck_dim (int, optional): If set, inserts a linear bottleneck of
            this width between the LSTM and output projection. Set to num_qubits
            to match the hybrid model capacity for a fair comparison.
    """

    def __init__(
        self,
        vocab_size: int,
        embedding_dim: int = EMBEDDING_DIM,
        hidden_dim: int = HIDDEN_DIM,
        num_layers: int = NUM_LAYERS,
        dropout: float = DROPOUT,
        bottleneck_dim: Optional[int] = None
    ) -> None:
        super().__init__()

        self.vocab_size = vocab_size
        self.embedding_dim = embedding_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        self.bottleneck_dim = bottleneck_dim

        self.embedding = nn.Embedding(
            num_embeddings=vocab_size,
            embedding_dim=embedding_dim
        )

        self.lstm = nn.LSTM(
            input_size=embedding_dim,
            hidden_size=hidden_dim,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            batch_first=True
        )

        if bottleneck_dim is not None:
            self.bottleneck = nn.Linear(hidden_dim, bottleneck_dim)
            self.fc = nn.Linear(bottleneck_dim, vocab_size)
        else:
            self.bottleneck = None
            self.fc = nn.Linear(hidden_dim, vocab_size)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Embeds token indices into dense vectors, processes the sequence
        through stacked LSTM layers, and projects each timestep to vocab logits.
        If bottleneck_dim is set, passes through the bottleneck layer first.

        Args:
            x (torch.Tensor): Integer token indices (B, T),
                where B is batch size and T is sequence length.

        Returns:
            logits (torch.Tensor): Unnormalized log-probabilities (B, T, vocab_size).
        """
        x = self.embedding(x)
        x, _ = self.lstm(x)
        if self.bottleneck is not None:
            x = torch.tanh(self.bottleneck(x))
        logits = self.fc(x)

        return logits