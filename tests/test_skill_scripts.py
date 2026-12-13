import json
import subprocess
import sys
from pathlib import Path

from scripts.list_features import list_features
from scripts.match_components import match_candidates
from scripts.run_bo import runner_support_errors
from scripts.validate_candidate import validate_candidate
from scripts.validate_config import validate_config
from scripts.validate_profile import validate_profile
from scripts.validate_results import validate_results


SKILL_ROOT = Path(__file__).resolve().parents[1]
MATRICES = {
    "surrogate": SKILL_ROOT
    / "knowledge"
    / "botorch-tool"
    / "surrogate-models"
    / "surrogate_model_matrix.json",
    "acquisition": SKILL_ROOT
    / "knowledge"
    / "botorch-tool"
    / "acquisition-functions"
    / "acquisition_function_matrix.json",
}


def _profile():
    return {
        "profile_meta": {
            "schema_version": "3.0",
            "name": "test-profile",
            "generated_from": "question_define.md",
            "generated_at": "2026-12-03",
        },
        "surrogate": {
            "require": ["input_continuous"],
            "forbid": ["output_structured"],
            "prefer": ["supports_inferred_noise"],
        },
        "acquisition": {
            "require": ["supports_noisy_observations"],
            "forbid": ["supports_multi_objective"],
            "prefer": ["is_mc"],
        },
    }


def _config():
    return {
        "schema_version": 2,
        "run": {
            "combo_id": "SingleTaskGP__qLogExpectedImprovement",
            "mode": "propose",
            "seed": 0,
            "seed_policy": "single",
            "derived_from": {
                "candidate": "candidate.json",
                "candidate_sha256": None,
                "surrogate": "SingleTaskGP",
                "acquisition": "qLogExpectedImprovement",
            },
            "environment": {"python": "3.10.19", "torch": None, "botorch": None},
        },
        "data": {
            "path": "data.csv",
            "format": "csv",
            "x_columns": ["x1", "x2"],
            "x_types": {"x1": "continuous", "x2": "continuous"},
            "categorical_values": None,
            "y_columns": ["y"],
            "y_direction": ["maximize"],
            "constraint_columns": [],
            "constraint_sense": [],
            "constraint_bounds": [],
            "noise": {"mode": "inferred", "column": None, "value": None},
            "fidelity_column": None,
            "task_column": None,
            "n_initial": 4,
        },
        "bounds": [[0.0, 1.0], [0.0, 1.0]],
        "normalize": {"inputs": False, "outcomes": False},
        "objective": {"ref_point": None, "target": None},
        "budget": {
            "iterations": 1,
            "batch_size": 1,
            "max_evaluations": None,
            "stop_on_target": True,
            "max_wall_time_s": None,
        },
        "model": {
            "name": "SingleTaskGP",
            "kernel": None,
            "likelihood": None,
            "fit": {"method": "mll", "num_restarts": 1, "max_iter": 50},
        },
        "acquisition": {
            "name": "qLogExpectedImprovement",
            "kwargs": {},
            "prerequisites": {
                "sampler": True,
                "best_f": "observed_best",
                "baseline": None,
                "ref_point": None,
                "constraint_models": None,
                "fidelity_target": None,
            },
        },
        "sampler": {"name": "SobolQMCNormalSampler", "num_samples": 128},
        "optimizer": {
            "method": "lbfgs",
            "num_restarts": 5,
            "raw_samples": 64,
            "options": {"maxiter": 200},
            "timeout_s": None,
        },
        "execution": {"evaluator": None, "failure_policy": "stop", "output_dir": None},
        "reporting": {"suite_id": None, "metrics": ["best_so_far"], "oracle": None},
    }


