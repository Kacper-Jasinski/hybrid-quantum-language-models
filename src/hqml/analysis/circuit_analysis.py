# hybrid-quantum-language-models/src/hqml/analysis/circuit_analysis.py

import pennylane as qml
import numpy as np
from hqml.config.constants import QUANTUM_DEVICE, NUM_QUBITS, NUM_LAYERS_QUANTUM


def _state_circuit(num_qubits: int, quantum_device: str) -> qml.QNode:
    dev = qml.device(quantum_device, wires=num_qubits)

    @qml.qnode(dev)
    def circuit(params: np.ndarray) -> np.ndarray:
        qml.BasicEntanglerLayers(params, wires=range(num_qubits))
        return qml.state()

    return circuit


def expressibility(
        num_qubits: int = NUM_QUBITS, 
        num_layers: int = NUM_LAYERS_QUANTUM,
        quantum_device: str = QUANTUM_DEVICE,
        num_samples: int = 1000, 
        num_bins: int = 75
    ) -> float:
    """
    Calculate the expressibility of a quantum circuit.
    Implements the Sim et al. (2019) expressibility measure,
        which quantifies how uniformly a circuit covers the Hilbert space.
    KL(P_PQC || P_Haar) = Σ P_PQC(F) · log(P_PQC(F) / P_Haar(F)),
        where F is the fidelity between two states produced by random parameter pairs,
        P_PQC is the circuit's empirical fidelity distribution,
        and P_Haar(F) = (2^n - 1)(1 - F)^(2^n - 2) is the analytical Haar distribution.
    Ranges from 0 (perfectly Haar-like) to ∞. Lower values indicate higher expressibility.

    Args:
        num_qubits (int): The number of qubits in the circuit.
        num_layers (int): The number of layers in the circuit.
        device (str): PennyLane device to run the quantum circuit on.
        num_samples (int): The number of random states to sample for the analysis.
        num_bins (int): The number of bins to use for the histogram.

    Returns:
        kl_divergence (float): Ranges from 0 (perfectly Haar-like) to ∞.
            Lower values indicate higher expressibility.
    """

    # Build the quantum circuit and sample random states
    qc = _state_circuit(num_qubits, quantum_device)
    fidelities = []

    for _ in range(num_samples):
        # Sample random parameters for the circuits and compute the resulting states
        params1 = np.random.uniform(0, 2 * np.pi, (num_layers, num_qubits))
        params2 = np.random.uniform(0, 2 * np.pi, (num_layers, num_qubits))
        state1 = np.array(qc(params1))
        state2 = np.array(qc(params2))

        # Calculate the fidelity between the two states
        inner_product = np.dot(state1.conj(), state2)
        fidelity = float(np.abs(inner_product) ** 2)
        fidelities.append(fidelity)

    # Calculate the probability distribution of the fidelities and compare it to the Haar distribution
    counts, bin_edges = np.histogram(fidelities, bins=num_bins, range=(0, 1))
    p_pqc = counts / np.sum(counts)
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
    dim = 2 ** num_qubits
    p_haar = (dim - 1) * (1 - bin_centers) ** (dim - 2)
    p_haar /= np.sum(p_haar)

    # Calculate the KL divergence between the two distributions
    epsilon = 1e-10
    p_pqc = p_pqc + epsilon
    p_haar = p_haar + epsilon
    kl_divergence = np.sum(p_pqc * np.log(p_pqc / p_haar))

    return kl_divergence


def entanglement_capability(
        num_qubits: int = NUM_QUBITS, 
        num_layers: int = NUM_LAYERS_QUANTUM,
        quantum_device: str = QUANTUM_DEVICE,
        num_samples: int = 1000
    ) -> float:
    """
    Calculate the entanglement capability of a quantum circuit.
    Uses the Meyer-Wallach measure of global entanglement,
        which quantifies how well a circuit can generate entanglement across all qubits.
    Q(|ψ⟩) = (2/n) · Σᵢ (1 - Tr(ρᵢ²)),
        where ρᵢ is the reduced density matrix of qubit i — obtained by tracing out all other qubits.
    Tr(ρᵢ²) is the purity of qubit i in reduced density matrix form.
        Ranges from 0 (fully separable) to 1 (maximally entangled). Higher values indicate greater entanglement capability.

    Args:
        num_qubits (int): The number of qubits in the circuit.
        num_layers (int): The number of layers in the circuit.
        device (str): PennyLane device to run the quantum circuit on.
        num_samples (int): The number of random states to sample for the analysis.

    Returns:
        mw_entanglement (float): Ranges from 0 (fully separable) to 1 (maximally entangled).
            Higher values indicate greater entanglement capability.
    """

    # Build the quantum circuit and sample random states
    qc = _state_circuit(num_qubits, quantum_device)
    mw_entanglement = 0.0

    for _ in range(num_samples):
        params = np.random.uniform(0, 2 * np.pi, (num_layers, num_qubits))
        psi = np.array(qc(params))
        psi_t = psi.reshape([2] * num_qubits)

        # Calculate the entanglement entropy for each qubit by tracing out the others
        q = 0.0
        for i in range(num_qubits):
            other_axes = [j for j in range(num_qubits) if j != i]
            rho = np.tensordot(psi_t, psi_t.conj(), axes=(other_axes, other_axes))
            purity = np.trace(rho @ rho).real
            q += (1 - purity)

        # Normalize the entanglement measure by the number of qubits
        q = q * (2 / num_qubits)
        mw_entanglement += q

    return mw_entanglement / num_samples
