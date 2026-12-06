# qExpectedImprovement Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/monte_carlo.py`
- `qExpectedImprovement` is the batch Monte-Carlo form of expected improvement.
- It targets a known incumbent `best_f` and estimates improvement under posterior samples.
- It is the standard batch extension of EI when analytic EI is not sufficient for `q > 1`.

## When to use
- Use for noiseless or effectively de-noised single-objective optimization.
- Use when batch recommendation is required.
- Use when you want the classic EI tradeoff with MC-based scalability.

## When not to use
- Avoid when the observations are strongly noisy; prefer `qNoisyExpectedImprovement` or `qLogNoisyExpectedImprovement`.
- Avoid when you do not have a reliable incumbent `best_f`.
- Avoid when the objective needs strong tail robustness; prefer log variants.

## Minimal call pattern
```python
import torch
from botorch.acquisition.monte_carlo import qExpectedImprovement
from botorch.fit import fit_gpytorch_mll
from botorch.models import SingleTaskGP
from botorch.optim import optimize_acqf
from botorch.sampling import SobolQMCNormalSampler
from gpytorch.mlls import ExactMarginalLogLikelihood

X = torch.rand(16, 3, dtype=torch.double)
Y = (X[:, :1] + X[:, 1:2]).clamp_min(0.0)
model = SingleTaskGP(X, Y)
fit_gpytorch_mll(ExactMarginalLogLikelihood(model.likelihood, model))
acqf = qExpectedImprovement(model=model, best_f=Y.max().item(), sampler=SobolQMCNormalSampler(sample_shape=torch.Size([64])))
bounds = torch.stack([torch.zeros(3, dtype=torch.double), torch.ones(3, dtype=torch.double)])
X_next, _ = optimize_acqf(acqf, bounds=bounds, q=2, num_restarts=5, raw_samples=64)
print(X_next.shape)
```

## Source index
- Source file: `botorch/acquisition/monte_carlo.py`

## Source notes (line-based)
- Definition:
  - L352: Class docstring introduces qEI as MC batch EI.
  - L374: `__init__` sets model, best_f, sampler, and objective hooks.
  - L427: `_sample_forward` computes MC EI from samples and objectives.
- Helper (shared):
  - L270: `SampleReducingMCAcquisitionFunction.forward` drives MC evaluation.

## Evidence anchors
- `botorch/botorch/acquisition/monte_carlo.py`
- `botorch/test/acquisition/test_monte_carlo.py`
