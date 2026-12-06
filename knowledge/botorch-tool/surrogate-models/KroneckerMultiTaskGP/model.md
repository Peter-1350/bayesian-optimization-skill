# KroneckerMultiTaskGP Method Card

## Definition from source
- Source anchor: `botorch/botorch/models/multitask.py`
- Multitask exact GP with Kronecker covariance assumptions.

## When to use
- Use when task structure is explicit and cross-task transfer is meaningful.
- Use when multitask coupling is required for sample efficiency.

## When not to use
- Avoid when task labels are missing or task relationship is not credible.
- Avoid when problem is plain single-task regression.

## Minimal call pattern (runnable)
```python
import torch
from botorch.fit import fit_gpytorch_mll
from botorch.models import KroneckerMultiTaskGP
from gpytorch.mlls import ExactMarginalLogLikelihood

X = torch.rand(12, 2, dtype=torch.double)
Y = torch.cat([X.sum(-1, keepdim=True), X[:, :1] - X[:, 1:2]], dim=-1)
model = KroneckerMultiTaskGP(X, Y)
fit_gpytorch_mll(ExactMarginalLogLikelihood(model.likelihood, model))
print(model.posterior(torch.rand(2, 2, dtype=torch.double)).mean.shape)
```

## Evidence anchors
- `botorch/botorch/models/multitask.py`
- `test/acquisition/test_cached_cholesky.py`
- `tutorials/composite_mtbo/composite_mtbo.ipynb`
