# Component selection workflow

1. Read `knowledge/matching_rules.md` and, when you need the exact vocabulary,
   run `python scripts/list_features.py --role surrogate` and
   `--role acquisition` (name, `class`, coverage, description).
2. Validate the project Profile:

   ```text
   python scripts/validate_profile.py --profile "<project>/profile.json"
   ```

3. Run the existing deterministic algorithm (the copied script defaults to the
   matrices in this Skill and refuses a Profile that fails validation):

   ```text
   python scripts/match_components.py --profile "<project>/profile.json" --output "<project>/candidate.json"
   ```

4. Validate the generated results against both matrices and the input Profile:

   ```text
   python scripts/validate_candidate.py --candidate "<project>/candidate.json" --profile "<project>/profile.json"
   ```

5. Explain the result using the three buckets and the `tie_group`: `require` is
   the hard filter, `forbid` the hard exclusion, `prefer` only the ordering, and
   equal `score` means an unresolved tie, not a ranking. Report all shortlisted
   names/counts and each match's `prerequisites`.
6. Inspect the relevant `model.md` cards for the combos you intend to run.
   Identify missing binding details, compatibility checks, and version
   assumptions before configuring a run.

Do not manually edit the matcher output or substitute an LLM-generated ranking.
If there are no matches or a script exits unsuccessfully, report that result
and ask which supported requirements can be reconsidered. Do not relax
requirements automatically, and do not turn a `forbid` entry into a `prefer`
entry to make a favourite component survive.
