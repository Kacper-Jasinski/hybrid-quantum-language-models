# hybrid-quantum-language-models\src\hqml\models\quantum\hybrid_lstm.py

import torch
import torch.nn as nn
from hqml.config.constants import EMBEDDING_DIM, ENCODING_TYPE, HIDDEN_DIM, NUM_LAYERS, DROPOUT, NUM_LAYERS_QUANTUM, NUM_QUBITS, QUANTUM_DEVICE
from hqml.models.quantum.quantum_layer import QuantumLayer

class HybridCharLSTM(nn.Module):
    """
    Hybrid character-level language model for next-token prediction 
    combining a classical LSTM backbone with a quantum circuit bottleneck.

    Architecture:
        Embedding(vocab_size, embedding_dim)
        -> LSTM(embedding_dim, hidden_dim)
        -> Linear(hidden_dim, num_qubits / 2**num_qubits)
        -> QuantumLayer(num_qubits, encoding_type)
        -> Linear(num_qubits, vocab_size)

    Args:
        vocab_size (int): Size of vocabulary.
        embedding_dim (int): Number of embedding dimensions.
        hidden_dim (int): Number of hidden layer dimensions.
        num_layers (int): Number of stacked LSTM layers.
        dropout (float): Dropout probability applied between LSTM layers,
            only active when num_layers > 1.
        num_qubits (int): Number of qubits in the circuit (= width of the quantum layer).
        num_layers_quantum (int): Number of variational layers inside the quantum
            (controls its expressiveness).
        encoding_type (str): Quantum encoding strategy.
            - "angle":     uses AngleEmbedding     (input size = num_qubits), 
            - "amplitude": uses AmplitudeEmbedding (input size = 2^num_qubits). 
    """

    def __init__(
            self,
            vocab_size: int,
            embedding_dim: int = EMBEDDING_DIM,
            hidden_dim: int = HIDDEN_DIM,
            num_layers: int = NUM_LAYERS,
            num_qubits: int = NUM_QUBITS,
            num_layers_quantum: int = NUM_LAYERS_QUANTUM,
            dropout: float = DROPOUT,
            encoding_type: str = ENCODING_TYPE,
            quantum_device: str = QUANTUM_DEVICE
        ) -> None:
        super().__init__()

        self.vocab_size = vocab_size
        self.embedding_dim = embedding_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        self.encoding_type = encoding_type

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

        self.pre_quantum = nn.Linear(
            in_features=hidden_dim,
            out_features=2**num_qubits if self.encoding_type == "amplitude" else num_qubits
        )

        self.quantum = QuantumLayer(
            num_qubits=num_qubits,
            num_layers=num_layers_quantum,
            encoding_type=encoding_type,
            quantum_device=quantum_device
        )

        self.fc = nn.Linear(
            in_features=num_qubits,
            out_features=vocab_size
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Runs the hybrid forward pass through six stages:
        1. Embedding: maps integer token indices to dense vectors.
        2. LSTM: processes the full sequence, capturing temporal dependencies.
        3. Bottleneck: Depending on encoding_type compresses each hidden state
            from hidden_dim via a linear projection, matching the quantum circuit input width.
            - "angle":     projects hidden_dim to num_qubits
            - "amplitude": projects hidden_dim to 2**num_qubits
        4. If encoding_type=="angle": applies tanh(x) * pi to map activations into (-pi, pi),
            producing valid RY rotation angles for AngleEmbedding.
        5. Quantum circuit: encodes each token vector into qubit rotations, applies
            entangling variational layers, and reads out Pauli-Z expectation values.
        6. Output projection: maps quantum outputs back to vocab_size logits.

        Args:
            x (torch.Tensor): Integer token indices (B, T),
                where B is batch size and T is sequence length.

        Returns:
            logits (torch.Tensor): Unnormalized log-probabilities (B, T, vocab_size).
        """

        x = self.embedding(x)
        x, _ = self.lstm(x)
        x = self.pre_quantum(x)
        if self.encoding_type == "angle":
            x = torch.tanh(x) * torch.pi
        x = self.quantum(x)
        logits = self.fc(x)

        return logits