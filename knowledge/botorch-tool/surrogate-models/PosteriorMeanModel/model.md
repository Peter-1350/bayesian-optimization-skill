# PosteriorMeanModel Method Card

## Definition from source
- Source anchor: `botorch/botorch/models/deterministic.py`
- Deterministic wrapper that returns posterior mean from a base model.

## When to use
- Use as deterministic component in a composite BO pipeline.
- Use when the mapped quantity is known or intentionally modeled without uncertainty.

## When not to use
- Avoid as primary surrogate for noisy black-box objective modeling.
- Avoid when acquisition requires uncertainty from this model output.

## Minimal call pattern (runnable)
```python
import torch
from botorch.fit import fit_gpytorch_mll
from botorch.models import PosteriorMeanModel, SingleTaskGP
from gpytorch.mlls import ExactMarginalLogLikelihood

X = torch.rand(12, 2, dtype=torch.double)
Y = X.sum(dim=-1, keepdim=True)
base = SingleTaskGP(X, Y)
fit_gpytorch_mll(ExactMarginalLogLikelihood(base.likelihood, base))
model = PosteriorMeanModel(base)
print(model(torch.rand(2, 2, dtype=torch.double)).shape)
```

## Evidence anchors
- `botorch/botorch/models/deterministic.py`
- `test/acquisition/test_objective.py`
