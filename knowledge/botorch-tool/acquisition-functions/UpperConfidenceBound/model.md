# UpperConfidenceBound Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/analytic.py`
- `UpperConfidenceBound` trades off posterior mean and uncertainty through `beta`.
- It is an analytic exploration-exploitation policy and a common BO baseline.

## When to use
- Use when you want a simple uncertainty-aware policy.
- Use when exploration control via `beta` matters.

## When not to use
- Avoid when a direct improvement objective is preferred.
- Avoid when batch MC policy is required.

## Minimal call pattern
```python
import torch
from botorch.acquisition.analytic import UpperConfidenceBound

acqf = UpperConfidenceBound(model=model, beta=0.2)
value = acqf(test_X)
```

## Source index
- Source file: `botorch/acquisition/analytic.py`

## Source notes (line-based)
- Definition:
  - L941-L955: Class docstring defines analytic UCB and beta tradeoff.
  - L957: `__init__` sets model, beta, posterior_transform, maximize.
  - L980: `forward` computes mean/sigma and applies UCB formula.

## Evidence anchors
- `botorch/botorch/acquisition/analytic.py`
- `botorch/test/acquisition/test_analytic.py`
