# MixedSingleTaskGP Method Card

## Definition from source
- Source anchor: `botorch/botorch/models/gp_regression_mixed.py`
- `MixedSingleTaskGP` extends `SingleTaskGP` to mixed spaces by combining continuous kernels and `CategoricalKernel` terms over Hamming-distance structure.
- The implemented covariance uses additive and multiplicative interactions between continuous and categorical components, enabling nontrivial cross-effects.
- Categorical dimensions are explicit (`cat_dims`) and treated as discrete variables in model construction.

## When to use
- Use when `Procedure.md` identifies at least one categorical decision variable together with continuous variables.
- Use when interactions between categorical settings and continuous controls are expected to influence the response surface.
- Use when you need GP-based uncertainty in mixed domains without one-hot expansion into a purely continuous surrogate.
- Use with mixed-variable acquisition optimization (e.g., `optimize_acqf_mixed`) because gradients are not provided for categorical coordinates.

## When not to use
- Avoid for fully continuous domains where `SingleTaskGP` is simpler and typically better calibrated.
- Avoid when categorical columns are incorrectly encoded/declared; misspecified `cat_dims` invalidates kernel semantics.
- Avoid when acquisition optimization assumes fully differentiable coordinates over all dimensions.
- Avoid when category cardinality and sample size imply weak support per category level, causing unstable hyperparameter estimates.

## Minimal call pattern (runnable)
```python
import torch
from botorch.fit import fit_gpytorch_mll
from botorch.models import MixedSingleTaskGP
from gpytorch.mlls import ExactMarginalLogLikelihood

cont = torch.rand(24, 2, dtype=torch.double)
cat = torch.randint(0, 3, (24, 1), dtype=torch.double)
X = torch.cat([cont, cat], dim=-1)
Y = cont.sum(dim=-1, keepdim=True) + 0.1 * cat
model = MixedSingleTaskGP(X, Y, cat_dims=[-1])
fit_gpytorch_mll(ExactMarginalLogLikelihood(model.likelihood, model))
print(model.posterior(X[:3]).mean.shape)
```

## Source index
- Source file: `botorch/models/gp_regression_mixed.py`

## Source notes (line-based)
- Definition:
  - L29-L58: Class docstring describes mixed-space GP, kernel form, and example.
  - L60-L161: `__init__` constructs mixed kernels and calls `SingleTaskGP.__init__`.
- Helper (shared):
  - L163-L182: `construct_inputs` maps dataset + categorical indices into init kwargs.

## Evidence anchors
- `botorch/botorch/models/gp_regression_mixed.py`
- `test/models/test_gp_regression_mixed.py`
