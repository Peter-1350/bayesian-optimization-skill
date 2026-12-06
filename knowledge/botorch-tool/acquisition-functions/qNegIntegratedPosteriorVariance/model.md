# qNegIntegratedPosteriorVariance Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/active_learning.py`
- Batch negative integrated posterior variance acquisition.

## When to use
- Use for active learning where reducing global posterior uncertainty is the target.
- Use when space-filling uncertainty reduction is more important than immediate objective gain.

## When not to use
- Avoid when the primary objective is direct best-value improvement.
- Avoid when an incumbent-focused acquisition is required.

## Minimal call pattern
```python
import torch
from botorch.acquisition.active_learning import qNegIntegratedPosteriorVariance

acqf = qNegIntegratedPosteriorVariance(model=model, mc_points=mc_points)
value = acqf(test_X)
```

## Evidence anchors
- `botorch/botorch/acquisition/active_learning.py`
