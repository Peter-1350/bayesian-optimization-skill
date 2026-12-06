# Project initialization workflow

The current application workflow in
`bo_knowledge_agent/tools/project_initialization.py` is the source for this
sequence. It validates inputs, creates the project, archives and reads source
materials, generates and validates the formulation and Profile, calls the
existing matcher, validates outputs, and records state/logs. Its implementation
is coupled to the application model and prompt loader and is not included as a
standalone Skill command.

## Safe sequence

1. Confirm the user's target workspace and project name. If either is unclear,
   ask rather than selecting a directory implicitly. The application currently
   allows a date-based project name when omitted.
2. Inspect the workspace and any existing `workspace/project/<name>/` before
   writing. Do not treat files under `workspace/project/` as source inputs.
   The application accepts `.md`, `.txt`, and `.xlsx` source materials.
3. Confirm the exact source file list. The current application scans every
   supported file under the workspace when the list is omitted or empty, and
   can fall back to that scan after an invalid list. Because this may archive
   unrelated files, disclose the scan and obtain user confirmation before
   reproducing that behavior.
4. Validate that each source exists, resolves inside the configured workspace,
   is not under its `project/` directory, and has an accepted extension.
   Resolve symlinks before the containment check.
5. Refuse an existing project unless its initialization state proves it was
   created by the workflow. Preserve manually modified generated files and
   source copies; do not overwrite them silently.
6. Create the project root with `data/`, `log/`, and a concise `AGENTS.md`.
   Include purpose, directory roles, and the rule that archived originals in
   `data/` need explicit authorization before modification.
7. Copy source files into `data/` while preserving relative paths. Never move,
   delete, or edit the original workspace sources. Record source paths and
   hashes so an incomplete run can be continued safely.
8. Read Markdown/text while retaining structure. Read Excel by sheet, name each
   sheet, and preserve non-empty rows as tables where feasible. Report any
   truncation explicitly.
9. Generate `question_define.md` using
   `references/question_define.prompt.md` and
   `references/question_define_template.md`. The application supplies the
   configured Execution Model; a standalone Coding Agent may perform this
   semantic generation itself. Use only supported source/context facts.
10. Generate `profile.json` using `references/profile.prompt.md` and
    `references/profile_template.json`. Each role has `require`, `forbid`, and
    `prefer`; feature names and classes come from the matrices. Parse JSON,
    finalize metadata, and run `scripts/validate_profile.py`.
11. If essential information remains unresolved, stop with `needs_user_input`;
    preserve state and ask focused questions. Resume only when the subsequent
    user message clearly supplies clarifications for this pending project.
12. Run the matcher and Candidate validator as described in
    `workflows/component_selection.md`. Candidate validation compares recorded
    hashes, so an interrupted or stale run is detectable after a move.
13. Confirm that `question_define.md`, `profile.json`, and `candidate.json` are in
    the project root and valid. Record the outcome and failure stage in
    `log/initialization.log` when maintaining the application's convention: one
    line per attempt with timestamp, stage, status, and error text, plus the
    source hashes already recorded in `.initialization_state.json`
    (`{"project": ..., "sources": [{"path": ..., "sha256": ...}],
    "stage": ..., "status": ...}`).

## Status reporting

Return `completed` only after all three output files exist and Candidate
validation succeeds. Use `needs_user_input` when required facts are missing.
Use `failed` for validation, model, filesystem, or script errors; report the
stage and do not retry an operation with side effects automatically.
