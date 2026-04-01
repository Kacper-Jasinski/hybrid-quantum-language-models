# hybrid-quantum-language-models\src\hqml\models\quantum\quantum_layer.py

import pennylane as qml
import torch
import torch.nn as nn
from hqml.config.constants import NUM_QUBITS, NUM_LAYERS_QUANTUM


def _build_circuit(num_qubits: int) -> qml.QNode:
    """Build a variational quantum circuit as a PennyLane QNode."""

    dev = qml.device("default.qubit", wires=num_qubits)

    @qml.qnode(dev, interface="torch")
    def circuit(inputs: torch.Tensor, weights: torch.Tensor) -> list:
        qml.AngleEmbedding(inputs, wires=range(num_qubits), rotation="Y")
        qml.BasicEntanglerLayers(weights, wires=range(num_qubits))
        return [qml.expval(qml.PauliZ(i)) for i in range(num_qubits)]

    return circuit


class QuantumLayer(nn.Module):
    """
    Variational quantum circuit layer wrapping a PennyLane QNode as a PyTorch module.
    Encodes num_qubits input angles via RY rotations, applies entangling variational
    layers, and returns num_qubits Pauli-Z expectation values.

    Args:
        num_qubits (int): Number of qubits in a quantum layer.
        num_layers (int): Number of stacked quantum layers.
    """

    def __init__(self, num_qubits: int = NUM_QUBITS, num_layers: int = NUM_LAYERS_QUANTUM) -> None:
        super().__init__()
        self.num_qubits = num_qubits
        self.num_layers = num_layers

        circuit = _build_circuit(num_qubits)
        weight_shapes = {"weights": (num_layers, num_qubits)}
        self.qlayer = qml.qnn.TorchLayer(circuit, weight_shapes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Applies the variational quantum circuit to each token vector independently.
        Flattens the sequence dimension to process tokens one by one through the
        PennyLane TorchLayer, then restores the original shape.

        Args:
            x (torch.Tensor): Continuous-valued input of shape (B, T, num_qubits),
                where B is batch size, T is sequence length, and num_qubits is
                the number of qubits. Values should be in range [0, pi] to serve
                as valid RY rotation angles.
        
        Returns:
            out (torch.Tensor): Pauli-Z expectation values of shape (B, T, num_qubits),
                with each value in the range [-1, 1].
        """
        
        B, T, Q = x.shape
        x_flat = x.reshape(B * T, Q)
        out = self.qlayer(x_flat)
        return out.reshape(B, T, Q)
