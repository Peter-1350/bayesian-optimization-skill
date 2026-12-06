# qAnalyticProbabilityOfImprovement Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/analytic.py`
- `qAnalyticProbabilityOfImprovement` is the analytic batch extension of PI.
- It provides a closed-form batch improvement probability under the posterior.

## When to use
- Use when you want a batch PI policy without MC sampling.
- Use when analytic evaluation is preferable.

## When not to use
- Avoid when the problem is noisy enough that noisy/log-noisy policies are better.
- Avoid when expected improvement is the more informative criterion.

## Minimal call pattern
```python
import torch
from botorch.acquisition.analytic import qAnalyticProbabilityOfImprovement

acqf = qAnalyticProbabilityOfImprovement(model=model, best_f=best_f)
value = acqf(test_X)
```

## Evidence anchors
- `botorch/botorch/acquisition/analytic.py`
- `botorch/test/acquisition/test_analytic.py`
