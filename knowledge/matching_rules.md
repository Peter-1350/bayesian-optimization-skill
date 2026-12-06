# Deterministic matching rules

The source implementation is `scripts/match_components.py`, copied from
`bo_knowledge_agent/scripts/match_candidates.py`. The default matrix paths were
adapted to this Skill and the matcher gained `forbid`, `prerequisites`,
`tie_group`, a pre-validation call, and content hashing. Filtering and scoring
remain deterministic and unweighted.

## Profile inputs

`profile.json` has `profile_meta`, `surrogate`, and `acquisition` objects.
Each role has three arrays:

- `require`: feature names that every returned entry must have with value `1`.
- `forbid`: feature names that every returned entry must have with value `0`.
- `prefer`: feature names used only for scoring among entries that passed both
  hard filters.

Feature names and their `class` come from the role's matrix `feature_catalog`.
`scripts/validate_profile.py` enforces:

- `require` holds `data` or `property` features;
- `forbid` holds `data`, `property`, or `prerequisite` features;
- `prefer` holds `property` features only;
- no feature appears in two buckets;
- `require` and `forbid` are not both empty;
- every `require` feature is satisfiable by at least one matrix entry;
- every name exists in that role's catalog.

`require` and `forbid` are hard filters; `prefer` never filters.

## Filtering, score, and ordering

For each role independently, the matcher:

1. Keeps matrix entries whose `feature_vector` is `1` for every `require` feature.
2. Drops entries whose `feature_vector` is `1` for any `forbid` feature.
3. Counts the `prefer` features whose matrix value is `1`; this is the `score`.
4. Emits matching `prefer` names as `prefer_hits`, the entry's `prerequisite`
   features as `prerequisites`, and a dense `tie_group` per distinct score.
5. Sorts by descending score, then ascending component name.
6. Emits the input buckets, ordered matches, and `match_count`.

There are no weights, fuzzy matches, penalties, or semantic model ranking. A
feature absent from a matrix vector is treated as `0` by the matcher; the
validator rejects unknown names and unsatisfiable `require` entries before
matching, and the matcher itself refuses a Profile that fails validation.

## Interpretation limits

- A zero-match result is a valid result, not a reason to weaken requirements
  automatically. Review the problem facts with the user.
- A high score only means more requested `prefer` features matched; it is not a
  calibrated probability or proof of suitability. Equal `tie_group` values are
  ties, not ranks.
- `forbid` is often the load-bearing bucket: without it, single-objective
  problems keep multi-objective policies in the shortlist.
- `prerequisites` are not preferences. They say what a component needs from the
  pipeline (sampler, `best_f`, reference point, baseline points) and belong in
  `config.json`.
- The acquisition matrix is policy-only. After screening, inspect selected
  knowledge cards and identify additional model, objective, transform, sampler,
  constraint, and optimization requirements before implementation.
- Matrix values and cards can disagree or be incomplete. Cite the conflicting
  files and stop short of resolving unsupported claims.

## Evidence

- `botorch-tool/surrogate-models/surrogate_model_matrix.json`
- `botorch-tool/acquisition-functions/acquisition_function_matrix.json`
- `scripts/match_components.py`
- `scripts/list_features.py`
- `scripts/validate_profile.py`
- `scripts/validate_candidate.py`
- `scripts/validate_results.py`
