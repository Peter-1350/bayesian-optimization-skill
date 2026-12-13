# Combo run workflow

Execute a validated config and record one `results.json`. Read
`references/run_contract.md` for the two execution paths and
`references/results_template.json` for the required output.

## 1. Preconditions

- The config passed both `scripts/validate_config.py` and
  `scripts/run_bo.py --dry-run`.
- The combo's `prerequisites` are actually supplied by the config.
- In `optimize` mode the user authorized evaluation and
  `execution.evaluator` names a real black box. Never invent observed values and
  never point an evaluator at data the pipeline already used.

## 2. Path A: the fixed runner

```text
python scripts/run_bo.py --config "<project>/runs/<combo_id>/config.json"
python scripts/validate_results.py --results "<project>/runs/<combo_id>/results.json"
```

Use this whenever the dry-run accepts the config. It is the tested path and its
results are directly comparable.

## 3. Path B: a generated run script

Use this only when the runner refuses a component or field. The interfacing rule
is the config and the result template, not the runner:

1. Write one script per combo, e.g. `<project>/runs/<combo_id>/bo.py`. It must
   read the same `config.json`, use only the parameters written there, and write
   `results.json` in the `results_template.json` shape.
2. Set `run_meta.execution` to `{"kind": "script", "entrypoint": "<script path>",
   "script_sha256": "<hash of the script>"}`, and fill
   `run_meta.config.effective` with the config the script actually used.
3. Record which prerequisite is satisfied by which construction in a short comment
   block at the top of the script, one line per prerequisite.
4. Validate the same way:
   `python scripts/validate_results.py --results "<project>/runs/<combo_id>/results.json"`

If the script writes its own raw output and the agent maps it into the template
afterwards, keep the raw file next to the result and only rename or regroup
values. Rewriting numbers, dropping an iteration, or filling a missing observation
makes the run invalid regardless of what the validator can detect.

## 4. Failures

A failed run is recorded, not hidden: the runner writes `results.json` with
`status: failed` and `error`. For a generated script, write the same failure record
yourself, then fix the cause and rerun. Never edit a recorded result to match a
newer config; rerun it.

## 5. Report

Per combo report: `status`, `final.best_so_far`, `best_iteration`,
`metrics.evaluations`, `metrics.time_to_target` (when a target exists), wall time,
and the exact failure text. Compare only combos whose `data`, `bounds`,
`normalize`, `objective`, `budget`, and `seed` are identical; otherwise say the
comparison is not controlled.
