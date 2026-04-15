# hybrid-quantum-language-models\src\hqml\config\experiment_config.py

from dataclasses import dataclass
from typing import Optional
from hqml.config.constants import BATCH_SIZE, BLOCK_SIZE, EMBEDDING_DIM, EPOCHS, HIDDEN_DIM, LEARNING_RATE, NUM_LAYERS, NUM_LAYERS_QUANTUM, NUM_QUBITS, QUANTUM_DEVICE


@dataclass
class ExperimentConfig:
    """
    Configuration for a single experiment run.
    Defines all hyperparameters needed to reproduce a training run exactly.

    Varied across experiments: model_type, encoding_type, num_qubits,
        num_layers_quantum, seed.
    Fixed across experiments: all remaining fields — kept constant to isolate
        the effect of the quantum component.
    """

    run_id: str
    seed: int = 42
    model_type: str = "classical"
    encoding_type: Optional[str] = None
    bottleneck_dim: Optional[int] = None
    epochs: int = EPOCHS
    learning_rate: float = LEARNING_RATE
    embedding_dim: int = EMBEDDING_DIM
    hidden_dim: int = HIDDEN_DIM
    block_size: int = BLOCK_SIZE
    batch_size: int = BATCH_SIZE
    num_layers_classical: int = NUM_LAYERS
    num_layers_quantum: int = NUM_LAYERS_QUANTUM
    num_qubits: int = NUM_QUBITS
    quantum_device: str = QUANTUM_DEVICE
    diff_method: Optional[str] = None  # "backprop" for hybrid; None for classical