# ModelListGP Method Card

## Definition from source
- Source anchor: `botorch/botorch/models/model_list_gp_regression.py`
- `ModelListGP` composes multiple single-output GP models into a unified multi-output interface while keeping each output surrogate independent.
- It is specifically designed to allow different training input sets and potentially different GP model types per output.
- Statistical coupling across outputs is not learned; composition is structural (container-level) rather than covariance-level.

## When to use
- Use when outputs are independent but measured on nonaligned or different-sized design sets.
- Use when per-output model customization is required (for example distinct kernels/transforms/noise settings by output).
- Use when a single BoTorch interface is needed for downstream acquisition/objective handling over multiple independent outputs.
- Use when block-design assumptions of batched multi-output exact GP are violated.

## When not to use
- Avoid when outputs are strongly correlated and correlation learning is required (prefer multi-task models).
- Avoid when all outputs share the same design and structure and a batched model would be computationally superior.
- Avoid when sequential evaluation overhead of independent submodels becomes a runtime bottleneck.
- Avoid when users implicitly expect shared posterior structure across outputs.

## Minimal call pattern (runnable)
```python
import torch
from botorch.fit import fit_gpytorch_mll
from botorch.models import ModelListGP, SingleTaskGP
from gpytorch.mlls import SumMarginalLogLikelihood

X1, Y1 = torch.rand(16, 2, dtype=torch.double), torch.rand(16, 1, dtype=torch.double)
X2, Y2 = torch.rand(10, 2, dtype=torch.double), torch.rand(10, 1, dtype=torch.double)
model = ModelListGP(SingleTaskGP(X1, Y1), SingleTaskGP(X2, Y2))
fit_gpytorch_mll(SumMarginalLogLikelihood(model.likelihood, model))
print(model.posterior(torch.rand(2, 2, dtype=torch.double)).mean.shape)
```

## Source index
- Source file: `botorch/models/model_list_gp_regression.py`

## Source notes (line-based)
- Definition:
  - L24-L39: Class docstring describes independent model list for multi-output.
  - L41-L53: `__init__` sets up submodels and container likelihood.
- Helper (shared):
  - L57-L128: `condition_on_observations` handles per-submodel conditioning.
  - L130-L133: `_set_transformed_inputs` stores transformed training inputs.
  - L135-L138: `_revert_to_original_inputs` restores original inputs.

## Evidence anchors
- `botorch/botorch/models/model_list_gp_regression.py`
- `test/acquisition/test_analytic.py`
- `tutorials/closed_loop_botorch_only/closed_loop_botorch_only.ipynb`
