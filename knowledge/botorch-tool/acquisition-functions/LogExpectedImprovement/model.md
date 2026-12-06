# LogExpectedImprovement Method Card

## Definition from source
- Source anchor: `botorch/acquisition/analytic.py`
- `LogExpectedImprovement` computes log(EI) analytically for single-outcome models (q=1).
- Requires the current best value `best_f`.

## When to use
- Use when EI is numerically unstable and q=1.
- Prefer over EI for improved numerical behavior.

## When not to use
- Avoid for noisy observations (prefer LogNEI).
- Avoid for batch q>1 (use qLogEI).

## Minimal call pattern (runnable)
```python
import torch
from botorch.acquisition.analytic import LogExpectedImprovement
from botorch.models import SingleTaskGP

train_X = torch.rand(10, 2)
train_Y = torch.sin(train_X).sum(dim=-1, keepdim=True)
model = SingleTaskGP(train_X, train_Y)
acq = LogExpectedImprovement(model, best_f=train_Y.max())
val = acq(torch.rand(3, 1, 2))
print(val.shape)
```

## Source index
- Source file: `botorch/acquisition/analytic.py`

## Source notes (line-based)
- Definition:
  - L369-L386: Class docstring defines log(EI) analytic form and q=1 requirement.
  - L390: `__init__` sets model, best_f, posterior_transform, maximize.
  - L412: `forward` computes log EI using scaled improvement and log helper.
- Helper (shared):
  - L1177-L1182: `_scaled_improvement` computes standardized improvement u.
  - L1192-L1240: `_log_ei_helper` computes log(phi(u) + u*Phi(u)) robustly.
  - L1243-L1270: `_log_abs_u_Phi_div_phi` supports stable log helper computation.

## Evidence anchors
- `botorch/acquisition/analytic.py`
