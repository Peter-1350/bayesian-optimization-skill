# Output format and provenance

## `question_define.md`

Use `question_define_template.md` as the required section structure. Keep
source references visible, preserve units and original variable names, and mark
unknown/ambiguous entries rather than fabricating values. Section 7/8 supply the
evidence for `require` and `forbid` entries.

## `profile.json` (schema 3.0)

The template defines:

- `profile_meta` with `schema_version`, `name`, `generated_from`, `generated_at`
- `surrogate.require` / `.forbid` / `.prefer`
- `acquisition.require` / `.forbid` / `.prefer`

Bucket meaning and the class rules enforced by `scripts/validate_profile.py`:

| Bucket | Matrix value | Allowed feature classes | Effect |
|---|---|---|---|
| `require` | must be `1` | `data`, `property` | hard filter |
| `forbid` | must be `0` | `data`, `property`, `prerequisite` | hard filter |
| `prefer` | scored when `1` | `property` | ordering only, never filters |

Feature names, classes, and descriptions live only in
`knowledge/botorch-tool/*/*_matrix.json`; `scripts/list_features.py` prints them
with current coverage. There is no separate vocabulary copy to drift.

## `candidate.json`

Produced by `scripts/match_components.py`:

```json
{
  "candidate_meta": {
    "generated_at": "YYYY-MM-DD",
    "matcher_version": "2",
    "profile": {"path": "<portable path>", "sha256": "<64 hex>"},
    "matrices": {
      "surrogate": {"path": "...", "schema_version": "3.0", "sha256": "<64 hex>"},
      "acquisition": {"path": "...", "schema_version": "3.0", "sha256": "<64 hex>"}
    }
  },
  "surrogate": {
    "require": ["<feature>"],
    "forbid": ["<feature>"],
    "prefer": ["<feature>"],
    "matches": [
      {
        "name": "<matrix component name>",
        "score": 1,
        "prefer_hits": ["<matched preferred feature>"],
        "prerequisites": ["<prerequisite feature the component needs>"],
        "tie_group": 0
      }
    ],
    "match_count": 1
  },
  "acquisition": {"...": "same shape"}
}
```

- Paths are recorded relative to the Skill root when inside it, otherwise
  absolute; validation compares hashes, not paths, so a moved project still
  validates. A stale Profile or edited matrix fails.
- `tie_group` is a dense rank over distinct scores: `0` is the best score, and
  every match sharing a score shares a group. Equal groups are unresolved ties.
- `prerequisites` come from features of class `prerequisite` that the component
  needs; they feed `config.json`, not the Profile.
- The strings above describe field types and locations, not literal values.
  Matching is initial screening; it does not create an optimization pipeline.

## `config.json` and `results.json`

Shapes are `references/config_template.json` (schema 2) and
`references/results_template.json` (schema 2). Parameter meanings and which of
the three sources (`problem fact`, `combo decision`, `run policy`) each field
belongs to are in `references/bo_parameters.md`. Execution rules for the fixed
runner and for generated scripts are in `references/run_contract.md`. One combo,
one config, one result file; `scripts/validate_config.py` and
`scripts/validate_results.py` enforce both shapes.
