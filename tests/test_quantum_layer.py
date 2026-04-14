# hybrid-quantum-language-models/tests/test_quantum_layer.py

import torch
from hqml.models.quantum.quantum_layer import QuantumLayer


def test_angle_encoding_output_shape():
    """Angle encoding must return output of shape (B, T, num_qubits)."""
    quantum = QuantumLayer(num_qubits=2, num_layers=1, encoding_type="angle")
    x = torch.rand(2, 3, 2)
    assert quantum(x).shape == (2, 3, 2)


def test_amplitude_encoding_output_shape():
    """Amplitude encoding must return output of shape (B, T, num_qubits) regardless of larger input."""
    quantum = QuantumLayer(num_qubits=2, num_layers=1, encoding_type="amplitude")
    x = torch.rand(2, 3, 4)
    assert quantum(x).shape == (2, 3, 2)


def test_angle_output_range():
    """Pauli-Z expectation values must lie in [-1, 1] for angle encoding."""
    quantum = QuantumLayer(num_qubits=2, num_layers=1, encoding_type="angle")
    x = torch.rand(1, 2, 2) * torch.pi
    out = quantum(x)
    assert out.min() >= -1.0 and out.max() <= 1.0