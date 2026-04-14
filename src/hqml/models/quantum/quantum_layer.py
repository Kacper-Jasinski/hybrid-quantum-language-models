# hybrid-quantum-language-models\src\hqml\models\quantum\quantum_layer.py

import pennylane as qml
import torch
import torch.nn as nn
from hqml.config.constants import ENCODING_TYPE, NUM_QUBITS, NUM_LAYERS_QUANTUM, QUANTUM_DEVICE


def _build_circuit(num_qubits: int, encoding_type: str, quantum_device: str) -> qml.QNode:
    """Build a variational quantum circuit as a PennyLane QNode."""

    dev = qml.device(quantum_device, wires=num_qubits)

    @qml.qnode(dev, interface="torch", diff_method="adjoint")
    def circuit(inputs: torch.Tensor, weights: torch.Tensor) -> list:
        if encoding_type == "angle":
            qml.AngleEmbedding(inputs, wires=range(num_qubits), rotation="Y")
        elif encoding_type == "amplitude":
            qml.AmplitudeEmbedding(inputs, wires=range(num_qubits), normalize=True)
        else:
            raise ValueError(f"Unknown encoding_type: '{encoding_type}'. Use 'angle' or 'amplitude'.")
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
        encoding_type (str): Quantum encoding strategy.
            - "angle":     uses AngleEmbedding     (input size = num_qubits), 
            - "amplitude": uses AmplitudeEmbedding (input size = 2^num_qubits). 
            Defaults to "angle".
        quantum_device (str): PennyLane device to run the quantum circuit on. Defaults to "lightning.qubit".
    """

    def __init__(
            self, 
            num_qubits: int = NUM_QUBITS, 
            num_layers: int = NUM_LAYERS_QUANTUM,
            encoding_type: str = ENCODING_TYPE,
            quantum_device: str = QUANTUM_DEVICE
        ) -> None:
        super().__init__()
        self.num_qubits = num_qubits
        self.num_layers = num_layers
        self.encoding_type = encoding_type
        self.quantum_device = quantum_device

        circuit = _build_circuit(num_qubits, encoding_type, quantum_device)
        weight_shapes = {"weights": (num_layers, num_qubits)}
        self.qlayer = qml.qnn.TorchLayer(circuit, weight_shapes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Applies the variational quantum circuit to each token vector independently.
        Flattens the sequence dimension to process tokens one by one through the
        PennyLane TorchLayer, then restores the original shape.

        Args:
             x (torch.Tensor): Continuous-valued input. Shape depends on encoding_type:
                - "angle":     (B, T, num_qubits)
                - "amplitude": (B, T, 2^num_qubits),
                where B is batch size, T is sequence length, and num_qubits is the number of qubits.
                Values for "angle" encoding should be in range [0, pi].
        
        Returns:
            out (torch.Tensor): Pauli-Z expectation values of shape (B, T, num_qubits),
                with each value in the range [-1, 1].
        """
        
        B, T, Q = x.shape
        x_flat = x.reshape(B * T, Q)
        out = self.qlayer(x_flat)
        return out.reshape(B, T, self.num_qubits)
