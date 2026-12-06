# Existing project update workflow

1. Inspect the complete target project structure, relevant instructions, source
   files, and current `question_define.md`, `profile.json`, `candidate.json`, and
   any `config.json`/`results.json` pairs.
2. Ask which artifact and facts the user wants changed. Do not treat a question
   about an existing project as authorization to edit it.
3. Preserve a clear distinction between existing facts, new user-provided
   facts, and unresolved information. Never change archived `data/` sources.
4. Update only the authorized generated artifact. Do not overwrite
   hand-authored files or destroy project history.
5. If the Profile changes, rerun Profile validation, the deterministic matcher,
   Candidate validation, and any requested cross-file checks. Do not leave a
   Candidate that is stale relative to its Profile; Candidate metadata records
   the Profile `sha256`, so a stale file fails validation.
6. If a run config or its data changes, rerun the combo and revalidate the
   recorded results. Never edit a `results.json` to match a newer config.
7. Summarize changed files, validation results, and remaining uncertainties.
