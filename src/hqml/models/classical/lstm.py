# hybrid-quantum-language-models\src\hqml\models\classical\lstm.py

from hqml.config.constants import EMBEDDING_DIM, HIDDEN_DIM, NUM_LAYERS, DROPOUT
import torch
import torch.nn as nn

class CharLSTM(nn.Module):
    """
    Long Short-Term Memory character-level language model for next-token prediction.

    Architecture:
        Embedding(vocab_size, embedding_dim)
        -> LSTM(embedding_dim, hidden_dim)
        -> Linear(hidden_dim, vocab_size)

    Args:
        vocab_size (int): Size of vocabulary.
        embedding_dim (int): Number of embedding dimensions.
        hidden_dim (int): Number of hidden layer dimensions.
        num_layers (int): Number of stacked LSTM layers.
        dropout (float): Dropout probability applied between LSTM layers,
            only active when num_layers > 1.
    """

    def __init__(
        self,
        vocab_size: int,
        embedding_dim: int = EMBEDDING_DIM,
        hidden_dim: int = HIDDEN_DIM,
        num_layers: int = NUM_LAYERS,
        dropout: float = DROPOUT
    ) -> None:
        super().__init__()

        self.vocab_size = vocab_size
        self.embedding_dim = embedding_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        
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

        self.fc = nn.Linear(
            in_features=hidden_dim,
            out_features=vocab_size
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Embeds token indices into dense vectors, processes the sequence
        through stacked LSTM layers, and projects each timestep to vocab logits.
        
        Args:
            x (torch.Tensor): Integer token indices (B, T),
                where B is batch size and T is sequence length.

        Returns:
            logits (torch.Tensor): Unnormalized log-probabilities (B, T, vocab_size).
        """
        x = self.embedding(x)
        x, _ = self.lstm(x)
        logits = self.fc(x)

        return logits