# PairwiseGP Method Card

## Definition from source
- Source anchor: `botorch/botorch/models/pairwise_gp.py`
- Preference learning GP for pairwise comparison data.

## When to use
- Use when observations are pairwise preferences rather than direct scalar labels.
- Use for preference-based optimization workflows.

## When not to use
- Avoid for direct regression targets with measured scalar outcomes.
- Avoid when preference data is too sparse for stable fitting.

## Minimal call pattern (runnable)
```python
import torch
from botorch.fit import fit_gpytorch_mll
from botorch.models import PairwiseGP, PairwiseLaplaceMarginalLogLikelihood

datapoints = torch.rand(8, 3, dtype=torch.double)
comparisons = torch.tensor([[0, 1], [2, 1], [3, 0], [4, 2]], dtype=torch.long)
model = PairwiseGP(datapoints, comparisons)
mll = PairwiseLaplaceMarginalLogLikelihood(model.likelihood, model)
fit_gpytorch_mll(mll)
print(model.posterior(torch.rand(2, 3, dtype=torch.double)).mean.shape)
```

## Evidence anchors
- `botorch/botorch/models/pairwise_gp.py`
- `test/acquisition/test_active_learning.py`
- `tutorials/bope/bope.ipynb`
