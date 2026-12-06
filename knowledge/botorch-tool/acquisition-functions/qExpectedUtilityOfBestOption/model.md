# qExpectedUtilityOfBestOption Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/preference.py`
- Batch expected utility of best option for preference-based BO.

## When to use
- Use in preference-based optimization where utility is learned from comparisons.
- Use when recommending a batch of options for pairwise preference queries.

## When not to use
- Avoid when the objective is a direct scalar measurement and EI/NEI is sufficient.
- Avoid when there is no preference model available.

## Minimal call pattern
```python
import torch
from botorch.acquisition.preference import qExpectedUtilityOfBestOption

acqf = qExpectedUtilityOfBestOption(model=model)
value = acqf(test_X)
```

## Evidence anchors
- `botorch/botorch/acquisition/preference.py`
