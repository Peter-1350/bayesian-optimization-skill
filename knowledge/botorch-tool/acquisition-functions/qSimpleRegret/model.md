# qSimpleRegret Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/monte_carlo.py`
- Batch simple regret acquisition.

## When to use
- Use when minimizing simple regret is the direct target.
- Use as a baseline for recommendation-quality focused BO.

## When not to use
- Avoid when noisy incumbent-aware policies are required.
- Avoid when constraint-aware improvement is the main criterion.

## Minimal call pattern
```python
import torch
from botorch.acquisition.monte_carlo import qSimpleRegret
from botorch.sampling.normal import SobolQMCNormalSampler

acqf = qSimpleRegret(
    model=model,
    sampler=SobolQMCNormalSampler(sample_shape=torch.Size([64])),
)
value = acqf(test_X)
```

## Evidence anchors
- `botorch/botorch/acquisition/monte_carlo.py`
