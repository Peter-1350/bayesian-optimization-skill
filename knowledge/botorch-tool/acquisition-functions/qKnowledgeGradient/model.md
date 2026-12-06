# qKnowledgeGradient Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/knowledge_gradient.py`
- `qKnowledgeGradient` values a candidate by the expected gain after a lookahead step.
- It is useful when one-step myopic improvement is not enough and future information matters.
- It naturally supports sequential decision-making with batch candidates.

## When to use
- Use when the optimization budget is small and each experiment is expensive.
- Use when lookahead value is important, not only immediate improvement.
- Use when you can afford a more expensive acquisition evaluation.

## When not to use
- Avoid when a simple EI/NEI policy is sufficient.
- Avoid when acquisition evaluation cost must be very low.
- Avoid when you need a lightweight default for routine screening.

## Minimal call pattern
```python
import torch
from botorch.acquisition.knowledge_gradient import qKnowledgeGradient
from botorch.fit import fit_gpytorch_mll
from botorch.models import SingleTaskGP
from botorch.optim import optimize_acqf
from botorch.sampling import SobolQMCNormalSampler
from gpytorch.mlls import ExactMarginalLogLikelihood

X = torch.rand(12, 3, dtype=torch.double)
Y = torch.sin(X.sum(dim=-1, keepdim=True))
model = SingleTaskGP(X, Y)
fit_gpytorch_mll(ExactMarginalLogLikelihood(model.likelihood, model))
acqf = qKnowledgeGradient(model=model, num_fantasies=16, sampler=SobolQMCNormalSampler(sample_shape=torch.Size([64])))
bounds = torch.stack([torch.zeros(3, dtype=torch.double), torch.ones(3, dtype=torch.double)])
X_next, _ = optimize_acqf(acqf, bounds=bounds, q=1, num_restarts=5, raw_samples=64)
print(X_next.shape)
```

## Evidence anchors
- `botorch/botorch/acquisition/knowledge_gradient.py`
- `botorch/test/acquisition/test_knowledge_gradient.py`
