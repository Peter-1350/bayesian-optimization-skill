Return only valid JSON matching this profile template. Do not use Markdown fences.
Keep the template nesting exactly: `surrogate` and `acquisition` are separate
objects, each with exactly three arrays: `require`, `forbid`, `prefer`.

Bucket meanings:
- `require`: the matrix row must have every listed feature equal to 1.
- `forbid`: the matrix row must have every listed feature equal to 0. Use it for
  data shapes and capabilities the project does not have, e.g. a single-objective
  problem forbids `supports_multi_objective`.
- `prefer`: scored and ordered only; it never removes a candidate.

Feature names and their `class` (`data`, `property`, `prerequisite`) come only
from `feature_catalog` in the two matrix files under `knowledge/botorch-tool/`.
Class rules:
- `require` may hold `data` or `property` features.
- `prefer` may hold `property` features only.
- `forbid` may hold any class, including `prerequisite` (a prerequisite is
  something a component needs from the pipeline, so forbidding one excludes
  components that would demand it).
- A `prerequisite` feature must never appear in `require` or `prefer`.

Hard requirements must be traceable to the problem definition. When the evidence
needed for a `require` or `forbid` entry is missing, stop and ask instead of
inventing it. Never copy placeholders such as `<feature_that_must_be_1>` or
`YYYY-MM-DD`. `require` and `forbid` must not both be empty for a role.

TEMPLATE:
{{ template }}

QUESTION DEFINITION:
{{ question }}

USER CONTEXT:
{{ context }}
