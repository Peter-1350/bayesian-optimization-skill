# Procedure Template (Problem Formulation First)

## 1. Scenario Header
- Scenario name: ZnCdSe/ZnSe/ZnCdS/ZnS quantum dot formulation optimization for narrow FWHM
- Date: 2026-04-23
- Data source(s): `Project/New_Project/Raw/量子点数据-20260310.xlsx` (sheet: `核心数据`), `Project/New_Project/Raw/mechanism_summary.txt`
- Mechanism source: `Project/New_Project/Raw/mechanism_summary.txt`
- Selected profile (name only): core-focused ZnCdSe synthesis with temperature-composition-time coupled optimization

## 2. Problem Definition
- Problem type: `constrained`
- Objective direction: `minimize`
- Scientific goal (one sentence): Minimize FWHM (Y2) by optimizing core-stage composition, temperature, and reaction time under physically feasible stoichiometric and process constraints derived from mechanism and historical data schema.

## 3. Decision Space
| Variable | Meaning                      | Type       | Domain/Bounds   | Unit | Required |
| -------- | ---------------------------- | ---------- | --------------- | ---- | -------- |
| X1       | Reaction temperature         | continuous | [240, 320]      | degC | yes      |
| X2       | CdAH theoretical dosage      | continuous | [0.0001, 0.003] | mol  | yes      |
| X3       | ZnAH theoretical dosage      | continuous | [0, 0.03]       | mol  | yes      |
| X4       | ZnO theoretical dosage       | continuous | [0, 0.03]       | mol  | yes      |
| X5       | OAc (OA) theoretical dosage  | continuous | [0.0022, 0.05]  | mol  | yes      |
| X6       | ODE theoretical dosage       | continuous | [0.02, 0.3]     | mol  | yes      |
| X7       | 2M TBP-Se theoretical dosage | continuous | [0.0001, 0.025] | mol  | yes      |
| X9       | Reaction time                | continuous | [0, 140]        | min  | yes      |

Note: Variable set follows raw table definition in `核心数据`: X1, X2, X3, X4, X5, X6, X7, X9 (X8 is not provided in this dataset schema).

## 4. Objective Specification
- Primary target: Y2 = FWHM
- Target unit/physical meaning: nm; lower value indicates narrower emission peak and better size/composition uniformity.
- Secondary targets (if any): Y1 = PL wavelength and Y3 = QY as monitoring metrics (not optimized directly in this formulation).
- Success criterion: Achieve lower predicted FWHM than current best feasible historical condition while satisfying all hard constraints.

## 5. Constraints
- Process/mechanism constraints:
  - **C1 (positivity):** X2 > 0, X7 > 0, X9 > 0; X3, X4 >= 0.
  - **C2 (bound constraints):** All Xi must remain within Section 3 bounds.
  - **C3 (metal precursor presence):** X2 + X3 + X4 > 0 to avoid invalid no-metal condition.
  - **C4 (Zn/Cd ratio):** If X2 > 0, enforce Zn/Cd = (X3 + X4) / X2 >= 1/12 (from empirical range statement: Zn:Cd greater than 1:12).
  - **C5 (Se-to-metal stoichiometry):** Enforce Se/(Zn+Cd) ratio near empirical chemistry target, implemented as
    r_min <= X7 / (X2 + X3 + X4) <= r_max,
    with default r_min = 0.05 and r_max = 1.20 for optimization safety; can be tightened after domain review.
  - **C6 (ligand-to-metal sufficiency):** Enforce OA/(Zn+Cd) = X5 / (X2 + X3 + X4) >= 2, consistent with empirical mechanism note.
  - **C7 (solvent floor):** X6 > 0.158415842 (empirical range note for ODE lower requirement).
  - **C8 (thermal-time feasibility):** Keep (X1, X9) in feasible process region: X1 in [240, 320], X9 in [0, 140], and exclude trivially ineffective corner by requiring X1 * X9 >= 2400 (soft-screened in candidate filtering if strict hard constraint is too restrictive).

## 6. Mathematical Constraint List (Standard Form)
Define decision vector:
x = [X1, X2, X3, X4, X5, X6, X7, X9]^T.

Use inequality form g_i(x) <= 0.

- **Bounds**
  - g1(x) = 240 - X1 <= 0
  - g2(x) = X1 - 320 <= 0
  - g3(x) = 0.0001 - X2 <= 0
  - g4(x) = X2 - 0.003 <= 0
  - g5(x) = 0 - X3 <= 0
  - g6(x) = X3 - 0.03 <= 0
  - g7(x) = 0 - X4 <= 0
  - g8(x) = X4 - 0.03 <= 0
  - g9(x) = 0.0022 - X5 <= 0
  - g10(x) = X5 - 0.05 <= 0
  - g11(x) = 0.02 - X6 <= 0
  - g12(x) = X6 - 0.3 <= 0
  - g13(x) = 0.0001 - X7 <= 0
  - g14(x) = X7 - 0.025 <= 0
  - g15(x) = 0 - X9 <= 0
  - g16(x) = X9 - 140 <= 0

- **Composition and stoichiometry**
  - g17(x) = -(X2 + X3 + X4) <= 0  (metal precursor presence; in practice use X2 + X3 + X4 >= eps)
  - g18(x) = X2 - 12 * (X3 + X4) <= 0  (Zn/Cd >= 1/12)
  - g19(x) = 0.05 * (X2 + X3 + X4) - X7 <= 0  (Se/(Zn+Cd) lower bound)
  - g20(x) = X7 - 1.20 * (X2 + X3 + X4) <= 0  (Se/(Zn+Cd) upper bound)
  - g21(x) = 2 * (X2 + X3 + X4) - X5 <= 0  (OA/(Zn+Cd) >= 2)

- **Process feasibility**
  - g22(x) = 0.158415842 - X6 <= 0  (ODE floor)
  - g23(x) = 2400 - X1 * X9 <= 0  (thermal-time feasibility; can be treated as soft constraint if needed)

## 7. Uncertainty and Budget Assumptions
- Noise expectation: Moderate experimental noise from dosing precision, thermal fluctuation, and spectroscopic measurement repeatability; heteroscedastic noise is possible near boundary recipes.
- Risk tolerance note: Use conservative feasible-region filtering (hard constraints C1-C7 mandatory; C8 can be treated as soft penalty) to avoid recommending high-risk recipes that violate stoichiometric logic.
