# hybrid-quantum-language-models\src\hqml\models\quantum\quantum_layer.py

import pennylane as qml
import torch
import torch.nn as nn
from hqml.config.constants import N_QUBITS, N_LAYERS_QUANTUM


def _build_circuit(n_qubits: int) -> qml.QNode:
    """Build a variational quantum circuit as a PennyLane QNode."""

    dev = qml.device("default.qubit", wires=n_qubits)

    @qml.qnode(dev, interface="torch")
    def circuit(inputs: torch.Tensor, weights: torch.Tensor) -> list:
        qml.AngleEmbedding(inputs, wires=range(n_qubits), rotation="Y")
        qml.BasicEntanglerLayers(weights, wires=range(n_qubits))
        return [qml.expval(qml.PauliZ(i)) for i in range(n_qubits)]

    return circuit


class QuantumLayer(nn.Module):
    """
    Variational quantum circuit layer wrapping a PennyLane QNode as a PyTorch module.
    Encodes n_qubits input angles via RY rotations, applies entangling variational
    layers, and returns n_qubits Pauli-Z expectation values.
    """

    def __init__(self, n_qubits: int = N_QUBITS, n_layers: int = N_LAYERS_QUANTUM) -> None:
        super().__init__()
        self.n_qubits = n_qubits
        self.n_layers = n_layers

        circuit = _build_circuit(n_qubits)
        weight_shapes = {"weights": (n_layers, n_qubits)}
        self.qlayer = qml.qnn.TorchLayer(circuit, weight_shapes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass must apply the quantum circuit to each token vector independently.
        Input shape:  (B, T, n_qubits)
        Output shape: (B, T, n_qubits)
        """
        
        B, T, Q = x.shape
        x_flat = x.reshape(B * T, Q)
        out = self.qlayer(x_flat)
        return out.reshape(B, T, Q)
