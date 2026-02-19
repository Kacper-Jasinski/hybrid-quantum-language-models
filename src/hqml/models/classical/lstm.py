# hybrid-quantum-language-models\src\hqml\models\classical\lstm.py

from hqml.config.constants import EMBEDDING_DIM, HIDDEN_DIM, NUM_LAYERS, DROPOUT
import torch
import torch.nn as nn

class CharLSTM(nn.Module):
    """
    
    """

    def __init__(
        self,
        vocab_size: int,
        embedding_dim: int = EMBEDDING_DIM,
        hidden_dim: int = HIDDEN_DIM,
        num_layers: int = NUM_LAYERS,
        dropout: float = DROPOUT
    ) -> None:
        super(CharLSTM, self).__init__()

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
            
        x = self.embedding(x)
        x, _ = self.lstm(x)
        logits = self.fc(x)

        return logits