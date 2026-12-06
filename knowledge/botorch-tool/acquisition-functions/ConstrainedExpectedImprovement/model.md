# ConstrainedExpectedImprovement Method Card

## Definition from source
- Source anchor: `botorch/acquisition/analytic.py`
- `ConstrainedExpectedImprovement` computes analytic EI weighted by feasibility.
- Requires constraints and `best_f`.

## When to use
- Use when constraints are expressed as output bounds.
- Use for q=1 analytic constrained EI.

## When not to use
- Avoid for batch q>1 (use MC constrained acquisitions).
- Avoid for noisy observations unless constraints and noise handling are validated.

## Minimal call pattern (runnable)
```python
import torch
from botorch.acquisition.analytic import ConstrainedExpectedImprovement
from botorch.models import SingleTaskGP

train_X = torch.rand(10, 2)
train_Y = torch.rand(10, 2)
model = SingleTaskGP(train_X, train_Y)
constraints = {0: (0.0, None)}
acq = ConstrainedExpectedImprovement(model, best_f=0.1, objective_index=1, constraints=constraints)
val = acq(torch.rand(3, 1, 2))
print(val.shape)
```

## Evidence anchors
- `botorch/acquisition/analytic.py`