def _results():
    return {
        "run_meta": {
            "schema_version": 2,
            "combo_id": "SingleTaskGP__qLogExpectedImprovement",
            "generated_at": "2026-12-03",
            "mode": "propose",
            "status": "completed",
            "error": None,
            "wall_time_s": 0.5,
            "seed": 0,
            "config": {"path": "config.json", "sha256": "0" * 64, "effective": _config()},
            "env": {"python": "3.10.19", "torch": "2.8.0+cpu", "botorch": "0.16.1"},
            "execution": {"kind": "runner", "entrypoint": "scripts/run_bo.py", "script_sha256": "1" * 64},
        },
        "data": {"path": "data.csv", "n_initial": 4, "x_columns": ["x1", "x2"], "y_columns": ["y"]},
        "initial": {"n": 4, "best_so_far": 0.9},
        "iterations": [
            {
                "iteration": 1,
                "proposals": [[0.1, 0.2]],
                "observations": [None],
                "best_so_far": 0.9,
                "wall_time_s": 0.4,
            }
        ],
        "final": {
            "best_so_far": 0.9,
            "best_iteration": 0,
            "best_x": [0.3, 0.4],
            "recommended": [0.1, 0.2],
            "n_observations": 4,
            "n_proposed": 1,
            "stopped_reason": None,
        },
        "metrics": {
            "best_so_far": 0.9,
            "best_iteration": 0,
            "evaluations": 0,
            "target": None,
            "target_reached": None,
            "time_to_target": None,
        },
    }


def test_matrices_store_feature_class_and_safe_names():
    for role, path in MATRICES.items():
        matrix = json.loads(path.read_text(encoding="utf-8"))
        assert matrix["schema_version"] == "3.0"
        catalog = matrix["feature_catalog"]
        entries = matrix["models"] if role == "surrogate" else matrix["functions"]
        for name, meta in catalog.items():
            assert meta["class"] in {"data", "property", "prerequisite"}, name
            assert meta["description"].strip(), name
            if name.startswith("requires_"):
                assert meta["class"] == "prerequisite", f"{name} keeps the requires_ prefix"
        for entry in entries:
            assert set(entry["feature_vector"]) == set(catalog), entry["name"]
        assert {feature for feature, _, _, _, _ in list_features(role)} == set(catalog)


def test_profile_validation_uses_classes_and_matrix_vocabulary():
    assert validate_profile(_profile()) == []

    unknown = _profile()
    unknown["surrogate"]["require"] = ["not_a_matrix_feature"]
    assert any("unknown features" in error for error in validate_profile(unknown))

    prerequisite_in_require = _profile()
    prerequisite_in_require["acquisition"]["require"] = ["requires_sampler"]
    assert any("only accepts" in error for error in validate_profile(prerequisite_in_require))

    data_in_prefer = _profile()
    data_in_prefer["surrogate"]["prefer"] = ["output_independent"]
    assert any("only accepts" in error for error in validate_profile(data_in_prefer))

    empty_filter = _profile()
    empty_filter["surrogate"]["require"] = []
    empty_filter["surrogate"]["forbid"] = []
    assert any("at least one require or forbid" in error for error in validate_profile(empty_filter))

    unsatisfiable = _profile()
    unsatisfiable["acquisition"]["require"] = ["requires_objective_or_pt"]
    assert any("unsatisfiable" in error for error in validate_profile(unsatisfiable))


def test_three_buckets_reject_overlap_and_unknown_keys():
    profile = _profile()
    profile["surrogate"]["forbid"] = ["input_continuous"]
    assert any("both require and forbid" in error for error in validate_profile(profile))

    profile = _profile()
    profile["surrogate"]["nice_to_have"] = []
    assert any("unexpected keys" in error for error in validate_profile(profile))


def test_forbid_filters_multi_objective_and_prerequisites_are_reported(tmp_path):
    profile = _profile()
    profile_path = tmp_path / "profile.json"
    profile_path.write_text(json.dumps(profile), encoding="utf-8")
    candidate_path = tmp_path / "candidate.json"
    match_candidates(profile_path, candidate_path)
    candidate = json.loads(candidate_path.read_text(encoding="utf-8"))

    names = [match["name"] for match in candidate["acquisition"]["matches"]]
    assert names and "qNoisyExpectedHypervolumeImprovement" not in names
    assert all(
        "requires_ref_point" not in match["prerequisites"]
        for match in candidate["acquisition"]["matches"]
    )
    assert all(match["tie_group"] >= 0 for match in candidate["acquisition"]["matches"])
    assert validate_candidate(candidate, profile, profile_path) == []


def test_candidate_survives_a_move_and_rejects_tampering(tmp_path):
    profile_path = tmp_path / "profile.json"
    profile_path.write_text(json.dumps(_profile()), encoding="utf-8")
    candidate_path = tmp_path / "candidate.json"
    match_candidates(profile_path, candidate_path)
    moved = tmp_path / "moved"
    moved.mkdir()
    moved_profile = moved / "profile.json"
    moved_profile.write_bytes(profile_path.read_bytes())
    moved_candidate = moved / "candidate.json"
    moved_candidate.write_bytes(candidate_path.read_bytes())
    candidate = json.loads(moved_candidate.read_text(encoding="utf-8"))
    assert validate_candidate(candidate, _profile(), moved_profile) == []

    candidate["surrogate"]["match_count"] += 1
    assert any(
        "deterministic matcher output" in error
        for error in validate_candidate(candidate, _profile(), moved_profile)
    )


def test_matcher_refuses_an_invalid_profile(tmp_path):
    broken = _profile()
    broken["surrogate"]["require"] = ["requires_sampler"]
    profile_path = tmp_path / "profile.json"
    profile_path.write_text(json.dumps(broken), encoding="utf-8")
    try:
        match_candidates(profile_path, tmp_path / "candidate.json")
    except ValueError as exc:
        assert "refusing to match" in str(exc)
    else:
        raise AssertionError("matcher accepted an invalid profile")


def test_example_project_is_a_current_fixture():
    example = SKILL_ROOT / "examples" / "example_project"
    profile = json.loads((example / "profile.json").read_text(encoding="utf-8"))
    candidate = json.loads((example / "candidate.json").read_text(encoding="utf-8"))
    assert validate_profile(profile) == []
    assert validate_candidate(candidate, profile, example / "profile.json") == []


def test_templates_and_validators_agree_on_shape():
    config_template = json.loads(
        (SKILL_ROOT / "references" / "config_template.json").read_text(encoding="utf-8")
    )
    assert set(config_template) == {
        "schema_version",
        "run",
        "data",
        "bounds",
        "normalize",
        "objective",
        "budget",
        "model",
        "acquisition",
        "sampler",
        "optimizer",
        "execution",
        "reporting",
    }
    results_template = json.loads(
        (SKILL_ROOT / "references" / "results_template.json").read_text(encoding="utf-8")
    )
    assert set(results_template) == {"run_meta", "data", "initial", "iterations", "final", "metrics"}


def test_config_schema_rules():
    assert validate_config(_config()) == []

    bad_model = _config()
    bad_model["model"]["name"] = "NotAModel"
    assert any("model.name" in error for error in validate_config(bad_model))

    missing_prerequisite = _config()
    missing_prerequisite["acquisition"]["prerequisites"]["best_f"] = None
    assert any("requires_best_f" in error for error in validate_config(missing_prerequisite))

    noisy_variant = _config()
    noisy_variant["acquisition"].update(
        {
            "name": "qLogNoisyExpectedImprovement",
            "prerequisites": {
                "sampler": True,
                "best_f": None,
                "baseline": None,
                "ref_point": None,
                "constraint_models": None,
                "fidelity_target": None,
            },
        }
    )
    noisy_variant["run"]["derived_from"]["acquisition"] = "qLogNoisyExpectedImprovement"
    assert any("requires_baseline_points" in error for error in validate_config(noisy_variant))

    known_noise = _config()
    known_noise["acquisition"].update(
        {
            "name": "NoisyExpectedImprovement",
            "prerequisites": {
                "sampler": False,
                "best_f": None,
                "baseline": None,
                "ref_point": None,
                "constraint_models": None,
                "fidelity_target": None,
            },
        }
    )
    known_noise["run"]["derived_from"]["acquisition"] = "NoisyExpectedImprovement"
    assert any("known noise" in error for error in validate_config(known_noise))

    optimize_without_evaluator = _config()
    optimize_without_evaluator["run"]["mode"] = "optimize"
    assert any("execution.evaluator" in error for error in validate_config(optimize_without_evaluator))

    proposal_with_evaluator = _config()
    proposal_with_evaluator["execution"]["evaluator"] = "black_box.py:score"
    assert any("must not set" in error for error in validate_config(proposal_with_evaluator))

    outcome_normalization = _config()
    outcome_normalization["normalize"]["outcomes"] = True
    assert any("normalize.outcomes" in error for error in validate_config(outcome_normalization))

    multi_round_propose = _config()
    multi_round_propose["budget"]["iterations"] = 2
    assert any("propose mode" in error for error in validate_config(multi_round_propose))

    categorical = _config()
    categorical["data"]["x_types"]["x2"] = "categorical"
    assert any("categorical_values" in error for error in validate_config(categorical))


