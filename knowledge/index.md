# Bayesian Optimization Knowledge Index

This directory contains the copied BoTorch knowledge base and the selection
rules for the deterministic feature-matrix matcher.

## Navigate

- `botorch-tool/index.md` — top-level component knowledge navigation.
- `botorch-tool/surrogate-models/index.md` — surrogate cards and feature matrix.
- `botorch-tool/acquisition-functions/index.md` — acquisition cards and matrix.
- `matching_rules.md` — exact Profile filtering, scoring, and ranking semantics.
- `botorch-tool/surrogate-models/surrogate_model_matrix.json` — 18 selectable
  surrogate entries, their feature vectors, and the classed feature catalog.
- `botorch-tool/acquisition-functions/acquisition_function_matrix.json` — 34
  selectable acquisition-policy entries and their classed feature catalog.

Read only the component cards relevant to the problem. Feature names, classes,
and coverage come from the matrices; print them with
`python scripts/list_features.py --role surrogate` (or `--role acquisition`).

## Facts the indices used to repeat

- The surrogate folder has 20 `model.md` cards but the matrix has 18 entries:
  `HeteroskedasticGP` and `ModelList` are knowledge-only and can never match.
- The acquisition matrix declares `selection_scope: policy_only`; its results
  screen policies, not all helper, objective, transform, utility, factory, or
  component-binding requirements.
- Those two facts are stated here once. Do not repeat them in other Skill files;
  link back to this section instead.
