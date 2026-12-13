# Resource inventory

> Historical migration record, not runtime material. Current rules live in
> `SKILL.md`, `knowledge/matching_rules.md`, and `references/`.

**Workspace and repository root:** `D:\SCHOOL\Bayesian Optimization Tutorial\LLM4BO\BO_on_Data_demo`  
**Source application:** `bo_knowledge_agent/`  
**Skill directory:** `bayesian-optimization-skill/`

The inventory was prepared before copying. The original source tree was copied
or read in place; no source file was moved, deleted, renamed, or edited.

| Original file/directory | Resource type and actual purpose | Copy? | Skill target |
|---|---|---:|---|
| `bo_knowledge_agent/memory-wiki/botorch-tool/` | Indexed BoTorch component knowledge, machine-readable matrices, per-component cards and selected experience ledgers | Yes, recursively | `knowledge/botorch-tool/` |
| `bo_knowledge_agent/memory-wiki/botorch-tool/surrogate-models/surrogate_model_matrix.json` | Catalog and feature vectors for 18 selectable surrogate entries (bundled copy is schema 3.0 with classed catalog) | Included above | `knowledge/botorch-tool/surrogate-models/surrogate_model_matrix.json` |
| `bo_knowledge_agent/memory-wiki/botorch-tool/surrogate-models/*/{model.md,experience_ledger.md}` | 20 surrogate method cards, use/avoid guidance, code patterns, and experience records | Included above | Matching paths under `knowledge/botorch-tool/surrogate-models/` |
| `bo_knowledge_agent/memory-wiki/botorch-tool/acquisition-functions/acquisition_function_matrix.json` | Catalog and feature vectors for 34 acquisition-policy entries; explicitly `policy_only` (bundled copy is schema 3.0) | Included above | `knowledge/botorch-tool/acquisition-functions/acquisition_function_matrix.json` |
| `bo_knowledge_agent/memory-wiki/botorch-tool/acquisition-functions/*/{model.md,meta.json,experience_ledger.md}` | 34 acquisition cards; only qNoisyExpectedImprovement has meta.json and experience_ledger.md (the ledger is an empty template) | Included above | Matching paths under `knowledge/botorch-tool/acquisition-functions/` |
| `bo_knowledge_agent/scripts/match_candidates.py` | Deterministic `must` filtering, nice-to-have scoring, and stable sorting; stdlib implementation | Yes; copied and path-adapted only | `scripts/match_components.py` |
| `bo_knowledge_agent/prompts/formulation_template.md` | Structure for `question_define.md` | Yes, byte-for-byte copy | `references/question_define_template.md` |
| `bo_knowledge_agent/prompts/profile_template.json` | App profile template; the bundled copy was rewritten for the three-bucket schema 3.0 | Adapted | `references/profile_template.json` |
| `bo_knowledge_agent/prompts/question_define.prompt.md` | Semantic-generation instructions for problem definition | Yes, byte-for-byte copy | `references/question_define.prompt.md` |
| `bo_knowledge_agent/prompts/profile.prompt.md` | Semantic-generation instructions for feature Profile | Yes, byte-for-byte copy | `references/profile.prompt.md` |
| `workspace/project/Quantum_Dot_Production/{question_define.md,profile.json,candidate.json}` | Existing project output example | Yes, byte-for-byte copies | `examples/example_project/` |
| `bo_knowledge_agent/tools/project_initialization.py` | App workflow including validation, copy, read, generation, state, matching, and output checks; imports `smolagents`, app prompt loader, and source scripts | No direct code copy; workflow preserved in docs | `workflows/project_initialization.md` |
| `bo_knowledge_agent/tools/prompt_loader.py` | Application-specific Jinja2 prompt resolver | No; depends on app `prompts/` and is unnecessary for Skill script execution | Workflow uses copied prompt text/templates |
| `bo_knowledge_agent/memory-wiki/index.md`, `memory-wiki/memory_wiki_skill.md` | App Memory Wiki navigation and maintainer instructions, not component knowledge or selection logic | No | Relevant component navigation was copied from `botorch-tool/` indexes |
| `bo_knowledge_agent/scripts/index_audit.py` | Index-maintenance audit, not a BO selector or project artifact validator | No | Not applicable |
| `bo_knowledge_agent/tools/knowledge_tools.py`, `model_adapter.py`, `task_router.py`, `workspace_tools.py` | App runtime-specific model, Agent, filesystem, and routing support | No | Skill has generic workflow guidance instead |
| `bo_knowledge_agent/prompts/system_instructions.md` | Global prompt for the existing application Agent | No; Agent-specific and not reusable BO domain knowledge | Not applicable |
| `bo_knowledge_agent/.env`, `.env.example` | Runtime configuration; `.env.example` contains credential-like configuration | No; credentials/configuration are not Skill assets | Not applicable |
| `bo_knowledge_agent/requirements.txt` | App dependencies (`smolagents`, dotenv, openpyxl, Jinja2, pytest) | No; matcher and validators in this Skill use Python standard library | Not applicable |
| `workspace/project/Quantum_Dot_Production/Data/` | User project source materials (Excel and mechanism notes) | No; project-specific raw data is not a reusable Skill resource | Not applicable |
| `workspace/project/Quantum_Dot_Production/AGENTS.md` | Existing project instruction file; observed empty | No; no reusable instructions to preserve | Not applicable |

