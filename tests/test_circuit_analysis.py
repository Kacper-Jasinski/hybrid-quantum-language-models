# hybrid-quantum-language-models/tests/test_circuit_analysis.py

from hqml.analysis.circuit_analysis import expressibility
from hqml.analysis.circuit_analysis import entanglement_capability


def test_expressibility_returns_non_negative_float():
    """Expressibility must return a non-negative float."""

    num_qubits = 2
    num_layers = 1
    num_samples = 50

    kl_divergence = expressibility(num_qubits=num_qubits, num_layers=num_layers, num_samples=num_samples)

    assert isinstance(kl_divergence, float)
    assert kl_divergence >= 0


def test_entanglement_capability_is_in_valid_range():
    """Entanglement capability must be a float between 0 and 1."""

    num_qubits = 2
    num_layers = 1
    num_samples = 50
    mw_entanglement = entanglement_capability(num_qubits=num_qubits, num_layers=num_layers, num_samples=num_samples)

    assert mw_entanglement >= 0
    assert mw_entanglement <= 1


def test_deeper_circuit_is_more_expressive():
    """A deeper circuit must  produce lower KL divergence than a shallow one."""

    num_qubits = 2
    num_samples = 200
    num_bins = 10
    kl_divergence_shallow = expressibility(num_qubits, num_layers=1, num_samples=num_samples, num_bins=num_bins)
    kl_divergence_deep = expressibility(num_qubits, num_layers=4, num_samples=num_samples, num_bins=num_bins)

    assert kl_divergence_deep < kl_divergence_shallow
