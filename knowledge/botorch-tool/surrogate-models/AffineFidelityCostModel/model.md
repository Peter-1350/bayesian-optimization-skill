# AffineFidelityCostModel Method Card

## Definition from source
- Source anchor: `botorch/botorch/models/cost.py`
- Deterministic affine cost model over fidelity features for cost-aware BO.

## When to use
- Use as deterministic component in a composite BO pipeline.
- Use when the mapped quantity is known or intentionally modeled without uncertainty.

## When not to use
- Avoid as primary surrogate for noisy black-box objective modeling.
- Avoid when acquisition requires uncertainty from this model output.

## Minimal call pattern (runnable)
```python
import torch
from botorch.models import AffineFidelityCostModel

model = AffineFidelityCostModel(fidelity_weights={-1: 1.0}, fixed_cost=0.5)
print(model(torch.rand(4, 3, dtype=torch.double)).shape)
```

## Evidence anchors
- `botorch/botorch/models/cost.py`
- `test/acquisition/test_max_value_entropy_search.py`
- `tutorials/discrete_multi_fidelity_bo/discrete_multi_fidelity_bo.ipynb`
