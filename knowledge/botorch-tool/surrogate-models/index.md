# Surrogate model cards

## Current folder
- **Name**: `surrogate-models`
- **Path**: `knowledge/botorch-tool/surrogate-models/` (relative to the Skill root)
- **Description**: Surrogate model cards and the unified surrogate feature matrix.

## Matrix scope
- `surrogate_model_matrix.json` (schema 3.0) holds 18 selectable models. Two
  cards, `HeteroskedasticGP` and `ModelList`, exist for knowledge only and have no
  matrix entry, so the matcher can never return them.
- No surrogate feature has class `prerequisite`: what a surrogate needs is
  expressed as `data` (columns that must exist) or `property` (e.g. known-noise
  support).

## Children
- AdditiveMapSaasSingleTaskGP(./AdditiveMapSaasSingleTaskGP/) - MAP-SAAS additive sparse single-task GP surrogate.
- AffineDeterministicModel(./AffineDeterministicModel/) - Deterministic affine mapping model card.
- AffineFidelityCostModel(./AffineFidelityCostModel/) - Deterministic affine fidelity cost model card.
- ApproximateGPyTorchModel(./ApproximateGPyTorchModel/) - Approximate GP base wrapper model card.
- EnsembleMapSaasSingleTaskGP(./EnsembleMapSaasSingleTaskGP/) - Ensemble MAP-SAAS single-task GP surrogate.
- GenericDeterministicModel(./GenericDeterministicModel/) - Generic deterministic callable wrapper model card.
- HeteroskedasticGP(./HeteroskedasticGP/) - Version-guard heteroskedastic modeling route card.
- HigherOrderGP(./HigherOrderGP/) - Higher-order GP for tensor-structured outputs.
- KroneckerMultiTaskGP(./KroneckerMultiTaskGP/) - Kronecker-structured multitask GP model card.
- MixedSingleTaskGP(./MixedSingleTaskGP/) - Mixed-variable single-task GP surrogate.
- ModelList(./ModelList/) - Generic heterogeneous model container card.
- ModelListGP(./ModelListGP/) - Independent multi-output GP container card.
- MultiTaskGP(./MultiTaskGP/) - ICM-based multitask exact GP surrogate.
- PairwiseGP(./PairwiseGP/) - Pairwise preference GP model card.
- PosteriorMeanModel(./PosteriorMeanModel/) - Deterministic posterior-mean wrapper model.
- SaasFullyBayesianMultiTaskGP(./SaasFullyBayesianMultiTaskGP/) - Fully Bayesian SAAS multitask GP model.
- SaasFullyBayesianSingleTaskGP(./SaasFullyBayesianSingleTaskGP/) - Fully Bayesian SAAS single-task GP model.
- SingleTaskGP(./SingleTaskGP/) - Exact single-task GP baseline model.
- SingleTaskMultiFidelityGP(./SingleTaskMultiFidelityGP/) - Single-task multi-fidelity GP model.
- SingleTaskVariationalGP(./SingleTaskVariationalGP/) - Variational single-task GP model.
- surrogate_model_matrix.json(./surrogate_model_matrix.json) - Surrogate feature matrix for initial model filtering.

## Reminder
- Enter each model folder by reading its `model.md` first.
- `experience_ledger.md` files are mostly empty templates; do not present an
  empty ledger as evidence of validated performance.
