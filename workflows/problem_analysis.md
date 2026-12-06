# Problem analysis workflow

## Inputs and evidence

Use user-provided files and explicit context. The source initializer accepts
Markdown, text, and Excel (`.md`, `.txt`, `.xlsx`); Excel should be read
sheet-by-sheet with sheet names and table layout retained. Preserve relevant
headings, units, labels, and source paths. Do not assume that historical
measurements, mechanism notes, or constraints are complete or mutually
consistent.

If using Python to extract `.xlsx` content, the existing application uses
`openpyxl`; install/use it only in the active environment when it is unavailable.

## Analysis steps

1. Inventory source files and identify which contain experimental data,
   mechanism/context, variable definitions, outputs, and existing BO artifacts.
2. Extract facts with file and, where possible, sheet/table/section traceability.
3. Identify the objective(s), direction, response units, decision variables,
   types, bounds, constraints, experiment cost/budget, observation noise, and
   data shape. Mark missing or ambiguous values explicitly.
4. Distinguish observed ranges from approved search bounds. Do not convert an
   empirical range into a hard bound or constraint without explicit evidence or
   user confirmation.
5. Fill the BO-readiness fields in `references/question_define_template.md`
   section 7. They supply the evidence for `require` and `forbid` entries: data
   shape and row count, dimension, batch size, whether noise values are known,
   and whether task, fidelity, or preference data exist.
6. Determine only supported matrix features. Feature names, classes, and
   availability come from the matrices (`scripts/list_features.py`), never from
   memory or from an older Profile.
7. Put genuinely required properties in `require` and properties the project
   rules out in `forbid`. Use `prefer` only for property features that would be
   nice but are not required. `require` and `forbid` must not both be empty.
8. Never invent a `require` or `forbid` entry to satisfy the template. If an
   essential property (objective, variable representation, noise regime,
   constraint presence, data shape) has no evidence, ask for clarification
   instead of guessing, and mark it unresolved in the definition.
9. Draft `question_define.md` following
   `references/question_define_template.md`. Retain source traceability and
   label unresolved information.
10. Produce `profile.json` using the exact nesting in
    `references/profile_template.json`.
11. Run `scripts/validate_profile.py`. Resolve validation errors before
    component matching.

## Stop conditions

Return `needs_user_input` (or ask directly if there is no structured workflow
runner) when an essential objective, variable representation, role feature, or
constraint cannot be established. Do not run the matcher on placeholder
requirements.
