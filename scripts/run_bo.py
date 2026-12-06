"""Run one BO combo from a config file and write results.json.

Config and result shapes are specified in `references/run_contract.md`.
`--dry-run` validates the config without importing torch/botorch.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

SCHEMA = 1
MODELS = {"SingleTaskGP"}
ACQUISITIONS = {
    "qLogExpectedImprovement",
    "qLogNoisyExpectedImprovement",
    "qUpperConfidenceBound",
}
DIRECTIONS = {"maximize", "minimize"}
MODES = {"propose", "optimize"}


class RunError(Exception):
    """A config or runtime error that must be reported, not swallowed."""


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_config(config: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(config, dict):
        return ["config root must be a JSON object"]
    required = {"combo_id", "seed", "data", "bounds", "objective", "budget", "model", "acquisition"}
    missing = required - set(config)
    extra = set(config) - required - {"sampler", "optimize"}
    if missing:
        errors.append(f"config is missing: {', '.join(sorted(missing))}")
    if extra:
        errors.append(f"config has unexpected keys: {', '.join(sorted(extra))}")
    if not isinstance(config.get("combo_id"), str) or not config.get("combo_id", "").strip():
        errors.append("combo_id must be a non-empty string")
    if not isinstance(config.get("seed"), int) or isinstance(config.get("seed"), bool):
        errors.append("seed must be an integer")

    data = config.get("data")
    if not isinstance(data, dict):
        errors.append("data must be a JSON object")
    else:
        for field in ("path", "y_column"):
            if not isinstance(data.get(field), str) or not data.get(field, "").strip():
                errors.append(f"data.{field} must be a non-empty string")
        x_columns = data.get("x_columns")
        if not isinstance(x_columns, list) or not x_columns or not all(
            isinstance(item, str) and item for item in x_columns
        ):
            errors.append("data.x_columns must be a non-empty array of column names")

    bounds = config.get("bounds")
    if not isinstance(bounds, list) or not bounds:
        errors.append("bounds must be a non-empty array of [low, high] pairs")
    else:
        x_columns = data.get("x_columns") if isinstance(data, dict) else None
        if isinstance(x_columns, list) and len(bounds) != len(x_columns):
            errors.append("bounds must have one [low, high] pair per x column")
        for index, pair in enumerate(bounds):
            if (
                not isinstance(pair, list)
                or len(pair) != 2
                or not all(isinstance(value, (int, float)) and not isinstance(value, bool) for value in pair)
                or pair[0] >= pair[1]
            ):
                errors.append(f"bounds[{index}] must be [low, high] with low < high")

    objective = config.get("objective")
    if not isinstance(objective, dict) or objective.get("direction") not in DIRECTIONS:
        errors.append(f"objective.direction must be one of {sorted(DIRECTIONS)}")
    else:
        extra_objective = set(objective) - {"direction"}
        if extra_objective:
            errors.append(f"objective has unexpected keys: {', '.join(sorted(extra_objective))}")

    budget = config.get("budget")
    if not isinstance(budget, dict):
        errors.append("budget must be a JSON object")
    else:
        for field in ("iterations", "batch_size"):
            value = budget.get(field)
            if not isinstance(value, int) or isinstance(value, bool) or value < 1:
                errors.append(f"budget.{field} must be a positive integer")
        if set(budget) - {"iterations", "batch_size"}:
            errors.append("budget accepts only iterations and batch_size")

    model = config.get("model")
    if not isinstance(model, dict) or model.get("name") not in MODELS:
        errors.append(f"model.name must be one of {sorted(MODELS)}; add it to the runner first")
    elif set(model) - {"name"}:
        errors.append("model accepts only name in this runner version")

    acquisition = config.get("acquisition")
    if not isinstance(acquisition, dict) or acquisition.get("name") not in ACQUISITIONS:
        errors.append(
            f"acquisition.name must be one of {sorted(ACQUISITIONS)}; add it to the runner first"
        )
    elif set(acquisition) - {"name", "kwargs"}:
        errors.append("acquisition accepts only name and kwargs")
    elif not isinstance(acquisition.get("kwargs", {}), dict):
        errors.append("acquisition.kwargs must be a JSON object")

    sampler = config.get("sampler", {"num_samples": 128})
    if not isinstance(sampler, dict) or set(sampler) - {"num_samples"}:
        errors.append("sampler accepts only num_samples")
    else:
        value = sampler.get("num_samples", 128)
        if not isinstance(value, int) or isinstance(value, bool) or value < 1:
            errors.append("sampler.num_samples must be a positive integer")

    optimize = config.get("optimize", {"num_restarts": 5, "raw_samples": 64})
    if not isinstance(optimize, dict) or set(optimize) - {"num_restarts", "raw_samples"}:
        errors.append("optimize accepts only num_restarts and raw_samples")
    else:
        for field in ("num_restarts", "raw_samples"):
            value = optimize.get(field)
            if value is not None and (not isinstance(value, int) or isinstance(value, bool) or value < 1):
                errors.append(f"optimize.{field} must be a positive integer")
    return errors


def validate_mode(config: Any, mode: str) -> list[str]:
    """Reject a mode that cannot produce a meaningful trajectory."""
    budget = config.get("budget") if isinstance(config, dict) else None
    iterations = budget.get("iterations") if isinstance(budget, dict) else None
    if mode == "propose" and isinstance(iterations, int) and iterations > 1:
        return [
            "propose mode needs budget.iterations == 1: without evaluated points "
            "every round would recommend the same batch"
        ]
    return []


def read_csv(config: dict) -> list[list[float]]:
    data = config["data"]
    path = Path(data["path"])
    if not path.is_absolute():
        path = Path(config["_config_dir"]) / path
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    required = data["x_columns"] + [data["y_column"]]
    if not rows:
        raise RunError(f"{path} has no data rows")
    missing = [column for column in required if column not in rows[0]]
    if missing:
        raise RunError(f"{path} is missing columns: {', '.join(missing)}")
    columns = data["x_columns"] + [data["y_column"]]
    try:
        return [[float(row[column]) for column in columns] for row in rows]
    except (TypeError, ValueError) as exc:
        raise RunError(f"{path} has non-numeric values in the configured columns: {exc}") from exc


def load_evaluator(spec: str) -> Callable[[list[float]], float]:
    if ":" not in spec:
        raise RunError("--evaluator must look like path/to/black_box.py:function")
    path_text, function_name = spec.rsplit(":", 1)
    path = Path(path_text)
    if not path.exists():
        raise RunError(f"evaluator file not found: {path}")
    module_spec = importlib.util.spec_from_file_location("bo_evaluator", path)
    if module_spec is None or module_spec.loader is None:
        raise RunError(f"cannot import evaluator from {path}")
    module = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(module)
    function = getattr(module, function_name, None)
    if not callable(function):
        raise RunError(f"{path} has no callable named {function_name}")
    return function


def run(config: dict, mode: str, evaluator: Callable[[list[float]], float] | None) -> dict:
    import torch
    from botorch.acquisition import qLogExpectedImprovement
    from botorch.acquisition import qLogNoisyExpectedImprovement
    from botorch.acquisition import qUpperConfidenceBound
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from botorch.optim import optimize_acqf
    from botorch.sampling.normal import SobolQMCNormalSampler
    from gpytorch.mlls import ExactMarginalLogLikelihood

    direction = config["objective"]["direction"]
    maximise = direction == "maximize"
    seed = config["seed"]
    torch.manual_seed(seed)

    rows = read_csv(config)
    train_x = torch.tensor([row[:-1] for row in rows], dtype=torch.double)
    train_y = torch.tensor([[row[-1]] for row in rows], dtype=torch.double)
    if bool(torch.isnan(train_y).any()):
        raise RunError("training targets contain NaN; clean the data before running BO")
    bounds = torch.tensor(config["bounds"], dtype=torch.double).T

    best_index = int(train_y.argmax() if maximise else train_y.argmin())
    best_so_far = float(train_y[best_index])
    sampler = SobolQMCNormalSampler(
        sample_shape=torch.Size([config.get("sampler", {}).get("num_samples", 128)])
    )
    optimize = config.get("optimize", {})
    kwargs = config.get("acquisition", {}).get("kwargs", {})
    q = config["budget"]["batch_size"]

    iterations: list[dict] = []
    for iteration in range(1, config["budget"]["iterations"] + 1):
        model = SingleTaskGP(train_x, train_y)
        fit_gpytorch_mll(ExactMarginalLogLikelihood(model.likelihood, model))
        name = config["acquisition"]["name"]
        if name == "qLogExpectedImprovement":
            acqf = qLogExpectedImprovement(model=model, best_f=best_so_far, sampler=sampler)
        elif name == "qLogNoisyExpectedImprovement":
            acqf = qLogNoisyExpectedImprovement(
                model=model, X_baseline=train_x, sampler=sampler
            )
        else:
            acqf = qUpperConfidenceBound(model=model, beta=kwargs.get("beta", 0.1))

        candidates, _ = optimize_acqf(
            acqf,
            bounds=bounds,
            q=q,
            num_restarts=optimize.get("num_restarts", 5),
            raw_samples=optimize.get("raw_samples", 64),
        )
        proposals = candidates.tolist()
        observations: list[float | None] = [None] * len(proposals)
        if mode == "optimize":
            if evaluator is None:
                raise RunError("optimize mode needs --evaluator, so no point is evaluated")
            for index, point in enumerate(proposals):
                value = float(evaluator(point))
                if not (value == value):
                    raise RunError("the evaluator returned NaN")
                observations[index] = value
                train_x = torch.cat([train_x, torch.tensor([point], dtype=torch.double)])
                train_y = torch.cat([train_y, torch.tensor([[value]], dtype=torch.double)])
                improved = value > best_so_far if maximise else value < best_so_far
                if improved:
                    best_so_far = value
                    best_index = len(train_y) - 1
        iterations.append(
            {
                "iteration": iteration,
                "proposals": proposals,
                "observations": observations,
                "best_so_far": best_so_far,
            }
        )

    return {
        "initial": {
            "n": len(rows),
            "best_so_far": float(
                train_y[: len(rows)].max() if maximise else train_y[: len(rows)].min()
            ),
        },
        "iterations": iterations,
        "final": {
            "best_so_far": best_so_far,
            "best_x": train_x[best_index].tolist(),
            "recommended": iterations[-1]["proposals"][0] if iterations else None,
            "n_observations": len(rows) + sum(
                len([value for value in item["observations"] if value is not None])
                for item in iterations
            ),
            "n_proposed": sum(len(item["proposals"]) for item in iterations),
        },
    }


def effective_config(config: dict) -> dict:
    """Resolve runner defaults so a result is reproducible from the file alone."""
    resolved = {key: value for key, value in config.items() if not key.startswith("_")}
    resolved.setdefault("sampler", {"num_samples": 128})
    resolved.setdefault("optimize", {"num_restarts": 5, "raw_samples": 64})
    resolved.setdefault("acquisition", {}).setdefault("kwargs", {})
    return resolved


def build_results(
    config: dict,
    config_path: Path,
    mode: str,
    status: str,
    payload: dict | None,
    error: str | None,
    started: float,
    env: dict,
) -> dict:
    results = {
        "run_meta": {
            "schema_version": SCHEMA,
            "combo_id": config.get("combo_id"),
            "generated_at": datetime.now().strftime("%Y-%m-%d"),
            "seed": config.get("seed"),
            "mode": mode,
            "status": status,
            "error": error,
            "wall_time_s": round(time.time() - started, 3),
            "config": {
                "path": str(config_path),
                "sha256": file_sha256(config_path),
                "effective": effective_config(config),
            },
            "env": env,
        },
        "data": {
            "path": config.get("data", {}).get("path"),
            "x_columns": config.get("data", {}).get("x_columns"),
            "y_column": config.get("data", {}).get("y_column"),
        },
        "objective": config.get("objective"),
        "initial": None,
        "iterations": [],
        "final": None,
    }
    if payload:
        results.update(payload)
        results["data"]["n_initial"] = payload["initial"]["n"]
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--mode", choices=sorted(MODES), default="propose")
    parser.add_argument("--evaluator", help="path/to/black_box.py:function for optimize mode")
    parser.add_argument("--output", type=Path, help="results.json path (default: beside the config)")
    parser.add_argument("--dry-run", action="store_true", help="validate the config only")
    args = parser.parse_args()

    try:
        config = load_json(args.config)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Cannot read config: {exc}", file=sys.stderr)
        return 1
    errors = validate_config(config) + validate_mode(config, args.mode)
    if errors:
        print("\n".join(f"- {error}" for error in errors), file=sys.stderr)
        return 1
    config["_config_dir"] = str(args.config.resolve().parent)
    if args.dry_run:
        print(f"Config is valid: {args.config}")
        print(f"  combo_id: {config['combo_id']}")
        print(f"  model/acquisition: {config['model']['name']} / {config['acquisition']['name']}")
        print(f"  mode: {args.mode}")
        return 0

    env = {"python": sys.version.split()[0], "torch": None, "botorch": None}
    started = time.time()
    output_path = (args.output or args.config.with_name("results.json")).resolve()
    try:
        import botorch
        import torch

        env["torch"] = torch.__version__
        env["botorch"] = botorch.__version__
        evaluator = load_evaluator(args.evaluator) if args.evaluator else None
        payload = run(config, args.mode, evaluator)
    except Exception as exc:  # noqa: BLE001 - recorded in results.json, never swallowed
        results = build_results(config, args.config, args.mode, "failed", None, f"{type(exc).__name__}: {exc}", started, env)
        output_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Run failed, recorded in {output_path}: {exc}", file=sys.stderr)
        return 1
    results = build_results(config, args.config, args.mode, "completed", payload, None, started, env)
    output_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
