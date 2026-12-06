# qLowerConfidenceBound Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/monte_carlo.py`
- `qLowerConfidenceBound` is the batch MC lower-confidence bound acquisition.
- It encourages exploration by targeting low posterior values with uncertainty.

## When to use
- Use when batch exploration is the goal.
- Use when you need an uncertainty-driven counterpart to UCB.

## When not to use
- Avoid when improvement over an incumbent is the main criterion.
- Avoid when a simpler analytic exploration rule is enough.

## Minimal call pattern
```python
import torch
from botorch.acquisition.monte_carlo import qLowerConfidenceBound
from botorch.sampling.normal import SobolQMCNormalSampler

acqf = qLowerConfidenceBound(
    model=model,
    beta=0.2,
    sampler=SobolQMCNormalSampler(sample_shape=torch.Size([64])),
)
value = acqf(test_X)
```

## Evidence anchors
- `botorch/botorch/acquisition/monte_carlo.py`
- `botorch/test/acquisition/test_monte_carlo.py`
