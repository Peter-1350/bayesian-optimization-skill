# Example run (one combo, fixed runner)

`config.json` + `data.csv` show the shape of a combo config and the result
contract. `results.json` is a real `propose` run kept as a validating fixture.

```text
# validate the config without importing torch
python scripts/run_bo.py --config examples/example_run/config.json --dry-run

# recommend one batch from the 6 existing rows
python scripts/run_bo.py --config examples/example_run/config.json --mode propose

# full loop against the offline toy evaluator (edit budget.iterations to > 1 first)
python scripts/run_bo.py --config examples/example_run/config.json --mode optimize \
  --evaluator examples/example_run/black_box.py:score --output /tmp/results.json

python scripts/validate_results.py --results examples/example_run/results.json
```

`black_box.py` is only for offline replay and benchmarks. In a real project the
evaluator is the experiment or simulation the user authorized; never invent
observed values.
