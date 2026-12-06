# PairwiseBayesianActiveLearningByDisagreement Method Card

## Definition from source
- Source anchor: `botorch/acquisition/preference.py`
- MC BALD for preference models; expects q=2 candidates.

## When to use
- Use for active learning in preference settings (PairwiseGP).
- Use when selecting pairwise comparisons (q=2).

## When not to use
- Avoid for standard regression BO.
- Avoid for q != 2.

## Minimal call pattern (runnable)
```python
import torch
from botorch.acquisition.preference import PairwiseBayesianActiveLearningByDisagreement
from botorch.models import PairwiseGP

X = torch.rand(6, 2)
comps = torch.tensor([[0, 1], [2, 3]])
pref_model = PairwiseGP(X, comps)
acq = PairwiseBayesianActiveLearningByDisagreement(pref_model)
val = acq(torch.rand(1, 2, 2))
print(val.shape)
```

## Evidence anchors
- `botorch/acquisition/preference.py`
