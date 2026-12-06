# qLogExpectedImprovement Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/logei.py`
- `qLogExpectedImprovement` is the numerically stabilized batch log-EI variant.
- It preserves the improvement objective while reducing saturation and underflow issues.

## When to use
- Use when plain EI becomes numerically fragile.
- Use when batch acquisition is needed and noisy improvement is not the main issue.
- Use when you want a more stable EI surface for optimization.

## When not to use
- Avoid when the objective is strongly noisy; prefer `qLogNoisyExpectedImprovement`.
- Avoid when you do not have a reliable `best_f`.
- Avoid if a simpler analytic policy is enough.

## Minimal call pattern
```python
import torch
from botorch.acquisition.logei import qLogExpectedImprovement
from botorch.fit import fit_gpytorch_mll
from botorch.models import SingleTaskGP
from botorch.optim import optimize_acqf
from botorch.sampling import SobolQMCNormalSampler
from gpytorch.mlls import ExactMarginalLogLikelihood

X = torch.rand(18, 3, dtype=torch.double)
Y = torch.cos(X.sum(dim=-1, keepdim=True))
model = SingleTaskGP(X, Y)
fit_gpytorch_mll(ExactMarginalLogLikelihood(model.likelihood, model))
acqf = qLogExpectedImprovement(model=model, best_f=Y.max().item(), sampler=SobolQMCNormalSampler(sample_shape=torch.Size([64])))
bounds = torch.stack([torch.zeros(3, dtype=torch.double), torch.ones(3, dtype=torch.double)])
X_next, _ = optimize_acqf(acqf, bounds=bounds, q=2, num_restarts=5, raw_samples=64)
print(X_next.shape)
```

## Evidence anchors
- `botorch/botorch/acquisition/logei.py`
- `botorch/test/acquisition/test_logei.py`
