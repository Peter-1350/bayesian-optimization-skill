# qBayesianActiveLearningByDisagreement Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/bayesian_active_learning.py`
- Batch BALD acquisition for information gain in active learning.

## When to use
- Use for active learning where information gain is the main objective.
- Use when batch candidate selection is needed.

## When not to use
- Avoid when direct objective improvement is the primary goal.
- Avoid when a lightweight EI/UCB policy is sufficient.

## Minimal call pattern
```python
import torch
from botorch.acquisition.bayesian_active_learning import qBayesianActiveLearningByDisagreement
from botorch.sampling.normal import SobolQMCNormalSampler

acqf = qBayesianActiveLearningByDisagreement(
    model=model,
    sampler=SobolQMCNormalSampler(sample_shape=torch.Size([64])),
)
value = acqf(test_X)
```

## Evidence anchors
- `botorch/botorch/acquisition/bayesian_active_learning.py`
