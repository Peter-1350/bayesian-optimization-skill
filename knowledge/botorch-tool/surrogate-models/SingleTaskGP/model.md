# SingleTaskGP Method Card

## Definition from source
- Source anchor: `botorch/botorch/models/gp_regression.py`
- `SingleTaskGP` is an exact single-task GP with dimension-scaled hyperpriors, designed for settings where covariates are normalized and outcomes are standardized.
- It supports both inferred noise (`GaussianLikelihood`) and provided noise (`FixedNoiseGaussianLikelihood`) through `train_Yvar`.
- Multi-output is implemented via batching of independent outputs; cross-output correlation is not modeled in this class.

## When to use
- Use when the problem is single-task regression and outputs are conditionally independent given inputs.
- Use when all outputs share the same training inputs; this is the canonical exact-GP baseline in BoTorch tutorials.
- Use when uncertainty quality is important and dataset size remains in the regime where exact GP inference is computationally feasible.
- Use when observation noise is either known per point (`train_Yvar`) or should be inferred from data.

## When not to use
- Avoid when outputs are correlated and should be modeled through shared task covariance (prefer `MultiTaskGP` family).
- Avoid when independent outputs have different training inputs (prefer `ModelListGP`).
- Avoid for mixed categorical-continuous spaces that require discrete-aware kernels and optimization (prefer `MixedSingleTaskGP`).
- Avoid when sample size makes exact GP fitting computationally prohibitive (consider variational approximations).

## Minimal call pattern (runnable)
```python
import torch
from botorch.fit import fit_gpytorch_mll
from botorch.models import SingleTaskGP
from gpytorch.mlls import ExactMarginalLogLikelihood

X = torch.rand(20, 3, dtype=torch.double)
Y = X.sum(dim=-1, keepdim=True)
model = SingleTaskGP(X, Y)
fit_gpytorch_mll(ExactMarginalLogLikelihood(model.likelihood, model))
print(model.posterior(torch.rand(4, 3, dtype=torch.double)).mean.shape)
```

## Source index
- Source file: `botorch/models/gp_regression.py`

## Source notes (line-based)
- Definition:
  - L53-L60 declares `SingleTaskGP`, with priors and normalization assumptions.
  - L64-L78 documents batch mode for independent outputs and known-noise via `train_Yvar`.
  - L108-L112 `__init__` signature defines training inputs and optional noise.
  - L144-L167 validates shapes, applies input/outcome transforms, and checks scaling.
  - L172-L199 selects likelihood, initializes ExactGP, and builds the covar module.
  - L201-L207 attaches transforms and moves model to device/dtype.
  - L209-L214 `forward` computes mean/covariance for MVN posterior.

## Evidence anchors // 维护知识库自检
- `botorch/botorch/models/gp_regression.py`
- `test/test_cross_validation.py`
- `tutorials/batch_mode_cross_validation/batch_mode_cross_validation.ipynb`
