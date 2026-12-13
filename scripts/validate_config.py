"""Validate a BO run config against `references/config_template.json` (schema 2)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


SKILL_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SURROGATE_MATRIX_PATH = (
    SKILL_ROOT
    / "knowledge"
    / "botorch-tool"
    / "surrogate-models"
    / "surrogate_model_matrix.json"
)
DEFAULT_ACQUISITION_MATRIX_PATH = (
    SKILL_ROOT
    / "knowledge"
    / "botorch-tool"
    / "acquisition-functions"
    / "acquisition_function_matrix.json"
)

SCHEMA = 2
TOP_LEVEL = (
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
)
X_TYPES = {"continuous", "integer", "categorical"}
DIRECTIONS = {"maximize", "minimize"}
MODES = {"propose", "optimize"}
SEED_POLICIES = {"single", "per_iteration"}
NOISE_MODES = {"inferred", "known", "fixed"}
FIT_METHODS = {"mll", "fixed"}
OPTIMIZER_METHODS = {"lbfgs"}
FAILURE_POLICIES = {"stop"}
SAMPLERS = {"SobolQMCNormalSampler", "IIDNormalSampler"}
KERNEL_FAMILIES = {"matern", "rbf", "rff"}
METRICS = {"best_so_far", "best_iteration", "evaluations", "time_to_target"}

PREREQUISITE_FIELD = {
    "requires_sampler": ("acquisition.prerequisites.sampler", "sampler"),
    "requires_best_f": ("acquisition.prerequisites.best_f", "best_f"),
    "requires_baseline_points": ("acquisition.prerequisites.baseline", "baseline"),
    "requires_ref_point": ("acquisition.prerequisites.ref_point", "ref_point"),
    "requires_constraints": ("acquisition.prerequisites.constraint_models", "constraint_models"),
    "requires_fidelity_features": ("acquisition.prerequisites.fidelity_target", "fidelity_target"),
}


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _require_keys(obj: Any, keys: set[str], label: str, errors: list[str]) -> None:
    if not isinstance(obj, dict):
        errors.append(f"{label} must be a JSON object")
        return
    missing = keys - set(obj)
    extra = set(obj) - keys
    if missing:
        errors.append(f"{label} is missing: {', '.join(sorted(missing))}")
    if extra:
        errors.append(f"{label} has unexpected keys: {', '.join(sorted(extra))}")


def _string_or_null(value: Any) -> bool:
    return value is None or (isinstance(value, str) and bool(value.strip()))


def _load_matrix_names(path: Path) -> tuple[dict[str, dict], set[str]]:
    matrix = json.loads(path.read_text(encoding="utf-8"))
    key = "models" if matrix.get("role") == "surrogate" else "functions"
    return matrix["feature_catalog"], {entry["name"] for entry in matrix[key]}


def validate_config(
    config: Any,
    surrogate_matrix_path: Path = DEFAULT_SURROGATE_MATRIX_PATH,
    acquisition_matrix_path: Path = DEFAULT_ACQUISITION_MATRIX_PATH,
) -> list[str]:
    errors: list[str] = []
    if not isinstance(config, dict):
        return ["config root must be a JSON object"]
    missing = set(TOP_LEVEL) - set(config)
    extra = set(config) - set(TOP_LEVEL)
    if missing:
        errors.append(f"config is missing: {', '.join(sorted(missing))}")
    if extra:
        errors.append(f"config has unexpected keys: {', '.join(sorted(extra))}")
    if config.get("schema_version") != SCHEMA:
        errors.append(f"schema_version must be {SCHEMA}")

    try:
        _, surrogate_names = _load_matrix_names(surrogate_matrix_path)
        acquisition_catalog, acquisition_names = _load_matrix_names(acquisition_matrix_path)
    except (OSError, KeyError, json.JSONDecodeError) as exc:
        return errors + [f"cannot load component matrices: {exc}"]

    run = config.get("run")
    _require_keys(
        run,
        {"combo_id", "mode", "seed", "seed_policy", "derived_from", "environment"},
        "run",
        errors,
    )
    if isinstance(run, dict):
        if not isinstance(run.get("combo_id"), str) or not run.get("combo_id", "").strip():
            errors.append("run.combo_id must be a non-empty string")
        if run.get("mode") not in MODES:
            errors.append(f"run.mode must be one of {sorted(MODES)}")
        if not _is_int(run.get("seed")):
            errors.append("run.seed must be an integer")
        if run.get("seed_policy") not in SEED_POLICIES:
            errors.append(f"run.seed_policy must be one of {sorted(SEED_POLICIES)}")
        derived = run.get("derived_from")
        _require_keys(
            derived,
            {"candidate", "candidate_sha256", "surrogate", "acquisition"},
            "run.derived_from",
            errors,
        )
        if isinstance(derived, dict):
            if not isinstance(derived.get("candidate"), str) or not derived.get("candidate", "").strip():
                errors.append("run.derived_from.candidate must be a non-empty string")
            digest = derived.get("candidate_sha256")
            if digest is not None and not (
                isinstance(digest, str) and len(digest) == 64 and digest == digest.lower()
            ):
                errors.append("run.derived_from.candidate_sha256 must be null or 64 hex characters")
        environment = run.get("environment")
        _require_keys(environment, {"python", "torch", "botorch"}, "run.environment", errors)
        if isinstance(environment, dict):
            for field in ("python", "torch", "botorch"):
                if not _string_or_null(environment.get(field)):
                    errors.append(f"run.environment.{field} must be null or a version string")

    data = config.get("data")
    _require_keys(
        data,
        {
            "path",
            "format",
            "x_columns",
            "x_types",
            "categorical_values",
            "y_columns",
            "y_direction",
            "constraint_columns",
            "constraint_sense",
            "constraint_bounds",
            "noise",
            "fidelity_column",
            "task_column",
            "n_initial",
        },
        "data",
        errors,
    )
    x_columns: list[str] = []
    if isinstance(data, dict):
        if not isinstance(data.get("path"), str) or not data.get("path", "").strip():
            errors.append("data.path must be a non-empty string")
        if data.get("format") != "csv":
            errors.append('data.format must be "csv"')
        x_columns = data.get("x_columns") if isinstance(data.get("x_columns"), list) else []
        if not x_columns or not all(isinstance(item, str) and item for item in x_columns):
            errors.append("data.x_columns must be a non-empty array of column names")
        elif len(set(x_columns)) != len(x_columns):
            errors.append("data.x_columns contains duplicates")
        else:
            x_types = data.get("x_types")
            _require_keys(x_types, set(x_columns), "data.x_types", errors)
            if isinstance(x_types, dict):
                for column in x_columns:
                    if x_types.get(column) not in X_TYPES:
                        errors.append(
                            f"data.x_types.{column} must be one of {sorted(X_TYPES)}"
                        )
                categorical = [c for c in x_columns if x_types.get(c) == "categorical"]
                levels = data.get("categorical_values")
                if categorical:
                    _require_keys(levels, set(categorical), "data.categorical_values", errors)
                    if isinstance(levels, dict):
                        for column in categorical:
                            values = levels.get(column)
                            if not isinstance(values, list) or not values:
                                errors.append(
                                    f"data.categorical_values.{column} must be a non-empty array"
                                )
                elif levels is not None:
                    errors.append("data.categorical_values must be null when no column is categorical")
        y_columns = data.get("y_columns")
        if not isinstance(y_columns, list) or not y_columns:
            errors.append("data.y_columns must be a non-empty array")
            y_columns = []
        directions = data.get("y_direction")
        if not isinstance(directions, list) or len(directions) != len(y_columns):
            errors.append("data.y_direction must have one entry per y column")
        elif not all(item in DIRECTIONS for item in directions):
            errors.append(f"data.y_direction entries must be one of {sorted(DIRECTIONS)}")
        constraints = data.get("constraint_columns")
        senses = data.get("constraint_sense")
        limits = data.get("constraint_bounds")
        if not all(isinstance(value, list) for value in (constraints, senses, limits)):
            errors.append("data.constraint_columns, .constraint_sense, .constraint_bounds must be arrays")
        elif not (len(constraints) == len(senses) == len(limits)):
            errors.append("constraint arrays must align one-to-one")
        noise = data.get("noise")
        _require_keys(noise, {"mode", "column", "value"}, "data.noise", errors)
        if isinstance(noise, dict):
            mode = noise.get("mode")
            if mode not in NOISE_MODES:
                errors.append(f"data.noise.mode must be one of {sorted(NOISE_MODES)}")
            if mode == "known":
                if not isinstance(noise.get("column"), str) or not noise.get("column", "").strip():
                    errors.append("data.noise.column is required when noise.mode is known")
                if noise.get("value") is not None:
                    errors.append("data.noise.value must be null unless noise.mode is fixed")
            elif mode == "fixed":
                if not _is_number(noise.get("value")) or noise.get("value", 0) <= 0:
                    errors.append("data.noise.value must be a positive number when noise.mode is fixed")
                if noise.get("column") is not None:
                    errors.append("data.noise.column must be null unless noise.mode is known")
            else:
                if noise.get("column") is not None or noise.get("value") is not None:
                    errors.append("an inferred noise mode takes neither column nor value")
        for field in ("fidelity_column", "task_column"):
            value = data.get(field)
            if not _string_or_null(value):
                errors.append(f"data.{field} must be null or a column name")
            elif isinstance(value, str) and x_columns and value not in x_columns:
                errors.append(f"data.{field} must name one of data.x_columns")
        if not _is_int(data.get("n_initial")) or data.get("n_initial", 0) < 1:
            errors.append("data.n_initial must be a positive integer")

    bounds = config.get("bounds")
    if not isinstance(bounds, list):
        errors.append("bounds must be an array of [low, high] pairs")
    else:
        if x_columns:
            if len(bounds) != len(x_columns):
                errors.append("bounds needs one [low, high] pair per x column")
            for index, pair in enumerate(bounds):
                if (
                    not isinstance(pair, list)
                    or len(pair) != 2
                    or not all(_is_number(value) for value in pair)
                    or pair[0] >= pair[1]
                ):
                    errors.append(f"bounds[{index}] must be [low, high] with low < high")

    normalize = config.get("normalize")
    _require_keys(normalize, {"inputs", "outcomes"}, "normalize", errors)
    if isinstance(normalize, dict):
        for field in ("inputs", "outcomes"):
            if not isinstance(normalize.get(field), bool):
                errors.append(f"normalize.{field} must be a boolean")

    objective = config.get("objective")
    _require_keys(objective, {"ref_point", "target"}, "objective", errors)
    if isinstance(objective, dict):
        ref_point = objective.get("ref_point")
        if ref_point is not None:
            if not isinstance(ref_point, list) or not all(_is_number(value) for value in ref_point):
                errors.append("objective.ref_point must be null or an array of numbers")
            elif isinstance(data, dict) and isinstance(data.get("y_columns"), list):
                if len(ref_point) != len(data["y_columns"]):
                    errors.append("objective.ref_point needs one value per y column")
        target = objective.get("target")
        if target is not None and not _is_number(target):
            errors.append("objective.target must be null or a number")

    budget = config.get("budget")
    _require_keys(
        budget,
        {"iterations", "batch_size", "max_evaluations", "stop_on_target", "max_wall_time_s"},
        "budget",
        errors,
    )
    if isinstance(budget, dict):
        for field in ("iterations", "batch_size"):
            if not _is_int(budget.get(field)) or budget.get(field, 0) < 1:
                errors.append(f"budget.{field} must be a positive integer")
        cap = budget.get("max_evaluations")
        if cap is not None and (not _is_int(cap) or cap < 1):
            errors.append("budget.max_evaluations must be null or a positive integer")
        if not isinstance(budget.get("stop_on_target"), bool):
            errors.append("budget.stop_on_target must be a boolean")
        wall = budget.get("max_wall_time_s")
        if wall is not None and (not _is_number(wall) or wall <= 0):
            errors.append("budget.max_wall_time_s must be null or a positive number")

    model = config.get("model")
    _require_keys(model, {"name", "kernel", "likelihood", "fit"}, "model", errors)
    if isinstance(model, dict):
        if model.get("name") not in surrogate_names:
            errors.append(
                f"model.name must be a matrix surrogate, got {model.get('name')!r}"
            )
        kernel = model.get("kernel")
        if kernel is not None:
            _require_keys(
                kernel,
                {"family", "ard", "nu", "lengthscale_prior", "outputscale_prior"},
                "model.kernel",
                errors,
            )
            if isinstance(kernel, dict):
                if kernel.get("family") not in KERNEL_FAMILIES:
                    errors.append(f"model.kernel.family must be one of {sorted(KERNEL_FAMILIES)}")
                if not isinstance(kernel.get("ard"), bool):
                    errors.append("model.kernel.ard must be a boolean")
                nu = kernel.get("nu")
                if nu is not None and nu not in (0.5, 1.5, 2.5):
                    errors.append("model.kernel.nu must be null, 0.5, 1.5, or 2.5")
                for field in ("lengthscale_prior", "outputscale_prior"):
                    if not _string_or_null(kernel.get(field)):
                        errors.append(f"model.kernel.{field} must be null or a prior name")
        likelihood = model.get("likelihood")
        if likelihood is not None:
            _require_keys(
                likelihood, {"name", "noise_prior", "noise_constraint"}, "model.likelihood", errors
            )
            if isinstance(likelihood, dict):
                if not isinstance(likelihood.get("name"), str) or not likelihood.get("name", "").strip():
                    errors.append("model.likelihood.name must be a non-empty string")
                for field in ("noise_prior", "noise_constraint"):
                    if not _string_or_null(likelihood.get(field)):
                        errors.append(f"model.likelihood.{field} must be null or a name")
        fit = model.get("fit")
        _require_keys(fit, {"method", "num_restarts", "max_iter"}, "model.fit", errors)
        if isinstance(fit, dict):
            if fit.get("method") not in FIT_METHODS:
                errors.append(f"model.fit.method must be one of {sorted(FIT_METHODS)}")
            for field in ("num_restarts", "max_iter"):
                if not _is_int(fit.get(field)) or fit.get(field, 0) < 1:
                    errors.append(f"model.fit.{field} must be a positive integer")

    acquisition = config.get("acquisition")
    _require_keys(acquisition, {"name", "kwargs", "prerequisites"}, "acquisition", errors)
    if isinstance(acquisition, dict):
        name = acquisition.get("name")
        if name not in acquisition_names:
            errors.append(f"acquisition.name must be a matrix policy, got {name!r}")
        if not isinstance(acquisition.get("kwargs"), dict):
            errors.append("acquisition.kwargs must be a JSON object")
        prerequisites = acquisition.get("prerequisites")
        _require_keys(
            prerequisites,
            {"sampler", "best_f", "baseline", "ref_point", "constraint_models", "fidelity_target"},
            "acquisition.prerequisites",
            errors,
        )
        if isinstance(prerequisites, dict):
            if not isinstance(prerequisites.get("sampler"), bool):
                errors.append("acquisition.prerequisites.sampler must be a boolean")
            best_f = prerequisites.get("best_f")
            if best_f not in ("observed_best", "explicit", None):
                errors.append(
                    "acquisition.prerequisites.best_f must be observed_best, explicit, or null"
                )
            baseline = prerequisites.get("baseline")
            if baseline not in ("all_observed", "pruned", None):
                errors.append(
                    "acquisition.prerequisites.baseline must be all_observed, pruned, or null"
                )
            entry = next(
                (item for item in _entries(acquisition_matrix_path) if item["name"] == name),
                None,
            )
            if entry is not None:
                required = [
                    feature
                    for feature, meta in acquisition_catalog.items()
                    if meta["class"] == "prerequisite"
                    and entry["feature_vector"].get(feature) == 1
                ]
                for feature in required:
                    if feature == "requires_known_noise":
                        if isinstance(data, dict) and data.get("noise", {}).get("mode") != "known":
                            errors.append(
                                "acquisition requires known noise: set data.noise.mode to known"
                            )
                        continue
                    if feature == "requires_objective_or_pt":
                        errors.append(
                            "acquisition requires an explicit objective/PosteriorTransform, "
                            "which this config schema cannot express"
                        )
                        continue
                    if feature in PREREQUISITE_FIELD:
                        label, key = PREREQUISITE_FIELD[feature]
                        value = prerequisites.get(key)
                        empty = value is None or value is False
                        if empty:
                            errors.append(f"{name} requires {feature}: fill {label}")

    sampler = config.get("sampler")
    _require_keys(sampler, {"name", "num_samples"}, "sampler", errors)
    if isinstance(sampler, dict):
        if sampler.get("name") not in SAMPLERS:
            errors.append(f"sampler.name must be one of {sorted(SAMPLERS)}")
        if not _is_int(sampler.get("num_samples")) or sampler.get("num_samples", 0) < 1:
            errors.append("sampler.num_samples must be a positive integer")

    optimizer = config.get("optimizer")
    _require_keys(
        optimizer,
        {"method", "num_restarts", "raw_samples", "options", "timeout_s"},
        "optimizer",
        errors,
    )
    if isinstance(optimizer, dict):
        if optimizer.get("method") not in OPTIMIZER_METHODS:
            errors.append(f"optimizer.method must be one of {sorted(OPTIMIZER_METHODS)}")
        for field in ("num_restarts", "raw_samples"):
            if not _is_int(optimizer.get(field)) or optimizer.get(field, 0) < 1:
                errors.append(f"optimizer.{field} must be a positive integer")
        if not isinstance(optimizer.get("options"), dict):
            errors.append("optimizer.options must be a JSON object")
        timeout = optimizer.get("timeout_s")
        if timeout is not None and (not _is_number(timeout) or timeout <= 0):
            errors.append("optimizer.timeout_s must be null or a positive number")

    execution = config.get("execution")
    _require_keys(
        execution, {"evaluator", "failure_policy", "output_dir"}, "execution", errors
    )
    if isinstance(execution, dict):
        evaluator = execution.get("evaluator")
        if evaluator is not None and (
            not isinstance(evaluator, str) or ":" not in evaluator
        ):
            errors.append('execution.evaluator must be null or "path/to/file.py:function"')
        if execution.get("failure_policy") not in FAILURE_POLICIES:
            errors.append(f"execution.failure_policy must be one of {sorted(FAILURE_POLICIES)}")
        if not _string_or_null(execution.get("output_dir")):
            errors.append("execution.output_dir must be null or a path")

    reporting = config.get("reporting")
    _require_keys(
        reporting, {"suite_id", "metrics", "oracle"}, "reporting", errors
    )
    if isinstance(reporting, dict):
        if not _string_or_null(reporting.get("suite_id")):
            errors.append("reporting.suite_id must be null or a string")
        metrics = reporting.get("metrics")
        if not isinstance(metrics, list) or not metrics:
            errors.append("reporting.metrics must be a non-empty array")
        else:
            unknown = sorted(set(metrics) - METRICS)
            if unknown:
                errors.append(f"reporting.metrics has unknown entries: {', '.join(unknown)}")
        for field in ("oracle",):
            value = reporting.get(field)
            if value is not None and not _is_number(value):
                errors.append(f"reporting.{field} must be null or a number")

    if isinstance(run, dict) and isinstance(derived, dict) and isinstance(model, dict) and isinstance(acquisition, dict):
        if derived.get("surrogate") != model.get("name"):
            errors.append("run.derived_from.surrogate must equal model.name")
        if derived.get("acquisition") != acquisition.get("name"):
            errors.append("run.derived_from.acquisition must equal acquisition.name")
    if isinstance(run, dict) and isinstance(budget, dict):
        if run.get("mode") == "propose" and budget.get("iterations") != 1:
            errors.append(
                "propose mode needs budget.iterations == 1: without evaluated points "
                "every round would recommend the same batch"
            )
    if isinstance(run, dict) and isinstance(execution, dict):
        if run.get("mode") == "optimize" and execution.get("evaluator") is None:
            errors.append("optimize mode needs execution.evaluator")
        if run.get("mode") == "propose" and execution.get("evaluator") is not None:
            errors.append("propose mode must not set execution.evaluator")

    if config.get("normalize", {}).get("outcomes") is True:
        errors.append(
            "normalize.outcomes changes the improvement scale and is not supported by the runner; "
            "use a generated run script"
        )
    return errors


_ENTRY_CACHE: dict[Path, list[dict]] = {}


def _entries(matrix_path: Path) -> list[dict]:
    if matrix_path not in _ENTRY_CACHE:
        matrix = json.loads(matrix_path.read_text(encoding="utf-8"))
        key = "models" if matrix.get("role") == "surrogate" else "functions"
        _ENTRY_CACHE[matrix_path] = matrix[key]
    return _ENTRY_CACHE[matrix_path]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        config = json.loads(args.config.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Invalid config JSON: {exc}", file=sys.stderr)
        return 1
    errors = validate_config(config)
    if errors:
        print("\n".join(f"- {error}" for error in errors), file=sys.stderr)
        return 1
    print(f"Valid config: {args.config}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
