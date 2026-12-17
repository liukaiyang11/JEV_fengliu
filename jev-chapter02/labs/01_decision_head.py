import torch
from torch import nn

torch.manual_seed(42)

class TypedDecisionHead(nn.Module):
    OFFSETS = {"noul": 0, "score": 2, "choice": 8}
    CAPACITIES = {"noul": 2, "score": 6, "choice": 16}

    def __init__(self, hidden_size=128):
        super().__init__()
        self.projection = nn.Linear(hidden_size, 24)

    def forward(self, hidden_state, question_type, num_options):
        offset = self.OFFSETS[question_type]
        capacity = self.CAPACITIES[question_type]
        if not 2 <= num_options <= capacity:
            raise ValueError("Invalid option count")
        if question_type == "noul" and num_options != 2:
            raise ValueError("Noul requires two options")
        logits = self.projection(hidden_state)
        return logits[..., offset:offset + num_options]

model = TypedDecisionHead()
hidden_state = torch.randn(1, 128)
with torch.no_grad():
    for kind, count in [("noul", 2), ("score", 6), ("choice", 4)]:
        logits = model(hidden_state, kind, count)
        probs = torch.softmax(logits, dim=-1)
        assert logits.shape == (1, count)
        assert torch.allclose(probs.sum(-1), torch.ones(1))
        print(f"\nQuestion type: {kind}")
        print("Logits:", logits.tolist())
        print("Probabilities:", probs.tolist())
        print("Probability sum:", probs.sum().item())
params = sum(p.numel() for p in model.parameters())
assert params == 3096
print("\nTotal parameters:", params)
