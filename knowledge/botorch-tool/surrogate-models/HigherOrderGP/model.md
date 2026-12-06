# HigherOrderGP Method Card

## Definition from source
- Source anchor: `botorch/botorch/models/higher_order_gp.py`
- Exact GP model for tensor-valued outputs with higher-order structure.

## When to use
- Use for matrix or tensor output regression tasks.
- Use when output structure contains meaningful correlations.

## When not to use
- Avoid for scalar-output BO tasks.
- Avoid when tensor output structure is artificial or uninformative.

## Minimal call pattern (runnable)
```python
import torch
from botorch.models import HigherOrderGP
from botorch.optim.fit import fit_gpytorch_mll_torch
from gpytorch.mlls import ExactMarginalLogLikelihood
from linear_operator.settings import _fast_solves

X = torch.rand(10, 2, dtype=torch.double)
Y = torch.randn(10, 2, 3, dtype=torch.double)
model = HigherOrderGP(X, Y)
mll = ExactMarginalLogLikelihood(model.likelihood, model)
with _fast_solves(True):
    fit_gpytorch_mll_torch(mll, step_limit=30)
print(model.posterior(torch.rand(2, 2, dtype=torch.double)).mean.shape)
```

## Evidence anchors
- `botorch/botorch/models/higher_order_gp.py`
- `test/acquisition/test_cached_cholesky.py`
- `tutorials/composite_bo_with_hogp/composite_bo_with_hogp.ipynb`
