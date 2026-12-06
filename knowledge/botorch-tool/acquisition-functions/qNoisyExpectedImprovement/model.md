# qNoisyExpectedImprovement Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/monte_carlo.py`
- `qNoisyExpectedImprovement` is a Monte-Carlo batch acquisition function for noisy objective optimization.
- It does not assume a noiseless `best_f`; instead, it compares candidate improvement against the current baseline set `X_baseline` under the joint posterior over candidate and baseline points.
- It inherits the sample-reduction machinery from `SampleReducingMCAcquisitionFunction` and the cached-baseline update mechanism from `CachedCholeskyMCSamplerMixin`.
- Outcome constraints are supported through the generic MC-constraint weighting pathway; the constructor accepts `constraints`, `eta`, and `posterior_transform` / `objective` hooks.

## When to use
- Use when the objective is noisy and the acquisition should be based on expected improvement relative to already observed points.
- Use when batch candidate recommendation (`q > 1`) is needed and MC-based acquisition is acceptable.
- Use when baseline pruning can reduce redundant observed points and improve runtime.
- Use when constraints should be incorporated through sample-level feasibility weighting.

## When not to use
- Avoid when the task is effectively noiseless and `qExpectedImprovement` / analytic EI is sufficient.
- Avoid when the posterior does not support the sampling/base-sample workflow required by MC acquisition.
- Avoid if you need a strongly numeric-stable objective and should instead prefer `qLogNoisyExpectedImprovement`.
- Avoid when you do not have a meaningful baseline set `X_baseline` for comparison.

## Minimal call pattern (runnable)
```python
import torch
from botorch.acquisition.monte_carlo import qNoisyExpectedImprovement
from botorch.fit import fit_gpytorch_mll
from botorch.models import SingleTaskGP
from botorch.optim import optimize_acqf
from botorch.sampling import SobolQMCNormalSampler
from gpytorch.mlls import ExactMarginalLogLikelihood

X = torch.rand(20, 3, dtype=torch.double)
Y = X.sum(dim=-1, keepdim=True) + 0.1 * torch.randn(20, 1, dtype=torch.double)
model = SingleTaskGP(X, Y)
fit_gpytorch_mll(ExactMarginalLogLikelihood(model.likelihood, model))
acqf = qNoisyExpectedImprovement(model=model, X_baseline=X, sampler=SobolQMCNormalSampler(sample_shape=torch.Size([64])))
bounds = torch.stack([torch.zeros(3, dtype=torch.double), torch.ones(3, dtype=torch.double)])
X_next, _ = optimize_acqf(acqf, bounds=bounds, q=2, num_restarts=5, raw_samples=64)
print(X_next.shape)
```

## Source index
- Source file: `botorch/acquisition/monte_carlo.py`

## Source notes (line-based)
- Definition:
  - L443: Class docstring introduces qNEI for noisy objectives with baseline.
  - L464: `__init__` sets model, X_baseline, sampler, constraints, and caching.
  - L580: `compute_best_f` derives best feasible objective from baseline.
  - L607: `_sample_forward` computes qNEI from posterior samples.
  - L618: `_get_samples_and_objectives` builds samples/objectives for MC eval.
  - L655: `_compute_best_feasible_objective` handles feasibility-weighted best_f.
- Helper (shared):
  - L270: `SampleReducingMCAcquisitionFunction.forward` drives MC evaluation.

## Special variants
- Prefer `qLogNoisyExpectedImprovement` when numerical stability is a concern.
- Set `prune_baseline=True` when many baseline points are dominated and can be removed safely.
- Use `cache_root=True` / low-rank root updates when repeated evaluations over the same baseline are expected.

## Evidence anchors
- `botorch/botorch/acquisition/monte_carlo.py`
- `botorch/test/acquisition/test_monte_carlo.py`
- `tutorials/multi_objective_bo/multi_objective_bo.ipynb`
