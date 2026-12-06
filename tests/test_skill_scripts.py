import json
import subprocess
import sys
from pathlib import Path

from scripts.list_features import list_features
from scripts.match_components import match_candidates
from scripts.run_bo import validate_config, validate_mode
from scripts.validate_candidate import validate_candidate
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
        "combo_id": "stgp__qlogei",
        "seed": 0,
        "data": {"path": "data.csv", "x_columns": ["x1", "x2"], "y_column": "y"},
        "bounds": [[0.0, 1.0], [0.0, 1.0]],
        "objective": {"direction": "maximize"},
        "budget": {"iterations": 1, "batch_size": 1},
        "model": {"name": "SingleTaskGP"},
        "acquisition": {"name": "qLogExpectedImprovement"},
    }


def _results():
    return {
        "run_meta": {
            "schema_version": 1,
            "combo_id": "stgp__qlogei",
            "generated_at": "2026-12-03",
            "seed": 0,
            "mode": "propose",
            "status": "completed",
            "error": None,
            "wall_time_s": 0.5,
            "config": {"path": "config.json", "sha256": "0" * 64, "effective": _config()},
            "env": {"python": "3.10.19", "torch": "2.8.0", "botorch": "0.10.0"},
        },
        "data": {"path": "data.csv", "x_columns": ["x1", "x2"], "y_column": "y", "n_initial": 4},
        "objective": {"direction": "maximize"},
        "initial": {"n": 4, "best_so_far": 0.9},
        "iterations": [
            {
                "iteration": 1,
                "proposals": [[0.1, 0.2]],
                "observations": [None],
                "best_so_far": 0.9,
            }
        ],
        "final": {
            "best_so_far": 0.9,
            "best_x": [0.3, 0.4],
            "recommended": [0.1, 0.2],
            "n_observations": 4,
            "n_proposed": 1,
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
    assert all("requires_ref_point" not in match["prerequisites"] for match in candidate["acquisition"]["matches"])
    for match in candidate["acquisition"]["matches"]:
        assert match["tie_group"] >= 0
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


def test_example_run_fixture_is_current():
    example = SKILL_ROOT / "examples" / "example_run"
    config = json.loads((example / "config.json").read_text(encoding="utf-8"))
    results = json.loads((example / "results.json").read_text(encoding="utf-8"))
    assert validate_config(config) == []
    assert validate_mode(config, "propose") == []
    assert validate_results(results) == []
    assert results["run_meta"]["combo_id"] == config["combo_id"]


def test_run_config_and_results_contracts():
    assert validate_config(_config()) == []
    assert validate_results(_results()) == []

    bad_bounds = _config()
    bad_bounds["bounds"] = [[1.0, 0.0], [0.0, 1.0]]
    assert any("bounds[0]" in error for error in validate_config(bad_bounds))

    unsupported = _config()
    unsupported["model"] = {"name": "MultiTaskGP"}
    assert any("model.name" in error for error in validate_config(unsupported))

    multi_round = _config()
    multi_round["budget"]["iterations"] = 2
    assert validate_mode(multi_round, "optimize") == []
    assert any("propose mode" in error for error in validate_mode(multi_round, "propose"))

    propose_with_values = _results()
    propose_with_values["iterations"][0]["observations"] = [1.0]
    assert validate_results(propose_with_values) != []

    wrong_best = _results()
    wrong_best["iterations"][0]["best_so_far"] = 5.0
    assert any("trajectory" in error for error in validate_results(wrong_best))

    failed_without_error = _results()
    failed_without_error["run_meta"]["status"] = "failed"
    assert any("must record run_meta.error" in error for error in validate_results(failed_without_error))

def test_failed_run_is_recorded_and_valid():
    failed = _results()
    failed["run_meta"].update({"status": "failed", "error": "ModuleNotFoundError: botorch"})
    failed["initial"] = None
    failed["iterations"] = []
    failed["final"] = None
    failed["data"].pop("n_initial", None)
    assert validate_results(failed) == []

    unexplained = _results()
    unexplained["initial"] = None
    assert validate_results(unexplained) != []

    wrong_effective = _results()
    wrong_effective["run_meta"]["config"]["effective"]["seed"] = 99
    assert validate_results(wrong_effective) != []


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
        [sys.executable, "scripts/run_bo.py", "--config", str(config_path), "--dry-run"],
        [sys.executable, "scripts/validate_results.py", "--results", str(results_path)],
    ]
    for command in commands:
        subprocess.run(command, cwd=SKILL_ROOT, check=True, capture_output=True, text=True)
