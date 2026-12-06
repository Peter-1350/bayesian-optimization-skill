# Current example outputs

Converted from the repository's earlier `workspace/project/Quantum_Dot_Production/`
sample. No raw Excel or mechanism source materials are included.

This is a live fixture, not just an illustration: it is schema 3.0, it validates
with the current scripts, and `tests/test_skill_scripts.py` checks it.

```text
python scripts/validate_profile.py --profile examples/example_project/profile.json
python scripts/validate_candidate.py --candidate examples/example_project/candidate.json --profile examples/example_project/profile.json
```

The Profile was rewritten during the schema-3.0 migration: hard requirements moved
into `require`, impossible data shapes and multi-objective policies into `forbid`,
and the old `nice_to_have` entry `requires_baseline_points` was dropped because
prerequisites are reported per match, not requested by the project.

`candidate.json` records the Profile and matrix `sha256` values. If you edit
either matrix, the stored Candidate fails validation; regenerate it with
`scripts/match_components.py` instead of editing the file.
