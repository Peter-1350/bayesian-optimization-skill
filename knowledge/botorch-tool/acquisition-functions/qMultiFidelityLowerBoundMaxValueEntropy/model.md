# qMultiFidelityLowerBoundMaxValueEntropy Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/max_value_entropy_search.py`
- Multi-fidelity lower-bound max-value entropy search.

## When to use
- Use for multi-fidelity settings where MES-style information gain is needed with lower-bound approximation.
- Use when fidelity controls and candidate-set based entropy methods are available.

## When not to use
- Avoid when no fidelity feature is present.
- Avoid when lower-cost EI/NEI style methods are adequate.

## Minimal call pattern
```python
import torch
from botorch.acquisition.max_value_entropy_search import qMultiFidelityLowerBoundMaxValueEntropy
from botorch.sampling.normal import SobolQMCNormalSampler

acqf = qMultiFidelityLowerBoundMaxValueEntropy(
    model=model,
    candidate_set=candidate_set,
    sampler=SobolQMCNormalSampler(sample_shape=torch.Size([64])),
)
value = acqf(test_X)
```

## Evidence anchors
- `botorch/botorch/acquisition/max_value_entropy_search.py`
