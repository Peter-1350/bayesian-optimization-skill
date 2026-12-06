# SaasFullyBayesianMultiTaskGP Method Card

## Definition from source
- Source anchor: `botorch/botorch/models/fully_bayesian_multitask.py`
- Fully Bayesian multitask SAAS GP fitted by NUTS sampling.

## When to use
- Use when task structure is explicit and cross-task transfer is meaningful.
- Use when multitask coupling is required for sample efficiency.

## When not to use
- Avoid when task labels are missing or task relationship is not credible.
- Avoid when problem is plain single-task regression.

## Minimal call pattern (runnable)
```python
import torch
from botorch.fit import fit_fully_bayesian_model_nuts
from botorch.models import SaasFullyBayesianMultiTaskGP

X0 = torch.rand(8, 2, dtype=torch.double)
X1 = torch.rand(8, 2, dtype=torch.double)
T0 = torch.zeros(8, 1, dtype=torch.double)
T1 = torch.ones(8, 1, dtype=torch.double)
X = torch.cat([torch.cat([X0, T0], -1), torch.cat([X1, T1], -1)], 0)
Y = torch.cat([X0.sum(-1, keepdim=True), 0.5 + X1.sum(-1, keepdim=True)], 0)
model = SaasFullyBayesianMultiTaskGP(X, Y, task_feature=-1)
fit_fully_bayesian_model_nuts(model, warmup_steps=16, num_samples=16, thinning=4, disable_progbar=True)
print(model.posterior(X[:2]).mean.shape)
```

## Evidence anchors
- `botorch/botorch/models/fully_bayesian_multitask.py`
- `test/models/test_fully_bayesian_multitask.py`
