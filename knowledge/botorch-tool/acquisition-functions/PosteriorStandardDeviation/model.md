# PosteriorStandardDeviation Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/analytic.py`
- `PosteriorStandardDeviation` selects high-uncertainty locations.
- It is an uncertainty-seeking acquisition for exploration.

## When to use
- Use when exploring uncertain regions is the main goal.
- Use as a simple uncertainty baseline.

## When not to use
- Avoid when you need direct improvement over the incumbent.
- Avoid when exploitation is dominant.

## Minimal call pattern
```python
import torch
from botorch.acquisition.analytic import PosteriorStandardDeviation

acqf = PosteriorStandardDeviation(model=model)
value = acqf(test_X)
```

## Evidence anchors
- `botorch/botorch/acquisition/analytic.py`
- `botorch/test/acquisition/test_analytic.py`
