# MultiTaskGP Method Card

## Definition from source
- Source anchor: `botorch/botorch/models/multitask.py`
- `MultiTaskGP` is an exact ICM-based multi-task GP that models cross-task covariance through a dedicated task kernel.
- Task identity is represented as a task-feature column in `train_X`; posterior coupling is learned jointly with data-space covariance.
- The class assumes shared inferred noise across tasks when `train_Yvar` is absent, and currently does not model task-specific inferred noise levels.

## When to use
- Use when `Procedure.md` indicates multiple related tasks with expected positive transfer (shared latent structure).
- Use when each observation can be assigned a valid task index (`task_feature`) and cross-task generalization is scientifically meaningful.
- Use when modeling inter-task correlation is essential for sample efficiency and predictive uncertainty.
- Use when output correlations are substantive and cannot be represented as independent outputs.

## When not to use
- Avoid when outputs are independent with different training sets; `ModelListGP` is usually the correct abstraction.
- Avoid when task labels are unstable or semantically ambiguous; task-kernel estimates become unreliable.
- Avoid when each task requires distinct inferred noise levels not supported by this class configuration.
- Avoid when there is no credible task relationship; forced sharing can degrade fit and recommendation quality.

## Minimal call pattern (runnable)
```python
import torch
from botorch.fit import fit_gpytorch_mll
from botorch.models import MultiTaskGP
from gpytorch.mlls import ExactMarginalLogLikelihood

X0 = torch.rand(10, 2, dtype=torch.double)
X1 = torch.rand(10, 2, dtype=torch.double)
T0 = torch.zeros(10, 1, dtype=torch.double)
T1 = torch.ones(10, 1, dtype=torch.double)
X = torch.cat([torch.cat([X0, T0], -1), torch.cat([X1, T1], -1)], 0)
Y = torch.cat([X0.sum(-1, keepdim=True), 1.0 + X1.sum(-1, keepdim=True)], 0)
model = MultiTaskGP(X, Y, task_feature=-1)
fit_gpytorch_mll(ExactMarginalLogLikelihood(model.likelihood, model))
print(model.posterior(X[:3]).mean.shape)
```

## Source index
- Source file: `botorch/models/multitask.py`

## Source notes (line-based)
- Definition:
  - L128-L148: Class docstring describes ICM-based multitask GP and task feature usage.
  - L153: `__init__` signature sets core inputs and task feature settings.
  - L422: `forward` builds mean/covariance for multitask posterior.
- Helper (shared):
  - L88: `_compute_multitask_mean` helper for task-aware mean construction.
  - L360: `_map_tasks` maps task indices for posterior construction.
  - L397: `_split_inputs` splits data/task features.
  - L438: `eval` overrides model eval behavior.
  - L461: `get_all_tasks` enumerates known task indices.
  - L481: `construct_inputs` builds init kwargs from dataset.

## Evidence anchors
- `botorch/botorch/models/multitask.py`
- `test/test_cross_validation.py`
- `tutorials/composite_mtbo/composite_mtbo.ipynb`
