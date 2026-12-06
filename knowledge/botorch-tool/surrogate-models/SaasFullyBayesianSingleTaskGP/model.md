# SaasFullyBayesianSingleTaskGP Method Card

## Definition from source
- Source anchor: `botorch/botorch/models/fully_bayesian.py`
- `SaasFullyBayesianSingleTaskGP` is a fully Bayesian single-task GP with SAAS prior, targeting sparse structure in high-dimensional BO.
- Posterior inference is performed via MCMC (NUTS) over hyperparameters, producing ensemble-style posterior uncertainty rather than point-estimate hyperparameters.
- The class assumes normalized inputs and standardized outputs, and is intentionally separated from `fit_gpytorch_mll` workflows.

## When to use
- Use when dimensionality is high and data is limited, so shrinkage over irrelevant dimensions is statistically beneficial.
- Use when uncertainty calibration quality is a first-class criterion (for example chemistry optimization with exploration risk control).
- Use when computational budget permits NUTS-based fitting and iterative posterior sampling.
- Use when MAP or exact point-estimate surrogates exhibit unstable feature relevance and overfitting behavior.

## When not to use
- Avoid when latency or compute budget cannot support MCMC warmup and sampling.
- Avoid when pipeline infrastructure only supports `fit_gpytorch_mll`-style fitting routines.
- Avoid when input normalization and output standardization assumptions cannot be enforced reliably.
- Avoid for low-dimensional, data-rich settings where simpler exact GP baselines are already stable and well-calibrated.

## Minimal call pattern (runnable)
```python
import torch
from botorch.fit import fit_fully_bayesian_model_nuts
from botorch.models import SaasFullyBayesianSingleTaskGP

X = torch.rand(12, 6, dtype=torch.double)
Y = X[:, :2].sum(dim=-1, keepdim=True)
model = SaasFullyBayesianSingleTaskGP(X, Y)
fit_fully_bayesian_model_nuts(model, warmup_steps=16, num_samples=16, thinning=4, disable_progbar=True)
print(model.posterior(torch.rand(2, 6, dtype=torch.double)).mean.shape)
```

## Evidence anchors
- `botorch/botorch/models/fully_bayesian.py`
- `test/acquisition/test_bayesian_active_learning.py`
- `tutorials/saasbo/saasbo.ipynb`
