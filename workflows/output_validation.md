# Output validation workflow

## Profile

Run:

```text
python scripts/validate_profile.py --profile "<project>/profile.json"
```

The validator checks JSON parsing, the schema-3.0 top-level shape, required
metadata, date format, the three buckets per role, duplicate and overlapping
features, exact feature names and their `class` from the copied matrices, that
`require`/`forbid` is not empty, and that no `require` feature is unsatisfiable in
the current matrix. A failure is a stop condition; do not run matching until fixed.

## Candidate

Run:

```text
python scripts/validate_candidate.py --candidate "<project>/candidate.json" --profile "<project>/profile.json"
```

The validator checks the Candidate shape and metadata, verifies that the recorded
Profile and matrix `sha256` values match the files in use, and recomputes
deterministic role results from the same Profile and matrices using the matcher's
shared function. This catches stale, edited, incomplete, misranked, mismatched,
and moved-project Candidates.

## Config

Run:

```text
python scripts/validate_config.py --config "<project>/runs/<combo_id>/config.json"
python scripts/run_bo.py --config "<project>/runs/<combo_id>/config.json" --dry-run
```

The first is schema-only and needs no torch. The second also proves the runner can
honour every field. A config that fails either check is a stop condition, and a
field is never deleted just to pass validation.

## Run output

Run:

```text
python scripts/validate_results.py --results "<project>/results.json"
```

The validator checks the run contract in `references/run_contract.md`: metadata
and config hash, honest `status`/`error`, alignment of proposals and
observations, `best_so_far` recomputed from the recorded trajectory,
`n_observations`/`n_proposed`, and the mode-specific observation rules.

## Cross-file and project checks

- `question_define.md` exists, is non-empty, and marks unresolved claims.
- Every `require`/`forbid` entry is supported by that definition and the source
  evidence; a hard filter without evidence is a defect even when it validates.
- Candidate's echoed buckets agree with the Profile.
- A combo's `config.json` names a model and acquisition that appear in the
  Candidate, records the Candidate hash, and supplies every prerequisite the match
  reported.
- Combos presented as comparable share `data`, `bounds`, `normalize`, `objective`,
  `budget`, and `seed`.
- Candidate and result files were generated inside the target project directory.
- Original source files still exist and are unchanged; copied source hashes can
  be compared where initialization state records them.
- Do not validate a legacy example by assuming its embedded paths are current.
  Regenerate its Candidate or results in a test project if needed.

Report the exact failed check and leave unrelated files untouched.
