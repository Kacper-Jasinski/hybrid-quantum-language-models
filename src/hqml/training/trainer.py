# hybrid-quantum-language-models\src\hqml\training\trainer.py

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
        device: str = 'cpu'
    ) -> None:
        """
        Moves the model to specified device.
        Stores dataloaders and optimizer.
        Creates a cross entropy loss criterion.
        """

        self.model = model.to(device)

        self.train_loader = train_loader
        self.val_loader = val_loader

        self.optimizer = optimizer
        self.device = device
        self.criterion = nn.CrossEntropyLoss()


    def train_epoch(self) -> float:
        """Performs one full training pass over the training dataset."""

        # Set the model to the train mode and initialize total_loss
        self.model.train()
        total_loss = 0


        for x, y in self.train_loader:
            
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

            total_loss += loss.item()

        return total_loss / len(self.train_loader)
    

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
    

    def train(self, epochs: int) -> None:
        """
        Trains the model for specified number of epochs.
        Prints losses for train and validation datasets
        """

        for epoch in range(epochs):

            train_loss = self.train_epoch()
            val_loss = self.validate_epoch()

            print(f'Epoch: {epoch+1:03d}')
            print(f'Train Loss: {train_loss:.4f}')
            print(f'Validate Loss: {val_loss:.4f}')


