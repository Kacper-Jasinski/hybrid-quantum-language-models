# scripts/benchmark_hybrid.py
# Quick benchmark: one hybrid run with progress printing to estimate epoch time

import time
import torch
from hqml.data.corpus import TextCorpus
from hqml.data.dataset import TextDataset
from hqml.data.dataloader import build_dataloader
from hqml.models.quantum.hybrid_lstm import HybridCharLSTM
from hqml.config.constants import PROCESSED_CORPUS_PATH, TRAIN_SIZE, VAL_SIZE, BLOCK_SIZE, BATCH_SIZE

# --- config ---
NUM_QUBITS = 4
NUM_LAYERS_QUANTUM = 1
ENCODING_TYPE = "angle"
EPOCHS = 1
PRINT_EVERY = 1   # print after every batch
# --------------

device = 'cuda' if torch.cuda.is_available() else 'cpu'
print(f"Device: {device}")

from hqml.config.constants import MAX_CHARS
corpus = TextCorpus(PROCESSED_CORPUS_PATH)
truncated = corpus.encoded[:MAX_CHARS]
splits = corpus.split(train_ratio=TRAIN_SIZE, val_ratio=VAL_SIZE, data=truncated)

train_loader = build_dataloader(TextDataset(splits['train'], BLOCK_SIZE), BATCH_SIZE, shuffle=True)
print(f"Batches per epoch: {len(train_loader)}")

model = HybridCharLSTM(
    vocab_size=corpus.vocab_size,
    num_qubits=NUM_QUBITS,
    num_layers_quantum=NUM_LAYERS_QUANTUM,
    encoding_type=ENCODING_TYPE,
).to(device)

optimizer = torch.optim.Adam(model.parameters(), lr=3e-4)
criterion = torch.nn.CrossEntropyLoss()

for epoch in range(EPOCHS):
    model.train()
    total_loss = 0
    epoch_start = time.time()

    for batch_idx, (x, y) in enumerate(train_loader):
        batch_start = time.time()
        x, y = x.to(device), y.to(device)
        optimizer.zero_grad()
        logits = model(x)
        B, T, V = logits.shape
        loss = criterion(logits.view(B*T, V), y.view(B*T))
        loss.backward()
        optimizer.step()
        total_loss += loss.item()

        if (batch_idx + 1) % PRINT_EVERY == 0:
            batch_time = time.time() - batch_start
            elapsed = time.time() - epoch_start
            remaining = (elapsed / (batch_idx + 1)) * (len(train_loader) - batch_idx - 1)
            print(
                f"  Epoch {epoch+1} | Batch {batch_idx+1}/{len(train_loader)} "
                f"| Loss: {loss.item():.4f} "
                f"| Batch time: {batch_time:.2f}s "
                f"| ETA: {remaining/60:.1f}min",
                flush=True
            )

    epoch_time = time.time() - epoch_start
    print(f"Epoch {epoch+1} done — avg loss: {total_loss/len(train_loader):.4f} — time: {epoch_time/60:.1f}min")