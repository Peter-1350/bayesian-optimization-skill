# qLogNoisyExpectedImprovement Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/logei.py`
- `qLogNoisyExpectedImprovement` is the numerically stabilized batch log-NEI variant.
- It combines noisy baseline comparison with log-space stabilization for better optimization behavior.

## When to use
- Use when observations are noisy and the standard NEI objective is too flat or unstable.
- Use when batch recommendation is needed.
- Use when you want a stable default for practical experimental design.

## When not to use
- Avoid when a noiseless EI formulation is clearly appropriate.
- Avoid when you lack a meaningful baseline set.
- Avoid when acquisition simplicity is more important than stability.

## Minimal call pattern
```python
import torch
from botorch.acquisition.logei import qLogNoisyExpectedImprovement
from botorch.fit import fit_gpytorch_mll
from botorch.models import SingleTaskGP
from botorch.optim import optimize_acqf
from botorch.sampling import SobolQMCNormalSampler
from gpytorch.mlls import ExactMarginalLogLikelihood

X = torch.rand(20, 3, dtype=torch.double)
Y = X.sum(dim=-1, keepdim=True) + 0.05 * torch.randn(20, 1, dtype=torch.double)
model = SingleTaskGP(X, Y)
fit_gpytorch_mll(ExactMarginalLogLikelihood(model.likelihood, model))
acqf = qLogNoisyExpectedImprovement(model=model, X_baseline=X, sampler=SobolQMCNormalSampler(sample_shape=torch.Size([64])))
bounds = torch.stack([torch.zeros(3, dtype=torch.double), torch.ones(3, dtype=torch.double)])
X_next, _ = optimize_acqf(acqf, bounds=bounds, q=2, num_restarts=5, raw_samples=64)
print(X_next.shape)
```

## Evidence anchors
- `botorch/botorch/acquisition/logei.py`
- `botorch/test/acquisition/test_logei.py`
