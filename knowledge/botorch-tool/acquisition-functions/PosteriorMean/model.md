# PosteriorMean Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/analytic.py`
- `PosteriorMean` selects candidates with high posterior mean.
- It is a purely exploitative baseline.

## When to use
- Use when exploitation is the main goal.
- Use as a baseline against uncertainty-aware methods.

## When not to use
- Avoid as the sole policy in exploration-driven BO.
- Avoid when uncertainty should affect selection.

## Minimal call pattern
```python
import torch
from botorch.acquisition.analytic import PosteriorMean

acqf = PosteriorMean(model=model)
value = acqf(test_X)
```

## Evidence anchors
- `botorch/botorch/acquisition/analytic.py`
- `botorch/test/acquisition/test_analytic.py`
