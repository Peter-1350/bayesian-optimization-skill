# Combo config workflow

Turn one validated `candidate.json` into one config per combo. Read
`references/bo_parameters.md` first: it names every parameter, its source, and
whether the runner supports it.

## 1. Choose the combos

Start from `candidate.json`, never from memory. Each combo is one surrogate plus
one acquisition from the Candidate's matches.

- Respect a user limit on how many combos to configure. Otherwise pick a small set
  that differs in a meaningful dimension (e.g. one expected-improvement variant and
  one confidence-bound variant), not near-duplicates.
- A `tie_group` value is a tie, not a ranking. Do not present the alphabetically
  first match of a tie group as "the best model".
- Skip a match whose `prerequisites` the project cannot supply (no noise column,
  no constraint data, no fidelity levels, no reference point). Say why you skipped
  it instead of letting the run fail later.

## 2. Fill the template

Copy `references/config_template.json` to
`<project>/runs/<combo_id>/config.json` and fill it. Never invent a value:

| Config block | Comes from |
|---|---|
| `run.combo_id`, `run.derived_from` | the Candidate: use the matrix names verbatim and record the Candidate path and sha256 |
| `data.*` | `question_define.md` sections 3, 7, 8 and the actual CSV header |
| `bounds` | the decision-space table; never the observed data range |
| `objective.target`, `reporting.*` | the problem statement; `null` when not specified |
| `model.name`, `acquisition.name` | the Candidate match |
| `acquisition.prerequisites` | the match's `prerequisites` list |
| `model.kernel`, `model.likelihood`, `model.fit`, `sampler`, `optimizer`, `normalize`, `execution`, `run.seed*` | run policy: you choose, and you must state it |

Rules that catch most mistakes:

- Every matrix prerequisite of the chosen acquisition must be non-empty: sampler,
  `best_f`, `baseline`, `ref_point`, `constraint_models`, `fidelity_target`, and
  `data.noise.mode: known` for `requires_known_noise`.
- `propose` mode takes `budget.iterations: 1` and `execution.evaluator: null`;
  `optimize` mode requires an evaluator.
- `data.n_initial` must equal the CSV row count; the runner fails otherwise.
- `normalize.outcomes: true` changes the improvement scale and is refused by the
  runner; leave it false or take the generated-script route.

## 3. Validate before running

```text
python scripts/validate_config.py --config "<project>/runs/<combo_id>/config.json"
python scripts/run_bo.py --config "<project>/runs/<combo_id>/config.json" --dry-run
```

The first command is schema-only and needs no torch. The second also checks that
the runner can honour every field and component. If the runner refuses because of
an unsupported component or field, either change the combo or follow the
generated-script route in `workflows/combo_run.md`. Do not delete the offending
field to make validation pass.

## 4. Keep combos comparable

Combos meant to be compared must share `data.*`, `bounds`, `normalize`,
`objective`, `budget`, `seed`, and `reporting.suite_id`. Only the model,
acquisition, and their prerequisites should differ. When they do not share those
fields, say so before presenting any comparison.
