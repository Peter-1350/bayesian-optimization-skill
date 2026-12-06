# EnsembleMapSaasSingleTaskGP Method Card

## Definition from source
- Source anchor: `botorch/botorch/models/map_saas.py`
- Ensemble of MAP-SAAS single-task GP models for improved stability.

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
from botorch.models import EnsembleMapSaasSingleTaskGP
from gpytorch.mlls import ExactMarginalLogLikelihood

X = torch.rand(18, 6, dtype=torch.double)
Y = X[:, :1] - X[:, 1:2]
model = EnsembleMapSaasSingleTaskGP(X, Y, num_taus=4)
fit_gpytorch_mll(ExactMarginalLogLikelihood(model.likelihood, model))
print(model.posterior(torch.rand(2, 6, dtype=torch.double)).mean.shape)
```

## Evidence anchors
- `botorch/botorch/models/map_saas.py`
- `test/test_fit.py`
