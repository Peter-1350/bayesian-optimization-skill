# AffineDeterministicModel Method Card

## Definition from source
- Source anchor: `botorch/botorch/models/deterministic.py`
- Deterministic affine mapping model y = Xa + b in BoTorch interface.

## When to use
- Use as deterministic component in a composite BO pipeline.
- Use when the mapped quantity is known or intentionally modeled without uncertainty.

## When not to use
- Avoid as primary surrogate for noisy black-box objective modeling.
- Avoid when acquisition requires uncertainty from this model output.

## Minimal call pattern (runnable)
```python
import torch
from botorch.models import AffineDeterministicModel

model = AffineDeterministicModel(a=torch.tensor([[1.0], [2.0]], dtype=torch.double), b=torch.tensor([0.1], dtype=torch.double))
print(model(torch.rand(3, 2, dtype=torch.double)).shape)
```

## Evidence anchors
- `botorch/botorch/models/deterministic.py`
- `test/models/test_deterministic.py`
