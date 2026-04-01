# hybrid-quantum-language-models\src\hqml\training\train_hybrid_lstm.py

import torch

from hqml.data.corpus import TextCorpus
from hqml.data.dataset import TextDataset
from hqml.data.dataloader import build_dataloader
from hqml.models.quantum.hybrid_lstm import HybridCharLSTM
from hqml.training.trainer import Trainer

from hqml.config.constants import PROCESSED_CORPUS_PATH, BLOCK_SIZE, BATCH_SIZE, LEARNING_RATE, EPOCHS

def main():
    """
    1. Detect and choose device.
    2. Load processed text and split it.
    3. Create datasets of fixed-length sequences.
    4. Create dataloaders.
    5. Build hybrid quantum-classical LSTM model.
    6. Create Adam optimizer.
    7. Wrap everything into Trainer.
    8. Train model for EPOCHS.
    """

    # Prefer GPU over CPU
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f'Using device: {device}')

    # Load corpus and extract ids for splitting
    corpus = TextCorpus(PROCESSED_CORPUS_PATH)
    splits = corpus.split()
    train_ids = splits['train']
    val_ids = splits['val']

    train_dataset = TextDataset(train_ids, BLOCK_SIZE)
    val_dataset = TextDataset(val_ids, BLOCK_SIZE)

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

    vocab_size = corpus.vocab_size

    # Create model and optimizer
    model = HybridCharLSTM(vocab_size)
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
        device
    )

    # Train the model
    trainer.train(EPOCHS)


if __name__ == '__main__':
    main()