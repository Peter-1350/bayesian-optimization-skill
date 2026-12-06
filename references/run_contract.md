# Run contract (config.json and results.json)

One combo = one config file + one result file. The runner is fixed
(`scripts/run_bo.py`); a combo never generates its own script. That keeps results
comparable and validatable.

Tested with Python 3.10.19, torch 2.8.0+cpu, botorch 0.16.1 on Windows: one
`propose` run and one 3-round `optimize` run against a toy evaluator, both
validated by `scripts/validate_results.py`.

## config.json (schema 1)

```json
{
  "combo_id": "stgp__qlogei",
  "seed": 0,
  "data": {"path": "data.csv", "x_columns": ["x1", "x2"], "y_column": "y"},
  "bounds": [[0.0, 1.0], [0.0, 1.0]],
  "objective": {"direction": "maximize"},
  "budget": {"iterations": 3, "batch_size": 1},
  "model": {"name": "SingleTaskGP"},
  "acquisition": {"name": "qLogExpectedImprovement", "kwargs": {}},
  "sampler": {"num_samples": 128},
  "optimize": {"num_restarts": 5, "raw_samples": 64}
}
```

- `data.path` is resolved relative to the config file. The CSV must already
  contain one row per observation and exactly the configured columns.
- `bounds` needs one `[low, high]` pair per `x_columns` entry, `low < high`.
- `objective.direction` is `maximize` or `minimize`; one scalar target only.
- `budget.iterations` counts BO rounds, `budget.batch_size` is `q`.
- `model.name` and `acquisition.name` must be in the runner's current support
  list; anything else is a config error, not a silent fallback.
- Supported today: model `SingleTaskGP`; acquisition
  `qLogExpectedImprovement`, `qLogNoisyExpectedImprovement`,
  `qUpperConfidenceBound` (`kwargs.beta`). Add a component to the runner before
  configuring it.

## Modes

- `propose`: fit on the data and record the recommended batch. Nothing is
  evaluated, so every `observations` entry is `null` and `budget.iterations`
  must be `1`; without new observations every further round would repeat the
  same batch.
- `optimize`: requires `--evaluator path/to/black_box.py:function` where the
  function takes a list of floats and returns a float. Use it for offline replay
  and benchmarks, or when the user has authorized evaluation.

## results.json (schema 1)

```json
{
  "run_meta": {
    "schema_version": 1,
    "combo_id": "stgp__qlogei",
    "generated_at": "YYYY-MM-DD",
    "seed": 0,
    "mode": "propose",
    "status": "completed",
    "error": null,
    "wall_time_s": 12.3,
    "config": {
      "path": "config.json",
      "sha256": "<64 hex>",
      "effective": {"combo_id": "stgp__qlogei", "...": "config with runner defaults resolved"}
    },
    "env": {"python": "3.10.19", "torch": "2.8.0", "botorch": "0.10.0"}
  },
  "data": {"path": "data.csv", "x_columns": ["x1", "x2"], "y_column": "y", "n_initial": 12},
  "objective": {"direction": "maximize"},
  "initial": {"n": 12, "best_so_far": 0.42},
  "iterations": [
    {"iteration": 1, "proposals": [[0.1, 0.2]], "observations": [null], "best_so_far": 0.42}
  ],
  "final": {
    "best_so_far": 0.42,
    "best_x": [0.3, 0.4],
    "recommended": [0.1, 0.2],
    "n_observations": 12,
    "n_proposed": 1
  }
}
```

Guarantees the validator enforces:

- `run_meta.status` is truthful: `failed` requires a non-empty `error`, and a
  failed run is still written, never discarded.
- `best_so_far` at every iteration and in `final` equals the running best
  recomputed from `initial` plus the recorded observations, in order.
- `n_observations` equals initial rows plus evaluated points; `n_proposed` equals
  the number of proposals; observations align 1:1 with proposals.
- `propose` reports no observations; a completed `optimize` reports all of them.
- `config.sha256` and `env` make the run traceable to its exact config and stack;
  `config.effective` is the resolved config (runner defaults filled in) and must
  itself pass `validate_config`, so a run can be reproduced without guessing
  which defaults were used.

## What a run does not prove

A completed run shows that one config executed and was recorded faithfully. It is
not evidence that the model or acquisition was the right choice, and not a
scientific conclusion. Report it as one screened combo among the shortlist.
