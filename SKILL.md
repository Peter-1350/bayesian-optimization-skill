---
name: bayesian-optimization-skill
description: Formulate Bayesian optimization problems from offline data, screen BoTorch surrogate and acquisition candidates with deterministic feature matrices, and run screened combos through one fixed config-driven runner. Use when a user needs a BO problem defined, a model/acquisition shortlist, project artifacts initialized or updated, or a reproducible BO run recorded in a strict result format. Do not use it to design new experiments or to present a screened pipeline as already validated.
compatibility: Python 3.10+ for the stdlib scripts; the runner additionally needs torch and botorch (tested with Python 3.10.19, torch 2.8.0+cpu, botorch 0.16.1).
---

# Bayesian Optimization Skill

## Purpose and scope

Use this Skill for BO problem formulation, knowledge retrieval, initial
surrogate/acquisition screening, project initialization or update, and running a
screened combo as one reproducible, validated run.

It does not run wet-lab or production experiments, does not change a user's
experimental design without explicit authorization, and does not claim that a
screening result is a validated optimization pipeline. A `candidate` or `results`
file is evidence of one deterministic step, never proof of scientific validity.

## Identify the task

Classify the request from its intent; do not treat a mere mention of BO or
initialization as a request to create or change files.

| Task | Read and follow |
|---|---|
| Knowledge Retrieval | `knowledge/index.md`; then the nearest nested `index.md` and relevant component cards |
| Problem Analysis | `workflows/problem_analysis.md`, `references/question_define_template.md`, `references/profile_template.json` |
| Component Selection | `workflows/component_selection.md`, `knowledge/matching_rules.md`, matrices, and `scripts/` |
| Combo Config | `workflows/combo_config.md`, `references/config_template.json`, `references/bo_parameters.md` |
| Combo Run | `workflows/combo_run.md`, `references/run_contract.md`, `references/results_template.json`, then `scripts/run_bo.py` or a generated script, plus `scripts/validate_results.py` |
| Project Initialization | `workflows/project_initialization.md`, then problem analysis, component selection, and output validation workflows |
| Project Update | `workflows/project_update.md`, plus the workflows for the requested artifact |

## Core principles

- Treat source documents, matrices, templates, and Python behavior as evidence.
  Distinguish documented facts, deterministic script output, and your own
  clearly labeled inferences.
- Never invent component properties, problem inputs, bounds, objectives, units,
  constraints, or API behavior. Ask for missing information or mark it unresolved.
- Follow `knowledge/matching_rules.md` and run the deterministic matcher. Do not
  substitute subjective ranking for its output.
- Feature `class` decides where a feature may appear: `data` and `property` in
  `require`, `property` only in `prefer`, any class in `forbid`. A
  `prerequisite` feature describes what a component demands from the pipeline
  and must never be listed as a project requirement.
- Initial matches are screening results, not a bound or validated pipeline. Check
  each shortlisted component's card and its `prerequisites` before choosing a combo.
- Before touching an existing project, inspect its directory and files. Preserve
  user data, do not overwrite existing outputs without authorization, and do not
  change project structure implicitly.
- Archive source materials by copying only when initialization is requested.
  Never move or delete originals.
- Do not load the entire knowledge base for a narrow question. Follow indexes
  and retrieve only relevant cards.
- If sources conflict or a rule is unclear, surface the conflict; do not decide
  which source is correct without evidence.

## Knowledge navigation

Start with `knowledge/index.md`. Follow the copied `knowledge/botorch-tool/index.md`
and the relevant surrogate/acquisition sub-index before reading component cards.
Feature names, their `class`, and their availability come from the matrices only;
`python scripts/list_features.py --role <surrogate|acquisition>` prints the
current vocabulary with class and coverage. Read `knowledge/matching_rules.md`
before preparing a Profile.

## Workflows

- Initialization: `workflows/project_initialization.md`
- Problem formulation: `workflows/problem_analysis.md`
- Deterministic matching: `workflows/component_selection.md`
- Combo configuration: `workflows/combo_config.md`
- Combo execution: `workflows/combo_run.md`
- Artifact checks: `workflows/output_validation.md`
- Existing project changes: `workflows/project_update.md`

Workflows define the safe sequence, stop conditions, and relevant script calls.
The application initializer that inspired this Skill is not bundled as an
executable; perform its file steps yourself in the order the workflow states,
and use the included scripts for every deterministic step.

## Script usage

Run scripts from this Skill directory with Python 3.10 or later. The matcher and
validators use only Python's standard library and default to the copied matrices
beneath `knowledge/botorch-tool/`. The runner needs `torch` and `botorch`;
reading `.xlsx` source materials with Python requires `openpyxl`.

1. Print the current feature vocabulary:
   `python scripts/list_features.py --role surrogate`
2. Validate the generated Profile:
   `python scripts/validate_profile.py --profile <project>/profile.json`
3. Run deterministic matching:
   `python scripts/match_components.py --profile <project>/profile.json --output <project>/candidate.json`
4. Validate the Candidate against that Profile and those matrices:
   `python scripts/validate_candidate.py --candidate <project>/candidate.json --profile <project>/profile.json`
5. Validate a run config (schema only, no torch):
   `python scripts/validate_config.py --config <project>/runs/<combo_id>/config.json`
6. Check the runner can honour that config:
   `python scripts/run_bo.py --config <project>/runs/<combo_id>/config.json --dry-run`
7. Run one combo (mode comes from `run.mode` in the config):
   `python scripts/run_bo.py --config <project>/runs/<combo_id>/config.json`
8. Validate the recorded result:
   `python scripts/validate_results.py --results <project>/runs/<combo_id>/results.json`

Use shell-appropriate quoting for paths with spaces. The matcher refuses a
Profile that fails validation and exits non-zero. Do not claim a script
succeeded unless its exit status is zero. On failure, report the script,
arguments, and error; do not manually construct or silently replace Profile,
Candidate, or result files.

## Output responsibilities

- `question_define.md`: source-traceable structured statement of the problem.
- `profile.json`: matrix-vocabulary features in three buckets per role —
  `require` (must be 1), `forbid` (must be 0), `prefer` (scored only).
- `candidate.json`: deterministic screening output plus each match's
  `prerequisites` and score `tie_group`. Its structure is defined by
  `scripts/match_components.py` and documented in `references/output_format.md`.
- `runs/<combo_id>/config.json`: one file per combo, filled from
  `references/config_template.json`; every parameter's source is listed in
  `references/bo_parameters.md`. Combos must not share a config file.
- `runs/<combo_id>/results.json`: one file per combo, filled from
  `references/results_template.json`; written by the runner or by the generated
  script, never hand-edited, and enforced by `scripts/validate_results.py`.

Do not treat examples as authoritative schemas when they conflict with the
current templates, matrices, or scripts.

## Completion criteria

- Knowledge answer: provide relevant card paths and separate documented facts
  from caveats or inference.
- Problem analysis: `question_define.md` and Profile are complete, validated,
  traceable to sources, and unresolved essentials are reported.
- Component selection: matcher ran successfully and the Candidate passed
  validation; explain that results are policy screening, not an executable BO
  pipeline.
- Combo run: the config passed both validators, the run recorded a `results.json`
  with a true status, and `validate_results.py` exited zero; state the mode, the
  execution kind (`runner` or `script`), and which evaluator supplied observations.
- Initialization: requested project folders and artifacts exist, sources were
  copied without alteration, scripts passed, and any unresolved input or
  failure is reported accurately.
