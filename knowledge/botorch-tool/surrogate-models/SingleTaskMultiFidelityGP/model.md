# SingleTaskMultiFidelityGP Method Card

## Definition from source
- Source anchor: `botorch/botorch/models/gp_regression_fidelity.py`
- `SingleTaskMultiFidelityGP` is an exact GP for single-task multi-fidelity modeling, built as a `SingleTaskGP` with fidelity-aware covariance structure.
- It injects dedicated kernels for fidelity dimensions (downsampling and/or iteration fidelity), enabling joint inference across low- and high-fidelity observations.
- The constructor enforces at least one fidelity coordinate (`data_fidelities` or `iteration_fidelity`), reflecting explicit structural assumptions of the model class.

## When to use
- Use when `Procedure.md` includes one or more fidelity variables that index evaluation quality, resolution, or iteration depth.
- Use when low-fidelity observations are cheaper but statistically coupled to the target high-fidelity outcome.
- Use when the BO loop must transfer information across fidelities rather than fit separate surrogates per fidelity level.
- Use for cost-aware or budget-aware optimization where fidelity allocation is part of the search policy.

## When not to use
- Avoid when the dataset has no explicit fidelity feature; this class raises an error by design in that case.
- Avoid when fidelity labels are nominal categories without an ordered/metric interpretation consistent with fidelity kernels.
- Avoid when low-fidelity and high-fidelity signals are weakly related; cross-fidelity transfer may then bias posterior structure.
- Avoid when multi-task structure (task covariance) rather than fidelity structure is the dominant modeling requirement.

## Minimal call pattern (runnable)
```python
import torch
from botorch.fit import fit_gpytorch_mll
from botorch.models import SingleTaskMultiFidelityGP
from gpytorch.mlls import ExactMarginalLogLikelihood

X = torch.rand(20, 4, dtype=torch.double)
Y = X[:, :3].sum(dim=-1, keepdim=True) + 0.2 * X[:, 3:4]
model = SingleTaskMultiFidelityGP(X, Y, data_fidelities=[-1])
fit_gpytorch_mll(ExactMarginalLogLikelihood(model.likelihood, model))
print(model.posterior(torch.rand(2, 4, dtype=torch.double)).mean.shape)
```

## Source index
- Source file: `botorch/models/gp_regression_fidelity.py`

## Source notes (line-based)
- Definition:
  - L53-L65: Class docstring describes single-task multi-fidelity GP and kernel design.
  - L67-L157: `__init__` builds fidelity-aware covariances and validates fidelity inputs.
- Helper (shared):
  - L159-L173: `construct_inputs` maps dataset and fidelity metadata into init kwargs.
  - L176-L325: `_setup_multifidelity_covar_module` builds fidelity kernel structure.

## Evidence anchors
- `botorch/botorch/models/gp_regression_fidelity.py`
- `test/acquisition/test_max_value_entropy_search.py`
- `tutorials/discrete_multi_fidelity_bo/discrete_multi_fidelity_bo.ipynb`
