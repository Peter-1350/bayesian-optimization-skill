# Procedure Template (Problem Formulation First)

Use this template to formalize a new optimization problem from raw mechanism/context input.

## 1. Scenario Header
- Scenario name:
- Date:
- Data source(s):
- Mechanism source:
- Selected profile (name only):

## 2. Problem Definition
- Problem type: `single-objective` / `multi-objective` / `constrained` / `robust`
- Objective direction: `minimize` / `maximize`
- Scientific goal (one sentence):

## 3. Decision Space
| Variable | Meaning | Type | Domain/Bounds | Unit | Required |
|---|---|---|---|---|---|
| x1 |  | continuous/categorical/integer |  |  | yes/no |

## 4. Objective Specification
- Primary target:
- Target unit/physical meaning:
- Secondary targets (if any):
- Success criterion:

## 5. Constraints (Natural Language)
- Process/mechanism constraints:
- Variable-level constraints (ratios, ordering, coupling):
- Safety/operability constraints:

## 6. Mathematical Constraint List (Standard Form)
- Define decision vector:
  - `x = [x1, x2, ..., xd]^T`
- Use inequality form:
  - `g_i(x) <= 0`

- Bounds
  - `g(x) = lower_j - xj <= 0`
  - `g(x) = xj - upper_j <= 0`

- Linear coupling (if any)
  - `g(x) = a1*x1 + a2*x2 + ... + ad*xd - b <= 0`

- Ratio / stoichiometric constraints (if any)
  - Write ratio constraints in equivalent inequality form with explicit constants.
  - Example: `x_se/(x_zn + x_cd) <= r_max` -> `x_se - r_max*(x_zn + x_cd) <= 0`

- Nonlinear feasibility constraints (if any)
  - Example: `g(x) = c - x_temp*x_time <= 0`

- Constraint typing (required)
  - Mark each constraint as `hard` (must satisfy) or `soft` (penalty/preference).

- Implementation note (optional)
  - State which constraints are optimizer-native (e.g., linear) and which require candidate filtering or penalty handling.

## 7. Uncertainty and Budget Assumptions
- Noise expectation:
  - Is any noise value known per point (`yes`/`no`), and where does it come from:
- Experiment/evaluation budget:
- Risk tolerance note:

## 8. BO Readiness
- Data table(s) and row count `n`:
- Decision-variable count `d`:
- Batch size per round `q`:
- Fidelity levels or columns (if any):
- Task-identity column for joint modelling (if any):
- Preference or pairwise-comparison data (if any):
- Structural output grid/tensor (if any):
- Exact CSV column names: decision variables `x_columns`, response `y_columns`,
  noise column (if known), constraint columns (if any)
- Target value that counts as success, or `none`
- Evidence gaps that block a hard `require`/`forbid` decision:
