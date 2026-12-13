# BO run parameters

Every parameter that can change a BO result has one place in `config_template.json`.
A parameter that is absent from the template does not exist for this Skill.

Three sources, and an agent must not mix them up:

- **problem fact**: comes from `question_define.md` and the data file. Never inferred.
- **combo decision**: comes from `candidate.json`, the component cards, and the
  match's `prerequisites`.
- **run policy**: chosen by the agent, must be explicit, and is recorded in
  `run_meta.config.effective` so it cannot stay implicit.

## 1. Run identity and provenance (`run`)

| Field | Meaning | Source | Default |
|---|---|---|---|
| `combo_id` | stable id for this combo, `model__acquisition` | combo decision | — |
| `mode` | `propose` (recommend only) or `optimize` (evaluate) | run policy | `propose` |
| `seed` | global seed for torch/sampler | run policy | `0` |
| `seed_policy` | `single` or `per_iteration` | run policy | `single` |
| `derived_from.candidate` | path of the Candidate this combo came from | provenance | — |
| `derived_from.candidate_sha256` | that file's hash, `null` while drafting | provenance | `null` |
| `derived_from.surrogate` / `.acquisition` | matrix names, must equal `model.name` / `acquisition.name` | combo decision | — |
| `environment.python/torch/botorch` | stack the config was written against, `null` if unknown | provenance | `null` |

`environment` is a requirement record, not an install instruction. What actually
ran is proven only by `results.run_meta.env`.

## 2. Data and search space (`data`, `bounds`, `normalize`)

| Field | Meaning | Source | Default |
|---|---|---|---|
| `data.path` | CSV with one row per observation, resolved relative to the config | problem fact | — |
| `data.format` | only `csv` in this Skill | — | `csv` |
| `data.x_columns` | decision columns, in bound order | problem fact | — |
| `data.x_types` | `continuous` / `integer` / `categorical` per column | problem fact | — |
| `data.categorical_values` | allowed levels per categorical column, `null` when none | problem fact | `null` |
| `data.y_columns` | response columns | problem fact | — |
| `data.y_direction` | `maximize` / `minimize` per response | problem fact | — |
| `data.constraint_columns` / `.constraint_sense` / `.constraint_bounds` | outcome constraints, aligned arrays; empty when unconstrained | problem fact | `[]` |
| `data.noise.mode` | `inferred`, `known` (per-point column), `fixed` (one scalar) | problem fact | `inferred` |
| `data.noise.column` / `.value` | required for `known` / `fixed`, `null` otherwise | problem fact | `null` |
| `data.fidelity_column` | fidelity input column, `null` when single-fidelity | problem fact | `null` |
| `data.task_column` | task-identity column for joint multi-task modelling | problem fact | `null` |
| `data.n_initial` | rows the file holds; must equal the CSV row count | problem fact | — |
| `bounds` | one `[low, high]` pair per `x_columns` entry | problem fact | — |
| `normalize.inputs` | scale inputs into `[0, 1]` from `bounds` before fitting | run policy | `false` |
| `normalize.outcomes` | standardize responses; changes the improvement scale, so the runner refuses it | run policy | `false` |

## 3. Objective and budget (`objective`, `budget`)

| Field | Meaning | Source | Default |
|---|---|---|---|
| `objective.ref_point` | hypervolume reference point, required only for multi-objective | problem fact | `null` |
| `objective.target` | value that ends the run early | problem fact | `null` |
| `budget.iterations` | BO rounds | problem fact | — |
| `budget.batch_size` | `q`, points per round | problem fact | `1` |
| `budget.max_evaluations` | hard cap on evaluated points across the run | run policy | `null` |
| `budget.stop_on_target` | stop once `objective.target` is reached | run policy | `true` |
| `budget.max_wall_time_s` | wall-clock cap, checked between rounds | run policy | `null` |

## 4. Surrogate (`model`)

| Field | Meaning | Source | Default |
|---|---|---|---|
| `model.name` | matrix surrogate name | combo decision | — |
| `model.kernel` | `null` (component default) or `{family: matern|rbf|rff, ard, nu, lengthscale_prior, outputscale_prior}` | combo decision | `null` |
| `model.likelihood` | `null` (component default) or `{name, noise_prior, noise_constraint}` | combo decision | `null` |
| `model.fit.method` | `mll` (fit hyperparameters) or `fixed` | run policy | `mll` |
| `model.fit.num_restarts` / `.max_iter` | hyperparameter fit effort | run policy | `1` / `50` |