## Findings and caveats

- Schema 3.0 (2026-12-03) changed the bundle: both `feature_catalog` objects now
  map each feature to `{class, description}`; the Profile uses
  `require`/`forbid`/`prefer`; the matcher reports `prerequisites` and
  `tie_group`; `references/profile_template.json` no longer carries
  `_available_features`, so descriptions have one source of truth.
- Three surrogate features were renamed because their `requires_` prefix wrongly
  suggested a prerequisite: `requires_task_feature` → `data_has_task_column`,
  `requires_fidelity_feature` → `data_has_fidelity_column`,
  `requires_preference_data` → `data_is_preference`. Profiles written before this
  change do not validate and must be regenerated.
- Schema 2 (2026-12-03) split the run contract into
  `references/config_template.json`, `references/results_template.json`, and
  `references/bo_parameters.md`, with `scripts/validate_config.py` as the
  standalone schema check.
- `scripts/run_bo.py` and `scripts/validate_results.py` were added for the
  config-driven runner. With torch 2.8.0+cpu and botorch 0.16.1 installed, one
  `propose` run and one 2-round `optimize` run against `examples/example_run/`
  produced results that pass validation; multi-objective, constrained, and
  multi-fidelity paths remain unsupported by the runner.

- The copied BoTorch component tree contains 20 surrogate `model.md` cards but
  the surrogate matrix has 18 entries. `HeteroskedasticGP` and `ModelList` have
  explanatory cards but are absent from the selector matrix. The matcher cannot
  return them.
- There are 34 acquisition cards and 34 acquisition matrix entries. The
  acquisition matrix says its scope is policy-only, so matches are not complete
  implementation bindings.
- Feature coverage annotations used to live in the Profile template; they are now
  computed by `scripts/list_features.py`, so they cannot go stale.
- The app profile prompt asked for non-empty arrays and features inferred from
  thin definitions. The bundled prompt now requires evidence and forbids
  guessing; the app copy is unchanged.
- The application initializer falls back to scanning all supported workspace
  files when sources are omitted, empty, or invalid (if any are found). This
  can include unrelated materials. The Skill requires disclosure and user
  confirmation before broad scanning.
- The copied example Profile and Candidate were migrated to schema 3.0 and are
  now a validating fixture (`tests/test_skill_scripts.py`).
- No standalone Candidate or result template existed in the application. This
  Skill adds validators based on the actual template, matrix catalogs, matcher,
  and run contract.
- The application initializer itself is not copied as an executable because
  it relies on `smolagents`, application modules, and prompt-loader paths. The
  actual fixed sequence is documented for use by a Coding Agent; the copied
  matcher and new validators are standalone scripts.
