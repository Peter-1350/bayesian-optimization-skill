# Acquisition function cards

## Current folder
- **Name**: `acquisition-functions`
- **Path**: `knowledge/botorch-tool/acquisition-functions/` (relative to the Skill root)
- **Description**: Acquisition function cards and the unified acquisition feature matrix.

## Matrix scope
- `acquisition_function_matrix.json` (schema 3.0) has `selection_scope:
  policy_only`: it holds 34 acquisition policies, not base classes, helpers,
  objectives, transforms, utilities, or factories.
- Eight features have class `prerequisite`: they name what a policy needs from the
  pipeline (`requires_sampler`, `requires_best_f`, `requires_baseline_points`,
  `requires_ref_point`, `requires_known_noise`, `requires_constraints`,
  `requires_fidelity_features`, `requires_objective_or_pt`). The matcher reports
  them per match; the Profile may only `forbid` them, never `require`/`prefer`.
- `requires_objective_or_pt` is satisfied by no entry; requiring it always yields
  zero candidates and the validator rejects it.

## Children
- acquisition_function_matrix.json(./acquisition_function_matrix.json) - Acquisition feature matrix for initial screening.
- AnalyticExpectedUtilityOfBestOption(./AnalyticExpectedUtilityOfBestOption/) - Analytic EUBO (preference BO).
- ConstrainedExpectedImprovement(./ConstrainedExpectedImprovement/) - Analytic constrained EI.
- ExpectedImprovement(./ExpectedImprovement/) - Analytic EI (q=1).
- LogExpectedImprovement(./LogExpectedImprovement/) - Analytic log EI (q=1).
- LogNoisyExpectedImprovement(./LogNoisyExpectedImprovement/) - Analytic log NEI via fantasies (q=1).
- NoisyExpectedImprovement(./NoisyExpectedImprovement/) - Analytic NEI via fantasies (q=1).
- PairwiseBayesianActiveLearningByDisagreement(./PairwiseBayesianActiveLearningByDisagreement/) - Pairwise BALD.
- PairwiseMCPosteriorVariance(./PairwiseMCPosteriorVariance/) - Pairwise MC posterior variance.
- PosteriorMean(./PosteriorMean/) - Analytic posterior mean (q=1).
- PosteriorStandardDeviation(./PosteriorStandardDeviation/) - Analytic posterior std (q=1).
- ProbabilityOfImprovement(./ProbabilityOfImprovement/) - Analytic PI (q=1).
- qAnalyticProbabilityOfImprovement(./qAnalyticProbabilityOfImprovement/) - Analytic q-PI.
- qBayesianActiveLearningByDisagreement(./qBayesianActiveLearningByDisagreement/) - Batch BALD.
- qExpectedHypervolumeImprovement(./qExpectedHypervolumeImprovement/) - Multi-objective qEHVI.
- qExpectedImprovement(./qExpectedImprovement/) - MC-based q-EI.
- qExpectedUtilityOfBestOption(./qExpectedUtilityOfBestOption/) - MC-based qEUBO.
- qKnowledgeGradient(./qKnowledgeGradient/) - Batch KG (one-shot).
- qLogExpectedImprovement(./qLogExpectedImprovement/) - MC-based q-log-EI.
- qLogNoisyExpectedImprovement(./qLogNoisyExpectedImprovement/) - MC-based q-log-NEI.
- qLowerBoundMaxValueEntropy(./qLowerBoundMaxValueEntropy/) - q-GIBBON (lower bound MES).
- qLowerConfidenceBound(./qLowerConfidenceBound/) - MC-based q-LCB.
- qMaxValueEntropy(./qMaxValueEntropy/) - MC-based q-MES.
- qMultiFidelityKnowledgeGradient(./qMultiFidelityKnowledgeGradient/) - Multi-fidelity q-KG.
- qMultiFidelityLowerBoundMaxValueEntropy(./qMultiFidelityLowerBoundMaxValueEntropy/) - Multi-fidelity q-GIBBON.
- qMultiFidelityMaxValueEntropy(./qMultiFidelityMaxValueEntropy/) - Multi-fidelity q-MES.
- qMultiStepLookahead(./qMultiStepLookahead/) - Multi-step lookahead.
- qNegIntegratedPosteriorVariance(./qNegIntegratedPosteriorVariance/) - Integrated negative posterior variance.
- qNoisyExpectedHypervolumeImprovement(./qNoisyExpectedHypervolumeImprovement/) - Multi-objective qNEHVI.
- qNoisyExpectedImprovement(./qNoisyExpectedImprovement/) - MC-based q-NEI.
- qPosteriorStandardDeviation(./qPosteriorStandardDeviation/) - MC-based q-posterior-std.
- qProbabilityOfImprovement(./qProbabilityOfImprovement/) - MC-based q-PI.
- qSimpleRegret(./qSimpleRegret/) - MC-based q-simple-regret.
- qUpperConfidenceBound(./qUpperConfidenceBound/) - MC-based q-UCB.
- UpperConfidenceBound(./UpperConfidenceBound/) - Analytic UCB (q=1).

## Reminder
- Enter each function folder by reading its `model.md` first.
