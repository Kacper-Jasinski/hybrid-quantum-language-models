# hybrid-quantum-language-models\src\hqml\training\evaluator.py

import torch
from torch import nn
from torch.utils.data import DataLoader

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


    def evaluate(self) -> tuple[float, float]:
        """Computes average cross-entropy loss and perplexity over the dataloader."""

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
    

    def top_k_accuracy(self, k: int) -> float:
        """
        Args:
            k (int): Number of top predictions to consider.

        Returns:
            float: Fraction of tokens where the true token appears
                in the top-k predicted tokens. Value in range [0, 1].
        """

        self.model.eval()

        with torch.no_grad():

            total_correct = 0
            total_tokens = 0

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

                top_k_indices = torch.topk(logits, k, dim=1).indices
                correct = (top_k_indices == y.unsqueeze(1)).any(dim=1)
                total_correct += correct.sum().item()
                total_tokens += y.size(0)

        return total_correct / total_tokens
            

    def evaluate_full(self) -> dict:
        """Runs evaluate(), top_k_accuracy(1), and top_k_accuracy(5) and returns all metrics."""

        avg_loss, perplexity = self.evaluate()
        top1 = self.top_k_accuracy(1)
        top5 = self.top_k_accuracy(5)

        return {"avg_loss": avg_loss, "perplexity": perplexity, "top1_acc": top1, "top5_acc": top5}
                


