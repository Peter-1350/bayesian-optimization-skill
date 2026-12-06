# qPosteriorStandardDeviation Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/monte_carlo.py`
- Batch posterior standard deviation acquisition.

## When to use
- Use for batch exploration driven by predictive uncertainty.
- Use as an uncertainty-only baseline against EI/UCB-style policies.

## When not to use
- Avoid when direct improvement over incumbent is required.
- Avoid when exploitation is the dominant objective.

## Minimal call pattern
```python
import torch
from botorch.acquisition.monte_carlo import qPosteriorStandardDeviation
from botorch.sampling.normal import SobolQMCNormalSampler

acqf = qPosteriorStandardDeviation(
    model=model,
    sampler=SobolQMCNormalSampler(sample_shape=torch.Size([64])),
)
value = acqf(test_X)
```

## Evidence anchors
- `botorch/botorch/acquisition/monte_carlo.py`
