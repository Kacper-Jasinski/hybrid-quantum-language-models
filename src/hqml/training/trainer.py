# hybrid-quantum-language-models\src\hqml\training\trainer.py

import time
import torch
from pathlib import Path
from typing import Optional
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
    - checkpoint saving (best val_loss epoch)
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
            track_gradients: bool = False,
            checkpoint_path: Optional[Path] = None
        ) -> None:
        """
        Moves the model to specified device.
        Stores dataloaders and optimizer.
        Creates a cross entropy loss criterion.
        If track_gradients=True, collects:
          - per-named-parameter L2 gradient norms after each backward pass
          - per-epoch quantum gradient variance, mean_abs, and per-parameter means
            (across all batches) for barren plateau analysis.
        If checkpoint_path is set, saves model state_dict whenever val_loss improves.
        """

        self.model = model.to(device)
        self.train_loader = train_loader
        self.val_loader = val_loader
        self.optimizer = optimizer
        self.device = device
        self.track_gradients = track_gradients
        self.checkpoint_path = checkpoint_path
        self.criterion = nn.CrossEntropyLoss()


    def train_epoch(self, epoch: int = 0, total_epochs: int = 1) -> tuple[float, dict, dict]:
        """
        Performs one full training pass over the training dataset.

        Returns:
            train_loss (float): Mean cross-entropy loss over all batches.
            batch_grads (dict): Maps quantum parameter names to list of per-batch L2 norms.
            epoch_grad_details (dict): Per-epoch quantum gradient statistics for barren
                plateau analysis. Empty dict if track_gradients=False or no quantum params.
                Keys: "variance", "mean_abs", "individual_grads".
        """

        self.model.train()
        total_loss = 0

        batch_grads = {}
        quantum_batch_grads_flat = []  # one 1-D tensor per batch (all quantum params concat)

        if self.track_gradients:
            for name, param in self.model.named_parameters():
                if "quantum" in name or "qlayer" in name:
                    batch_grads[name] = []

        # Measure time to print progress every 60 seconds
        total_batches = len(self.train_loader)
        epoch_start = time.time()
        last_print = epoch_start

        for batch_idx, (x, y) in enumerate(self.train_loader):

            x = x.to(self.device)
            y = y.to(self.device)

            self.optimizer.zero_grad()

            logits = self.model(x)

            B, T, V = logits.shape
            logits = logits.view(B * T, V)
            y = y.view(B * T)

            loss = self.criterion(logits, y)
            loss.backward()

            if self.track_gradients:
                # Per-parameter L2 norm (existing)
                for name, param in self.model.named_parameters():
                    if ("quantum" in name or "qlayer" in name) and param.grad is not None:
                        batch_grads[name].append(param.grad.norm().item())

                # Per-param quantum gradient details (new — for barren plateau analysis)
                batch_q_grads = []
                for name, param in self.model.named_parameters():
                    if "quantum" in name and param.grad is not None:
                        batch_q_grads.append(param.grad.detach().cpu().flatten())
                if batch_q_grads:
                    quantum_batch_grads_flat.append(torch.cat(batch_q_grads))

            self.optimizer.step()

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

        # Aggregate per-epoch quantum gradient details
        epoch_grad_details = {}
        if quantum_batch_grads_flat:
            stacked = torch.stack(quantum_batch_grads_flat)   # (num_batches, num_params)
            all_flat = stacked.flatten()
            epoch_grad_details = {
                "variance": torch.var(all_flat).item(),
                "mean_abs": torch.mean(torch.abs(all_flat)).item(),
                "individual_grads": stacked.mean(dim=0).tolist(),  # mean per param across batches
            }

        return total_loss / len(self.train_loader), batch_grads, epoch_grad_details


    def validate_epoch(self) -> float:
        """Performs one full validation pass over the validation dataset."""

        self.model.eval()
        total_loss = 0

        with torch.no_grad():

            for x, y in self.val_loader:

                x = x.to(self.device)
                y = y.to(self.device)

                logits = self.model(x)

                B, T, V = logits.shape
                logits = logits.view(B * T, V)
                y = y.view(B * T)

                loss = self.criterion(logits, y)
                total_loss += loss.item()

        return total_loss / len(self.val_loader)


    def train(self, epochs: int) -> dict:
        """
        Trains the model for specified number of epochs.
        Saves a checkpoint whenever val_loss improves (if checkpoint_path is set).

        Args:
            epochs (int): Number of epochs for training.

        Returns:
            dict: Training history with keys:
                - "train_loss": list of per-epoch training losses.
                - "val_loss": list of per-epoch validation losses.
                - "epoch_times": list of per-epoch wall-clock times in seconds.
                - "total_training_time_seconds": total wall-clock time across all epochs.
                - "best_val_loss": lowest validation loss achieved.
                - "best_epoch": 1-indexed epoch at which best_val_loss occurred.
                - "grad_norms": dict mapping quantum parameter names to per-epoch mean
                    L2 gradient norms. Empty dict if track_gradients=False.
                - "grad_details": per-epoch quantum gradient statistics for barren plateau
                    analysis. Contains "quantum_per_param" with per_epoch_variance,
                    per_epoch_mean_abs, per_epoch_individual_grads. Empty dict if
                    track_gradients=False or no quantum parameters found.
        """

        train_losses = []
        val_losses = []
        epoch_times = []
        grad_norms = {}
        best_val_loss = float("inf")
        best_epoch = -1

        per_epoch_variance = []
        per_epoch_mean_abs = []
        per_epoch_individual_grads = []

        for epoch in range(epochs):

            start = time.time()
            train_loss, batch_grads, epoch_grad_details = self.train_epoch(
                epoch=epoch, total_epochs=epochs
            )
            val_loss = self.validate_epoch()
            elapsed = time.time() - start

            train_losses.append(train_loss)
            val_losses.append(val_loss)
            epoch_times.append(elapsed)

            for name, norms in batch_grads.items():
                if name not in grad_norms:
                    grad_norms[name] = []
                grad_norms[name].append(float(torch.tensor(norms).mean()))

            if epoch_grad_details:
                per_epoch_variance.append(epoch_grad_details["variance"])
                per_epoch_mean_abs.append(epoch_grad_details["mean_abs"])
                per_epoch_individual_grads.append(epoch_grad_details["individual_grads"])

            if val_loss < best_val_loss:
                best_val_loss = val_loss
                best_epoch = epoch + 1
                if self.checkpoint_path is not None:
                    torch.save(self.model.state_dict(), self.checkpoint_path)

            print(f'Epoch: {epoch+1:03d}')
            print(f'Train Loss: {train_loss:.4f}')
            print(f'Validate Loss: {val_loss:.4f}')

        grad_details = {}
        if per_epoch_variance:
            grad_details = {
                "quantum_per_param": {
                    "per_epoch_variance": per_epoch_variance,
                    "per_epoch_mean_abs": per_epoch_mean_abs,
                    "per_epoch_individual_grads": per_epoch_individual_grads,
                }
            }

        return {
            "train_loss": train_losses,
            "val_loss": val_losses,
            "epoch_times": epoch_times,
            "total_training_time_seconds": sum(epoch_times),
            "best_val_loss": best_val_loss,
            "best_epoch": best_epoch,
            "grad_norms": grad_norms,
            "grad_details": grad_details,
        }
