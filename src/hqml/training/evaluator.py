# hybrid-quantum-language-models\src\hqml\training\evaluator.py

import torch
from torch import nn
from torch.utils.data import DataLoader
from typing import Tuple

class Evaluator:
    """
    Computes average loss and perplexity.
    It assumes the model is a sequence model that outputs logits of shape:
    (B, T, V) - batch size, sequence length (time steps), vocabulary size.
    These are transformed to:
    N (number of samples) = B*T, 
    C (number of classes) = V
    """

    def __init__(
        self,
        model: nn.Module,
        dataloader: DataLoader,
        device: str = 'cpu',
    ) -> None:
        
        self.model = model.to(device)
        self.dataloader = dataloader
        self.device = device
        self.criterion = nn.CrossEntropyLoss()


    def evaluate(self) -> Tuple[float, float]:

        # Set the model to the evaluation mode and initialize total_loss
        self.model.eval()
        total_loss = 0

        # Do not build computational graph
        with torch.no_grad():
            for x, y in self.dataloader:
                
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

        # Calculate metrics
        avg_loss = total_loss / len(self.dataloader)
        perplexity = torch.exp(torch.tensor(avg_loss)).item()

        return avg_loss, perplexity