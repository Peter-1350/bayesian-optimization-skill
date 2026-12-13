# Run contract

One combo = one `config.json` + one `results.json`. Shapes live in
`references/config_template.json` (schema 2) and
`references/results_template.json` (schema 2); every parameter and its source is
documented in `references/bo_parameters.md`. This file states the rules that the
templates cannot express.

## Two ways to execute a config

| | runner | generated script |
|---|---|---|
| Code | `scripts/run_bo.py` | written by the agent for one config |
| When | the combo uses a supported component | the runner refuses a field or component |
| Result writer | the runner | the script itself (preferred), or the agent wrapping the script's raw output |
| `run_meta.execution` | `{"kind": "runner", "entrypoint": "scripts/run_bo.py", "script_sha256": <hash>}` | `{"kind": "script", "entrypoint": "<script path>", "script_sha256": <hash>}` |

Both paths must produce the same `results.json` shape and pass
`scripts/validate_results.py`. When the agent wraps raw script output instead of
having the script write `results.json`, the raw output must be kept next to the
result, and the wrapper may only rename and regroup values — never change a
number, drop an iteration, or invent an observation.

## Validation guarantees

`scripts/validate_config.py` checks shape, cross-field consistency, that model and
acquisition names exist in the matrices, and that every matrix `prerequisite` of
the chosen acquisition is satisfied by the config. It does not need torch.

The runner additionally checks that it can honour the config. Anything it cannot
honour is an error naming the field; it never silently ignores a parameter.

`scripts/validate_results.py` checks:

- honest `run_meta.status` / `error`, and that a failed run is still recorded;
- `run_meta.config.effective` is a valid config and agrees with `run_meta` on
  `combo_id`, `seed`, and `mode`; `data` agrees with it on columns and row count;
- proposals and observations align, and `best_so_far` at every iteration equals
  the running best recomputed from the recorded observations;
- `n_observations`, `n_proposed`, `best_iteration`, and `metrics` agree with the
  recorded trajectory;
- `propose` reports no observations while a completed `optimize` reports all of
  them; `execution.script_sha256` hashes the code that produced the numbers.

## What a run does not prove

A completed run shows that one config executed and was recorded faithfully. It is
not evidence that the model or acquisition was the right choice, and not a
scientific conclusion. Report it as one screened combo among the shortlist.
