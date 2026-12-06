# AnalyticExpectedUtilityOfBestOption Method Card

## Definition from source
- Source anchor: `botorch/acquisition/preference.py`
- Analytic EUBO for preference learning; works with a preference model and optional outcome model.

## When to use
- Use for analytic preference BO with PairwiseGP-style preference models.
- Use when q is 1 or 2 (per EUBO definition).

## When not to use
- Avoid for general multi-objective or non-preference settings.
- Avoid for larger q batches.

## Minimal call pattern (runnable)
```python
import torch
from botorch.acquisition.preference import AnalyticExpectedUtilityOfBestOption
from botorch.models import PairwiseGP

X = torch.rand(5, 2)
comps = torch.tensor([[0, 1], [2, 3]])
pref_model = PairwiseGP(X, comps)
acq = AnalyticExpectedUtilityOfBestOption(pref_model)
val = acq(torch.rand(1, 2, 2))
print(val.shape)
```

## Evidence anchors
- `botorch/acquisition/preference.py`
