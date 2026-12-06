# GenericDeterministicModel Method Card

## Definition from source
- Source anchor: `botorch/botorch/models/deterministic.py`
- Deterministic wrapper around a user provided callable.

## When to use
- Use as deterministic component in a composite BO pipeline.
- Use when the mapped quantity is known or intentionally modeled without uncertainty.

## When not to use
- Avoid as primary surrogate for noisy black-box objective modeling.
- Avoid when acquisition requires uncertainty from this model output.

## Minimal call pattern (runnable)
```python
import torch
from botorch.models import GenericDeterministicModel

model = GenericDeterministicModel(lambda X: X.sum(dim=-1, keepdim=True), num_outputs=1)
print(model(torch.rand(3, 2, dtype=torch.double)).shape)
```

## Evidence anchors
- `botorch/botorch/models/deterministic.py`
- `test/acquisition/test_cached_cholesky.py`
- `tutorials/decoupled_mobo/decoupled_mobo.ipynb`
