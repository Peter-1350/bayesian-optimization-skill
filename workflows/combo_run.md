# Combo run workflow

1. Start from a validated `candidate.json`. Do not run a combo that is not in the
   Candidate unless the user explicitly asks for an out-of-screening run.
2. Explain the shortlist in terms of the Profile: which `require` features the
   match satisfies, which `forbid` features it avoids, its `score`/`tie_group`,
   and its `prerequisites`. Ties are common; say so instead of presenting rank 1
   as a recommendation.
3. Pick the combos to run. Respect any user limit; otherwise propose a small set
   that differs in a meaningful dimension (e.g. one expected-improvement variant
   and one confidence-bound variant) rather than near-duplicates.
4. For each combo, write one `config.json` following `references/run_contract.md`.
   Use only components the runner supports. Check the model and acquisition card
   first and carry over the prerequisites the match reported: a combo whose
   prerequisites the pipeline does not supply cannot run as configured.
5. Validate every config before running:
   `python scripts/run_bo.py --config <project>/config.json --dry-run`
6. Run in `propose` mode unless the user authorized an evaluator. `propose`
   records one recommended batch, so `budget.iterations` must be `1`. In
   `optimize` mode, record the evaluator path and state plainly that observed
   values came from that black box.
7. Validate every recorded result:
   `python scripts/validate_results.py --results <project>/results.json`
8. Report per combo: status, `best_so_far`, `n_observations`, `n_proposed`,
   wall time, and any failure text. Compare only runs whose budget and data are
   comparable; do not rank runs with different budgets or seeds as if they were
   equivalent.

Stop and ask when the user wants a component the runner does not support, when a
combo's prerequisites cannot be supplied, or when a run needs an evaluator that
was not authorized. Never fabricate a results file, re-label a failed run as
completed, or hand-edit recorded values.
