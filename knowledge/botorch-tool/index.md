# BoTorch component knowledge

## Current folder
- **Name**: `botorch-tool`
- **Path**: `knowledge/botorch-tool/` (relative to the Skill root)
- **Description**: BoTorch knowledge base for surrogate models and acquisition functions.

## Children
- acquisition-functions(./acquisition-functions/) - Acquisition function cards and feature matrix.
- surrogate-models(./surrogate-models/) - Surrogate model cards and feature matrix.

## How this folder is used
- Cards are explanations, not a schema. Feature names, classes, and availability
  come from the two `*_matrix.json` files; `scripts/list_features.py` prints them.
- Every matrix feature carries `class`: `data` (problem shape), `property`
  (component behaviour), or `prerequisite` (what the component needs from the
  pipeline).

## Reminder
- Read the child `index.md` files before entering a subfolder.
