# qProbabilityOfImprovement Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/monte_carlo.py`
- `qProbabilityOfImprovement` is the batch MC probability-of-improvement acquisition.
- It estimates the chance that a batch point beats `best_f`.

## When to use
- Use when a batch improvement-probability signal is enough.
- Use when you want a lightweight MC policy.

## When not to use
- Avoid when expected gain is more useful than probability.
- Avoid when noisy stability suggests a log variant.

## Minimal call pattern
```python
import torch
from botorch.acquisition.monte_carlo import qProbabilityOfImprovement
from botorch.sampling.normal import SobolQMCNormalSampler

acqf = qProbabilityOfImprovement(
    model=model,
    best_f=best_f,
    sampler=SobolQMCNormalSampler(sample_shape=torch.Size([64])),
)
value = acqf(test_X)
```

## Evidence anchors
- `botorch/botorch/acquisition/monte_carlo.py`
- `botorch/test/acquisition/test_monte_carlo.py`
