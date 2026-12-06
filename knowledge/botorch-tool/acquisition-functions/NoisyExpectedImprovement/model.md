# NoisyExpectedImprovement Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/analytic.py`
- `NoisyExpectedImprovement` is the analytic noisy analogue of EI.
- It is designed for settings where observed responses include noise and the incumbent must be inferred.

## When to use
- Use for noisy single-objective problems with analytic-style evaluation.
- Use when you want EI-like behavior without assuming noiseless data.

## When not to use
- Avoid when batch recommendations are required.
- Avoid when MC noisy EI offers more flexibility.
- Avoid when you need a log-space stability upgrade.

## Minimal call pattern
```python
import torch
from botorch.acquisition.analytic import NoisyExpectedImprovement

acqf = NoisyExpectedImprovement(model=model, X_observed=train_X)
value = acqf(test_X)
```

## Evidence anchors
- `botorch/botorch/acquisition/analytic.py`
- `botorch/test/acquisition/test_analytic.py`
