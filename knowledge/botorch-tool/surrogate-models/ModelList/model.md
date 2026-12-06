# ModelList Method Card

## Definition from source
- Source anchor: `botorch/botorch/models/model.py`
- Generic container combining heterogeneous BoTorch models under one interface.

## When to use
- Use when combining heterogeneous model types in one interface.
- Use when outputs are produced by different model families.

## When not to use
- Avoid when a single coherent surrogate can represent the whole task.
- Avoid when learned cross-output covariance is required.

## Minimal call pattern (runnable)
```python
import torch
from botorch.fit import fit_gpytorch_mll
from botorch.models import ModelList, SingleTaskGP, GenericDeterministicModel
from gpytorch.mlls import ExactMarginalLogLikelihood

X = torch.rand(12, 2, dtype=torch.double)
Y = X.sum(dim=-1, keepdim=True)
gp = SingleTaskGP(X, Y)
fit_gpytorch_mll(ExactMarginalLogLikelihood(gp.likelihood, gp))
det = GenericDeterministicModel(lambda t: t.sum(dim=-1, keepdim=True), num_outputs=1)
model = ModelList(gp, det)
print(model.posterior(torch.rand(2, 2, dtype=torch.double)).mean.shape)
```

## Evidence anchors
- `botorch/botorch/models/model.py`
- `test/acquisition/test_analytic.py`
- `tutorials/closed_loop_botorch_only/closed_loop_botorch_only.ipynb`
