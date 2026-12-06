# qExpectedHypervolumeImprovement Method Card

## Definition from source
- Source anchor: `botorch/acquisition/multi_objective/monte_carlo.py`
- MC-based hypervolume improvement for multi-objective BO.

## When to use
- Use for multi-objective BO with a ref point and partitioning.
- Use for batch q>1.

## When not to use
- Avoid for single-objective problems.
- Avoid without a meaningful reference point.

## Minimal call pattern (runnable)
```python
import torch
from botorch.acquisition.multi_objective.monte_carlo import qExpectedHypervolumeImprovement
from botorch.utils.multi_objective.box_decompositions.non_dominated import NondominatedPartitioning
from botorch.models import SingleTaskGP

train_X = torch.rand(10, 2)
train_Y = torch.rand(10, 2)
model = SingleTaskGP(train_X, train_Y)
partitioning = NondominatedPartitioning(ref_point=torch.zeros(2), Y=train_Y)
acq = qExpectedHypervolumeImprovement(model, ref_point=[0.0, 0.0], partitioning=partitioning)
val = acq(torch.rand(1, 2, 2))
print(val.shape)
```

## Evidence anchors
- `botorch/acquisition/multi_objective/monte_carlo.py`
