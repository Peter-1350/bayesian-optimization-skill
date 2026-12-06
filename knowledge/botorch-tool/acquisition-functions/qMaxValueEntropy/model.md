# qMaxValueEntropy Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/max_value_entropy_search.py`
- `qMaxValueEntropy` targets information gain about the maximum value.
- It is an entropy-search acquisition that emphasizes learning the optimum value.

## When to use
- Use when information gain about the optimum is the main goal.
- Use when classic improvement-based criteria are too local.

## When not to use
- Avoid when you need a lightweight default acquisition.
- Avoid when the optimization budget cannot support a more expensive acquisition.

## Minimal call pattern
```python
import torch
from botorch.acquisition.max_value_entropy_search import qMaxValueEntropy
from botorch.sampling.normal import SobolQMCNormalSampler

acqf = qMaxValueEntropy(
    model=model,
    candidate_set=candidate_set,
    sampler=SobolQMCNormalSampler(sample_shape=torch.Size([64])),
)
value = acqf(test_X)
```

## Evidence anchors
- `botorch/botorch/acquisition/max_value_entropy_search.py`
- `botorch/test/acquisition/test_max_value_entropy_search.py`
