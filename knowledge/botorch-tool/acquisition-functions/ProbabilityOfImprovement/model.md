# ProbabilityOfImprovement Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/analytic.py`
- `ProbabilityOfImprovement` estimates the probability that a candidate improves over `best_f`.
- It is a simpler, threshold-oriented acquisition than EI.

## When to use
- Use when a binary-style improvement signal is sufficient.
- Use when you want a lightweight analytic acquisition.

## When not to use
- Avoid when you need a richer expected-gain signal.
- Avoid when batch recommendation is needed.

## Minimal call pattern
```python
import torch
from botorch.acquisition.analytic import ProbabilityOfImprovement

acqf = ProbabilityOfImprovement(model=model, best_f=best_f)
value = acqf(test_X)
```

## Evidence anchors
- `botorch/botorch/acquisition/analytic.py`
- `botorch/test/acquisition/test_analytic.py`
