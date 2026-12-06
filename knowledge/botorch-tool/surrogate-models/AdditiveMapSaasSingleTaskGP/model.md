# AdditiveMapSaasSingleTaskGP Method Card

## Definition from source
- Source anchor: `botorch/botorch/models/map_saas.py`
- MAP-SAAS exact GP with additive sparse structure for high-dimensional regression.

## When to use
- Use in high-dimensional small-to-medium data with expected sparse relevant dimensions.
- Use when SAAS regularization is needed for robust relevance control.

## When not to use
- Avoid when compute budget cannot support required fitting complexity.
- Avoid for simple low-dimensional tasks where standard models are sufficient.

## Minimal call pattern (runnable)
```python
import torch
from botorch.fit import fit_gpytorch_mll
from botorch.models import AdditiveMapSaasSingleTaskGP
from gpytorch.mlls import ExactMarginalLogLikelihood

X = torch.rand(20, 8, dtype=torch.double)
Y = X[:, :2].sum(dim=-1, keepdim=True)
model = AdditiveMapSaasSingleTaskGP(X, Y, num_taus=4)
fit_gpytorch_mll(ExactMarginalLogLikelihood(model.likelihood, model))
print(model.posterior(torch.rand(2, 8, dtype=torch.double)).mean.shape)
```

## Evidence anchors
- `botorch/botorch/models/map_saas.py`
- `test/models/test_gpytorch.py`
