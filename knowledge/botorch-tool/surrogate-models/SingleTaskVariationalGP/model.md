# SingleTaskVariationalGP Method Card

## Definition from source
- Source anchor: `botorch/botorch/models/approximate_gp.py`
- Variational single-task GP for scalable approximate inference.

## When to use
- Use when exact GP fitting is too expensive for data scale.
- Use when approximate inference is acceptable for decision quality.

## When not to use
- Avoid on very small datasets where exact GP is preferred.
- Avoid when approximation bias is unacceptable for uncertainty-sensitive decisions.

## Minimal call pattern (runnable)
```python
import torch
from botorch.fit import fit_gpytorch_mll
from botorch.models import SingleTaskVariationalGP
from gpytorch.mlls import VariationalELBO

X = torch.rand(48, 4, dtype=torch.double)
Y = X.sum(dim=-1, keepdim=True)
model = SingleTaskVariationalGP(train_X=X, train_Y=Y)
mll = VariationalELBO(model.likelihood, model.model, num_data=X.shape[-2])
fit_gpytorch_mll(mll)
print(model.posterior(torch.rand(3, 4, dtype=torch.double)).mean.shape)
```

## Evidence anchors
- `botorch/botorch/models/approximate_gp.py`
- `test/test_fit.py`
