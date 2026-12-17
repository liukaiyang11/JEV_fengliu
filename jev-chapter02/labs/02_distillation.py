import torch
from torch import nn
import torch.nn.functional as F

torch.manual_seed(42)
torch.set_num_threads(1)
N = 600
state = torch.randn(N, 8)
options = torch.randn(N, 4, 8)
teacher_logits = torch.einsum("nd,nkd->nk", state, options) * 1.5
teacher_probs = teacher_logits.softmax(-1)

class DecisionHead(nn.Module):
    def __init__(self):
        super().__init__()
        self.readout = nn.Linear(8, 1, bias=False)

    def forward(self, state, options):
        features = state[:, None, :] * options
        return self.readout(features).squeeze(-1)

model = DecisionHead()
optimizer = torch.optim.Adam(model.parameters(), lr=0.05)
for step in range(250):
    logits = model(state[:480], options[:480])
    loss = F.kl_div(logits.log_softmax(-1), teacher_probs[:480], reduction="batchmean")
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

with torch.no_grad():
    logits = model(state[480:], options[480:])
    accuracy = (logits.argmax(-1) == teacher_probs[480:].argmax(-1)).float().mean()
    kl = F.kl_div(logits.log_softmax(-1), teacher_probs[480:], reduction="batchmean")
    permutation = torch.tensor([2, 0, 3, 1])
    reordered_logits = model(state[480:], options[480:][:, permutation])
    permutation_error = (reordered_logits - logits[:, permutation]).abs().max()
    assert permutation_error.item() < 1e-5

print(f"Accuracy: {accuracy.item():.4f}")
print(f"KL divergence: {kl.item():.6f}")
print(f"Permutation error: {permutation_error.item():.6f}")
print("Trainable parameters:", sum(p.numel() for p in model.parameters()))
