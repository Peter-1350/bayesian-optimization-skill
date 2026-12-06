# ExpectedImprovement Method Card

## Definition from source
- Source anchor: `botorch/acquisition/analytic.py`
- `ExpectedImprovement` computes analytic EI for single-outcome models (q=1).
- Requires the current best value `best_f`.

## When to use
- Use for single-outcome, noiseless improvement settings.
- Use when q=1 and a fast analytic acquisition is desired.

## When not to use
- Avoid for noisy observations (prefer NEI variants).
- Avoid for batch q>1 (use qEI).

## Minimal call pattern (runnable)
```python
import torch
from botorch.acquisition.analytic import ExpectedImprovement
from botorch.models import SingleTaskGP

train_X = torch.rand(10, 2)
train_Y = torch.sin(train_X).sum(dim=-1, keepdim=True)
model = SingleTaskGP(train_X, train_Y)
acq = ExpectedImprovement(model, best_f=train_Y.max())
val = acq(torch.rand(3, 1, 2))
print(val.shape)
```

## Source index
- Source file: `botorch/acquisition/analytic.py`

## Source notes (line-based)
- Definition:
  - L301-L309 defines analytic EI, Gaussian posterior requirement, q=1 only, single-outcome.
  - L311-L318 gives the formal EI expression and minimal usage example.
  - L320-L322 recommends LogExpectedImprovement for improved numerics.
  - L325-L346 `__init__` args, legacy numeric warning, best_f buffer, maximize flag.
  - L348-L365 `forward` uses mean/sigma, scaled improvement, and `_ei_helper`.
- Helper (shared):
  - L88-L113 `_mean_and_sigma` computes posterior mean and sigma with variance clamp.
  - L1177-L1182 `_scaled_improvement` computes standardized improvement u.
  - L1185-L1189 `_ei_helper` implements phi(u) + u*Phi(u).

## Evidence anchors
- `botorch/acquisition/analytic.py`