def test_runner_support_rejections_are_explicit():
    assert runner_support_errors(_config()) == []

    kernel_override = _config()
    kernel_override["model"]["kernel"] = {
        "family": "matern",
        "ard": True,
        "nu": 2.5,
        "lengthscale_prior": None,
        "outputscale_prior": None,
    }
    assert any("model.kernel" in error for error in runner_support_errors(kernel_override))

    integer_inputs = _config()
    integer_inputs["data"]["x_types"]["x2"] = "integer"
    assert any("continuous inputs" in error for error in runner_support_errors(integer_inputs))

    constraints = _config()
    constraints["data"]["constraint_columns"] = ["c1"]
    constraints["data"]["constraint_sense"] = ["<="]
    constraints["data"]["constraint_bounds"] = [0.5]
    assert any("constraints" in error for error in runner_support_errors(constraints))


def test_results_schema_rules():
    assert validate_results(_results()) == []

    propose_with_values = _results()
    propose_with_values["iterations"][0]["observations"] = [1.0]
    assert validate_results(propose_with_values) != []

    wrong_best = _results()
    wrong_best["iterations"][0]["best_so_far"] = 5.0
    assert any("trajectory" in error for error in validate_results(wrong_best))

    failed_without_error = _results()
    failed_without_error["run_meta"]["status"] = "failed"
    assert any("must record run_meta.error" in error for error in validate_results(failed_without_error))

    duplicated_data = _results()
    duplicated_data["data"]["x_columns"] = ["x1"]
    assert any("disagrees with run_meta.config.effective" in error for error in validate_results(duplicated_data))

    bad_effective = _results()
    bad_effective["run_meta"]["config"]["effective"]["run"]["seed"] = 7
    assert validate_results(bad_effective) != []

    metrics_mismatch = _results()
    metrics_mismatch["metrics"]["evaluations"] = 3
    assert any("metrics.evaluations" in error for error in validate_results(metrics_mismatch))


def test_failed_run_is_recorded_and_valid():
    failed = _results()
    failed["run_meta"].update({"status": "failed", "error": "ModuleNotFoundError: botorch"})
    failed["initial"] = None
    failed["iterations"] = []
    failed["final"] = None
    failed["metrics"] = None
    assert validate_results(failed) == []

    unexplained = _results()
    unexplained["initial"] = None
    assert validate_results(unexplained) != []


def test_example_run_fixture_is_current():
    example = SKILL_ROOT / "examples" / "example_run"
    config = json.loads((example / "config.json").read_text(encoding="utf-8"))
    results = json.loads((example / "results.json").read_text(encoding="utf-8"))
    assert validate_config(config) == []
    assert runner_support_errors(config) == []
    assert validate_results(results) == []
    assert results["run_meta"]["combo_id"] == config["run"]["combo_id"]


def test_cli_scripts_run_from_skill_root(tmp_path):
    profile_path = tmp_path / "profile.json"
    candidate_path = tmp_path / "candidate.json"
    results_path = tmp_path / "results.json"
    config_path = tmp_path / "config.json"
    profile_path.write_text(json.dumps(_profile()), encoding="utf-8")
    results_path.write_text(json.dumps(_results()), encoding="utf-8")
    config_path.write_text(json.dumps(_config()), encoding="utf-8")

    commands = [
        [sys.executable, "scripts/validate_profile.py", "--profile", str(profile_path)],
        [
            sys.executable,
            "scripts/match_components.py",
            "--profile",
            str(profile_path),
            "--output",
            str(candidate_path),
        ],
        [
            sys.executable,
            "scripts/validate_candidate.py",
            "--candidate",
            str(candidate_path),
            "--profile",
            str(profile_path),
        ],
        [sys.executable, "scripts/list_features.py", "--role", "acquisition"],
        [sys.executable, "scripts/validate_config.py", "--config", str(config_path)],
        [sys.executable, "scripts/run_bo.py", "--config", str(config_path), "--dry-run"],
        [sys.executable, "scripts/validate_results.py", "--results", str(results_path)],
    ]
    for command in commands:
        subprocess.run(command, cwd=SKILL_ROOT, check=True, capture_output=True, text=True)
