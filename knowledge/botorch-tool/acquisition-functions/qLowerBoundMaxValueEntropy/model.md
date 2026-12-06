# qLowerBoundMaxValueEntropy Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/max_value_entropy_search.py`
- Lower-bound MES acquisition.

## When to use
- Use when maximizing information gain about the optimum value with lower computational cost.
- Use when MES-style behavior is desired but a bound approximation is acceptable.

## When not to use
- Avoid when simple improvement-based policies already perform well.
- Avoid when the extra complexity of entropy search is not justified.

## Minimal call pattern
```python
import torch
from botorch.acquisition.max_value_entropy_search import qLowerBoundMaxValueEntropy
from botorch.sampling.normal import SobolQMCNormalSampler

acqf = qLowerBoundMaxValueEntropy(
    model=model,
    candidate_set=candidate_set,
    sampler=SobolQMCNormalSampler(sample_shape=torch.Size([64])),
)
value = acqf(test_X)
```

## Evidence anchors
- `botorch/botorch/acquisition/max_value_entropy_search.py`
