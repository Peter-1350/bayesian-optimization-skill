# qMultiFidelityMaxValueEntropy Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/max_value_entropy_search.py`
- Multi-fidelity max-value entropy search acquisition.

## When to use
- Use for multi-fidelity entropy search when the objective is to reduce uncertainty about the optimum value.
- Use when evaluation cost varies with fidelity and fidelity-aware planning is needed.

## When not to use
- Avoid when fidelity is not part of the design space.
- Avoid when a simpler noisy EI policy already meets performance requirements.

## Minimal call pattern
```python
import torch
from botorch.acquisition.max_value_entropy_search import qMultiFidelityMaxValueEntropy
from botorch.sampling.normal import SobolQMCNormalSampler

acqf = qMultiFidelityMaxValueEntropy(
    model=model,
    candidate_set=candidate_set,
    sampler=SobolQMCNormalSampler(sample_shape=torch.Size([64])),
)
value = acqf(test_X)
```

## Evidence anchors
- `botorch/botorch/acquisition/max_value_entropy_search.py`
