# hybrid-quantum-language-models\src\hqml\training\train_hybrid_lstm.py

import torch
import json
from pathlib import Path

from hqml.data.corpus import TextCorpus
from hqml.data.dataset import TextDataset
from hqml.data.dataloader import build_dataloader
from hqml.models.quantum.hybrid_lstm import HybridCharLSTM
from hqml.training.trainer import Trainer
from hqml.training.evaluator import Evaluator

from hqml.config.constants import PROCESSED_CORPUS_PATH, BLOCK_SIZE, BATCH_SIZE, LEARNING_RATE, EPOCHS, TRAIN_SIZE, VAL_SIZE


def main():
    """
    1. Detect and choose device.
    2. Load processed text and split it.
    3. Create datasets of fixed-length sequences.
    4. Create dataloaders.
    5. For each encoding type (angle, amplitude):
        - Build hybrid quantum-classical LSTM model.
        - Create Adam optimizer.
        - Wrap into Trainer and train for EPOCHS.
        - Evaluate on test set.
        - Save results to experiments/.
    """

    # Prefer GPU over CPU
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f'Using device: {device}')

    # Load corpus and extract ids for splitting
    corpus = TextCorpus(PROCESSED_CORPUS_PATH)
    splits = corpus.split(train_ratio=TRAIN_SIZE, val_ratio=VAL_SIZE)
    train_ids = splits['train']
    val_ids = splits['val']
    test_ids = splits["test"]

    train_dataset = TextDataset(train_ids, BLOCK_SIZE)
    val_dataset = TextDataset(val_ids, BLOCK_SIZE)
    test_dataset = TextDataset(test_ids, BLOCK_SIZE)

    train_loader = build_dataloader(
        train_dataset,
        BATCH_SIZE,
        shuffle=True
    )

    val_loader = build_dataloader(
        val_dataset,
        BATCH_SIZE,
        shuffle=False
    )

    test_loader = build_dataloader(
        test_dataset,
        BATCH_SIZE,
        shuffle=False
    )

    vocab_size = corpus.vocab_size
    Path("experiments").mkdir(exist_ok=True)

    for encoding_type in ["angle", "amplitude"]:

        # Create model and optimizer
        model = HybridCharLSTM(vocab_size, encoding_type=encoding_type)
        optimizer = torch.optim.Adam(
            model.parameters(),
            lr=LEARNING_RATE
        )

        # Create trainer
        trainer = Trainer(
            model,
            train_loader,
            val_loader,
            optimizer,
            device,
            track_gradients=True
        )

        # Train the model
        history = trainer.train(EPOCHS)

        # Evaluate the model
        evaluator = Evaluator(
            model,
            test_loader,
            device
        )

        test_metrics = evaluator.evaluate_full()
        print(f"[{encoding_type}] {test_metrics}")

        # Save results in .json format
        results = {"history": history, "test_metrics": test_metrics}
        with open(f"experiments/hybrid_lstm_{encoding_type}_results.json", "w") as f:
            json.dump(results, f, indent=2)


if __name__ == '__main__':
    main()