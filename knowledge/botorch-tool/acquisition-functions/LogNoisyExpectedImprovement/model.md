# LogNoisyExpectedImprovement Method Card

## Definition from source
- Source anchor: `botorch/acquisition/analytic.py`
- `LogNoisyExpectedImprovement` computes log(NEI) via fantasies for single-outcome models (q=1).
- Requires known observation noise (`train_Yvar`).

## When to use
- Use when observations are noisy and q=1.
- Use when log scaling improves numeric stability.

## When not to use
- Avoid when noise is unknown or not provided.
- Avoid for batch q>1 (use qLogNEI).

## Minimal call pattern (runnable)
```python
import torch
from botorch.acquisition.analytic import LogNoisyExpectedImprovement
from botorch.models import SingleTaskGP

train_X = torch.rand(10, 2)
train_Y = torch.sin(train_X).sum(dim=-1, keepdim=True)
train_Yvar = 0.01 * torch.ones_like(train_Y)
model = SingleTaskGP(train_X, train_Y, train_Yvar=train_Yvar)
acq = LogNoisyExpectedImprovement(model, train_X)
val = acq(torch.rand(3, 1, 2))
print(val.shape)
```

## Source index
- Source file: `botorch/acquisition/analytic.py`

## Source notes (line-based)
- Definition:
  - L765-L786: Class docstring describes log(NEI) via fantasies and q=1 scope.
  - L790: `__init__` validates model/noise and constructs fantasy model.
  - L831: `forward` computes log mean EI over fantasies.
- Helper (shared):
  - L1273-L1286: `_check_noisy_ei_model` enforces SingleTaskGP with known noise.
  - L1288-L1350: `_get_noiseless_fantasy_model` builds fantasy model from samples.
  - L1177-L1182: `_scaled_improvement` computes standardized improvement u.
  - L1192-L1240: `_log_ei_helper` computes log EI robustly.
  - L1243-L1270: `_log_abs_u_Phi_div_phi` supports stable log helper computation.

## Evidence anchors
- `botorch/acquisition/analytic.py`
