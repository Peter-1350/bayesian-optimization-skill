# qUpperConfidenceBound Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/monte_carlo.py`
- `qUpperConfidenceBound` is a batch Monte-Carlo UCB policy.
- It trades off exploitation and exploration via a beta parameter.
- It is often used as a robust baseline acquisition for uncertain objectives.

## When to use
- Use when you want an uncertainty-aware policy without requiring `best_f`.
- Use when exploration control via `beta` is desirable.
- Use when batch recommendations are needed.

## When not to use
- Avoid when the objective is highly noisy and improvement-based criteria are preferred.
- Avoid when a more problem-specific constraint-aware policy is clearly better.
- Avoid when you need a direct incumbent-improvement objective.

## Minimal call pattern
```python
import torch
from botorch.acquisition.monte_carlo import qUpperConfidenceBound
from botorch.fit import fit_gpytorch_mll
from botorch.models import SingleTaskGP
from botorch.optim import optimize_acqf
from botorch.sampling import SobolQMCNormalSampler
from gpytorch.mlls import ExactMarginalLogLikelihood

X = torch.rand(18, 3, dtype=torch.double)
Y = X[:, :1] * 0.5 + X[:, 1:2] * 0.2
model = SingleTaskGP(X, Y)
fit_gpytorch_mll(ExactMarginalLogLikelihood(model.likelihood, model))
acqf = qUpperConfidenceBound(model=model, beta=0.2, sampler=SobolQMCNormalSampler(sample_shape=torch.Size([64])))
bounds = torch.stack([torch.zeros(3, dtype=torch.double), torch.ones(3, dtype=torch.double)])
X_next, _ = optimize_acqf(acqf, bounds=bounds, q=2, num_restarts=5, raw_samples=64)
print(X_next.shape)
```

## Evidence anchors
- `botorch/botorch/acquisition/monte_carlo.py`
- `botorch/test/acquisition/test_monte_carlo.py`
