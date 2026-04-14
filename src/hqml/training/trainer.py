# hybrid-quantum-language-models\src\hqml\training\trainer.py

import time
import torch
from torch import nn
from torch.utils.data import DataLoader

class Trainer:
    """
    Utility class for training and validating sequence-based language model.
    It encapsulates:
    - model training (one epoch at a time)
    - model validation (one epoch at a time)
    - a multi-epoch training loop
    - loss computation using cross-entropy
    It assumes the model is a sequence model that outputs logits of shape:
    (B, T, V) - batch size, sequence length (time steps), vocabulary size.
    These are transformed to:
    N (number of samples) = B*T, 
    C (number of classes) = V
    """

    def __init__(
            self,
            model: nn.Module,
            train_loader: DataLoader,
            val_loader: DataLoader,
            optimizer: torch.optim.Optimizer,
            device: str = 'cpu',
            track_gradients: bool = False
        ) -> None:
        """
        Moves the model to specified device.
        Stores dataloaders and optimizer.
        Creates a cross entropy loss criterion.
        If track_gradients=True, collects L2 gradient norms for quantum parameters 
            after each backward pass.
        """

        self.model = model.to(device)
        self.train_loader = train_loader
        self.val_loader = val_loader
        self.optimizer = optimizer
        self.device = device
        self.track_gradients = track_gradients
        self.criterion = nn.CrossEntropyLoss()


    def train_epoch(self, epoch: int = 0, total_epochs: int = 1) -> tuple[float, dict]:
        """Performs one full training pass over the training dataset."""

        # Set the model to the train mode and initialize total_loss
        self.model.train()
        total_loss = 0

        batch_grads = {}
        if self.track_gradients:
            for name, param in self.model.named_parameters():
                if "quantum" in name or "qlayer" in name:
                    batch_grads[name] = []

        # Measure time to print progress every 60 seconds
        total_batches = len(self.train_loader)
        epoch_start = time.time()
        last_print = epoch_start

        for batch_idx, (x, y) in enumerate(self.train_loader):
            
            # Move x and y to device
            x = x.to(self.device)
            y = y.to(self.device)

            # Reset .grad tensors to zero
            self.optimizer.zero_grad()

            # Forward pass
            logits = self.model(x)

            B, T, V = logits.shape
            # Reshaping inputs to (N, C)
            logits = logits.view(B*T, V)
            # Reshaping output to (N)
            y = y.view(B*T)

            # Compute loss over criterion, compute gradients and update weights
            loss = self.criterion(logits, y)
            loss.backward()
            self.optimizer.step()

            if self.track_gradients:
                for name, param in self.model.named_parameters():
                    if ("quantum" in name or "qlayer" in name) and param.grad is not None:
                        batch_grads[name].append(param.grad.norm().item())

            total_loss += loss.item()

            # Print progress every 60 seconds
            now = time.time()
            if now - last_print >= 60:
                batches_done = batch_idx + 1
                elapsed = now - epoch_start
                eta = (elapsed / batches_done) * (total_batches - batches_done)
                print(
                    f"Epoch {epoch+1}/{total_epochs} | "
                    f"Batch {batches_done}/{total_batches} ({100*batches_done/total_batches:.0f}%) | "
                    f"Elapsed: {elapsed/60:.1f}min | ETA: {eta/60:.1f}min",
                    flush=True
                )
                last_print = now

        return total_loss / len(self.train_loader), batch_grads
    

    def validate_epoch(self) -> float:
        """Performs one full validation pass over the validation dataset."""

        # Set the model to the train mode and initialize total_loss
        self.model.eval()
        total_loss = 0

        # Do not build computational graph
        with torch.no_grad():

            for x, y in self.val_loader:

                # Move x and y to device
                x = x.to(self.device)
                y = y.to(self.device)

                # Forward pass
                logits = self.model(x)


                B, T, V = logits.shape
                # Reshaping inputs to (N, C)
                logits = logits.view(B*T, V)
                # Reshaping output to (N)
                y = y.view(B*T)

                # Compute loss over criterion
                loss = self.criterion(logits, y)
                total_loss += loss.item()

        return total_loss / len(self.val_loader)
    

    def train(self, epochs: int) -> dict:
        """
        Trains the model for specified number of epochs.
        Prints losses for train and validation datasets.
        Calculates time of each epoch training.

        Args:
            epochs (int): Number of epochs for training.

        Returns:
            dict: Training history with keys:
                - "train_loss": list of per-epoch training losses.
                - "val_loss": list of per-epoch validation losses.
                - "epoch_times": list of per-epoch wall-clock times in seconds.
                - "grad_norms": dict mapping quantum parameter names to per-epoch mean
                    L2 gradient norms. Empty dict if track_gradients=False.
        """

        train_losses = []
        val_losses = []
        epoch_times = []
        grad_norms = {}

        for epoch in range(epochs):

            start = time.time()
            train_loss, batch_grads = self.train_epoch(epoch=epoch, total_epochs=epochs)
            val_loss = self.validate_epoch()
            elapsed = time.time() - start

            train_losses.append(train_loss)
            val_losses.append(val_loss)
            epoch_times.append(elapsed)

            for name, norms in batch_grads.items():
                if name not in grad_norms:
                    grad_norms[name] = []
                grad_norms[name].append(float(torch.tensor(norms).mean()))

            print(f'Epoch: {epoch+1:03d}')
            print(f'Train Loss: {train_loss:.4f}')
            print(f'Validate Loss: {val_loss:.4f}')

        return {
            "train_loss": train_losses, 
            "val_loss": val_losses, 
            "epoch_times": epoch_times,
            "grad_norms": grad_norms
            }

