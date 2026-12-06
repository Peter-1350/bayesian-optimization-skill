# PairwiseMCPosteriorVariance Method Card

## Definition from source
- Source anchor: `botorch/acquisition/active_learning.py`
- Computes posterior variance on pairwise differences via MC sampling.

## When to use
- Use for active learning in pairwise preference settings.
- Use when selecting paired candidates (q multiple of 2).

## When not to use
- Avoid for standard regression BO.
- Avoid for q not divisible by 2.

## Minimal call pattern (runnable)
```python
import torch
from botorch.acquisition.active_learning import PairwiseMCPosteriorVariance
from botorch.acquisition.objective import GenericMCObjective
from botorch.models import PairwiseGP

X = torch.rand(6, 2)
comps = torch.tensor([[0, 1], [2, 3]])
pref_model = PairwiseGP(X, comps)
objective = GenericMCObjective(lambda s, X=None: s.squeeze(-1))
acq = PairwiseMCPosteriorVariance(pref_model, objective=objective)
val = acq(torch.rand(1, 2, 2))
print(val.shape)
```

## Evidence anchors
- `botorch/acquisition/active_learning.py`
