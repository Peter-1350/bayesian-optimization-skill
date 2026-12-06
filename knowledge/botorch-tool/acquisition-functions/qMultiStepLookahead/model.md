# qMultiStepLookahead Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/multi_step_lookahead.py`
- Multi-step lookahead acquisition.

## When to use
- Use when multi-step planning value is important and myopic one-step policies are insufficient.
- Use when experiment budget is tight and each query should account for future value.

## When not to use
- Avoid when computational budget for acquisition optimization is limited.
- Avoid when one-step EI/NEI already gives stable results.

## Minimal call pattern
```python
import torch
from botorch.acquisition.multi_step_lookahead import qMultiStepLookahead
from botorch.sampling.normal import SobolQMCNormalSampler

acqf = qMultiStepLookahead(
    model=model,
    batch_sizes=[1, 1],
    samplers=[SobolQMCNormalSampler(sample_shape=torch.Size([64]))],
)
value = acqf(test_X)
```

## Evidence anchors
- `botorch/botorch/acquisition/multi_step_lookahead.py`
