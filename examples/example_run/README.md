# Example run (one combo, fixed runner)

`config.json` is a schema-2 config filled from `references/config_template.json`;
`data.csv` holds six initial observations; `results.json` is a real `propose` run
kept as a validating fixture. Parameter meanings are in
`references/bo_parameters.md`.

```text
# schema only (no torch needed)
python scripts/validate_config.py --config examples/example_run/config.json

# schema plus runner support
python scripts/run_bo.py --config examples/example_run/config.json --dry-run

# recommend one batch from the six existing rows (run.mode is propose)
python scripts/run_bo.py --config examples/example_run/config.json
python scripts/validate_results.py --results examples/example_run/results.json
```

For a full loop, copy the config, set `run.mode` to `optimize`, raise
`budget.iterations`, and set `execution.evaluator` to
`black_box.py:score`:

```text
python scripts/run_bo.py --config /tmp/optimize.json
python scripts/validate_results.py --results /tmp/results.json
```

`black_box.py` is only for offline replay and benchmarks. In a real project the
evaluator is the experiment or simulation the user authorized; observed values are
never invented.