The kernel and likelihood are deliberately `null` by default: the matrix says
which model may be used, not which kernel it was fitted with. Write an override
only when the component card justifies it, and never silently.

## 5. Acquisition and its prerequisites (`acquisition`)

| Field | Meaning | Source | Default |
|---|---|---|---|
| `acquisition.name` | matrix acquisition name | combo decision | — |
| `acquisition.kwargs` | constructor kwargs that are not prerequisites (e.g. `beta`) | combo decision | `{}` |
| `acquisition.prerequisites.sampler` | sampler will be constructed and passed | combo decision | `true` |
| `acquisition.prerequisites.best_f` | `observed_best`, `explicit`, or `null` | combo decision | — |
| `acquisition.prerequisites.baseline` | `all_observed`, `pruned`, or `null` | combo decision | — |
| `acquisition.prerequisites.ref_point` | reference point source for hypervolume, or `null` | combo decision | `null` |
| `acquisition.prerequisites.constraint_models` | how constraint models are supplied, or `null` | combo decision | `null` |
| `acquisition.prerequisites.fidelity_target` | target fidelity levels, or `null` | combo decision | `null` |

The prerequisites block is checked against the matrix: if a match reports
`requires_sampler` / `requires_best_f` / `requires_baseline_points` /
`requires_ref_point` / `requires_constraints` / `requires_fidelity_features`,
the corresponding prerequisite entry must be filled. That is how "this policy
needs something the pipeline does not have" becomes a config error instead of a
runtime surprise.

## 6. Sampler and acquisition optimizer (`sampler`, `optimizer`)

| Field | Meaning | Source | Default |
|---|---|---|---|
| `sampler.name` | sampler class; only meaningful when `prerequisites.sampler` is true | combo decision | `SobolQMCNormalSampler` |
| `sampler.num_samples` | Monte Carlo draws per acquisition evaluation | run policy | `128` |
| `optimizer.method` | acquisition optimizer, `lbfgs` in this Skill | run policy | `lbfgs` |
| `optimizer.num_restarts` | multi-start count | run policy | `5` |
| `optimizer.raw_samples` | candidate points drawn before refinement | run policy | `64` |
| `optimizer.options` | passed to the optimizer (e.g. `maxiter`) | run policy | `{"maxiter": 200}` |
| `optimizer.timeout_s` | per-round optimizer budget | run policy | `null` |

## 7. Execution and reporting (`execution`, `reporting`)

| Field | Meaning | Source | Default |
|---|---|---|---|
| `execution.evaluator` | `path.py:function` for `optimize`, `null` for `propose` | run policy | `null` |
| `execution.failure_policy` | `stop` records a failed run; other values are not supported by the runner yet | run policy | `stop` |
| `execution.output_dir` | where the run writes its results | run policy | beside the config |
| `reporting.suite_id` | groups comparable combo runs | run policy | `null` |
| `reporting.metrics` | which metrics to record, from `best_so_far`, `best_iteration`, `evaluations`, `time_to_target` | run policy | `["best_so_far"]` |
| `objective.target` | also drives `metrics.target_reached` and `time_to_target`; there is no second threshold field | problem fact | `null` |
| `reporting.oracle` | known optimum, benchmarks only | run policy | `null` |

## Runner support versus schema validity

`validate_config.py` checks the schema only (standard library, no torch). The
runner separately refuses configs that ask for something it cannot honour, so an
unsupported parameter can never be silently dropped:

| Config asks for | Runner behaviour |
|---|---|
| `SingleTaskGP` + `qLogExpectedImprovement` / `qLogNoisyExpectedImprovement` / `qUpperConfidenceBound` | supported |
| `noise.mode: known` | supported (`train_Yvar` from `noise.column`) |
| `noise.mode: fixed` | supported (constant `train_Yvar`) |
| `normalize.inputs: true` | supported |
| `objective.target` + `stop_on_target` | supported |
| `budget.max_wall_time_s` | supported |
| `model.kernel` / `model.likelihood` non-null | refused: write a run script instead |
| `normalize.outcomes: true` | refused: it changes the improvement scale |
| `x_types` other than `continuous` | refused |
| constraints, fidelity, task column, multi-objective | refused |
| other model or acquisition names | refused |

Every refused case names the field, so the agent knows whether to change the
combo or to take the generated-script route in `workflows/combo_run.md`.
