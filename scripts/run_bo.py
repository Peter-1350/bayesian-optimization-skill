"""Run one BO combo from a schema-2 config and write results.json.

The config shape is `references/config_template.json`; the parameter reference is
`references/bo_parameters.md`; the result shape is `references/results_template.json`.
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

try:
    from .validate_config import validate_config
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from validate_config import validate_config

SCHEMA = 2
SUPPORTED_MODELS = {"SingleTaskGP"}
SUPPORTED_ACQUISITIONS = {
    "qLogExpectedImprovement",
    "qLogNoisyExpectedImprovement",
    "qUpperConfidenceBound",
}
SUPPORTED_SAMPLERS = {"SobolQMCNormalSampler"}
HERE = Path(__file__).resolve()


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


def runner_support_errors(config: dict) -> list[str]:
    """Reject configs whose fields this runner cannot honour."""
    errors: list[str] = []
    if config["model"]["name"] not in SUPPORTED_MODELS:
        errors.append(
            f"model.name {config['model']['name']!r} is not supported by the runner; "
            "use a generated run script"
        )
    if config["acquisition"]["name"] not in SUPPORTED_ACQUISITIONS:
        errors.append(
            f"acquisition.name {config['acquisition']['name']!r} is not supported by the runner; "
            "use a generated run script"
        )
    if config["sampler"]["name"] not in SUPPORTED_SAMPLERS:
        errors.append(f"sampler.name {(config['sampler']['name'])!r} is not supported by the runner")
    if config["model"]["kernel"] is not None:
        errors.append("model.kernel overrides are not supported by the runner")
    if config["model"]["likelihood"] is not None:
        errors.append("model.likelihood overrides are not supported by the runner")
    if config["model"]["fit"]["method"] != "mll":
        errors.append("model.fit.method must be mll for the runner")
    if config["model"]["fit"]["num_restarts"] != 1:
        errors.append("model.fit.num_restarts other than 1 is not supported by the runner")
    non_continuous = [
        column for column, kind in config["data"]["x_types"].items() if kind != "continuous"
    ]
    if non_continuous:
        errors.append(
            "the runner only handles continuous inputs; move "
            + ", ".join(non_continuous)
            + " to a generated run script"
        )
    if config["data"]["constraint_columns"]:
        errors.append("outcome constraints are not supported by the runner")
    if config["data"]["fidelity_column"] is not None:
        errors.append("multi-fidelity is not supported by the runner")
    if config["data"]["task_column"] is not None:
        errors.append("multi-task is not supported by the runner")
    if len(config["data"]["y_columns"]) != 1:
        errors.append("multi-objective is not supported by the runner")
    if config["objective"]["ref_point"] is not None:
        errors.append("objective.ref_point requires multi-objective support")
    if config["run"]["seed_policy"] != "single":
        errors.append("seed_policy other than single is not supported by the runner")
    if config["optimizer"]["timeout_s"] is not None:
        errors.append("optimizer.timeout_s is not supported by the runner")
    if config["run"]["mode"] == "optimize" and config["data"]["noise"]["mode"] != "inferred":
        errors.append(
            "optimize mode with known or fixed noise is not supported: the evaluator "
            "cannot return a noise value; use a generated run script"
        )
    return errors


def effective_config(config: dict) -> dict:
    """Resolved config, so a result is reproducible from the file alone."""
    return json.loads(json.dumps({key: value for key, value in config.items() if not key.startswith("_")}))


def read_table(config: dict) -> tuple[list[list[float]], list[float] | None]:
    data = config["data"]
    path = Path(data["path"])
    if not path.is_absolute():
        path = Path(config["_config_dir"]) / path
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise RunError(f"{path} has no data rows")
    columns = data["x_columns"] + data["y_columns"]
    missing = [column for column in columns if column not in rows[0]]
    if missing:
        raise RunError(f"{path} is missing columns: {', '.join(missing)}")
    if len(rows) != data["n_initial"]:
        raise RunError(
            f"{path} has {len(rows)} rows but data.n_initial says {data['n_initial']}"
        )
    try:
        values = [[float(row[column]) for column in columns] for row in rows]
    except (TypeError, ValueError) as exc:
        raise RunError(f"{path} has non-numeric values in the configured columns: {exc}") from exc
    noise = None
    if data["noise"]["mode"] == "known":
        column = data["noise"]["column"]
        if column not in rows[0]:
            raise RunError(f"{path} is missing the noise column {column}")
        try:
            noise = [float(row[column]) for row in rows]
        except (TypeError, ValueError) as exc:
            raise RunError(f"{path} has non-numeric noise values: {exc}") from exc
        if any(value <= 0 for value in noise):
            raise RunError("known noise values must be positive")
    return values, noise


def load_evaluator(spec: str, config_dir: Path) -> Callable[[list[float]], float]:
    if ":" not in spec:
        raise RunError('execution.evaluator must look like "path/to/black_box.py:function"')
    path_text, function_name = spec.rsplit(":", 1)
    path = Path(path_text)
    if not path.is_absolute():
        path = config_dir / path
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


def run(config: dict, evaluator: Callable[[list[float]], float] | None) -> tuple[dict, dict]:
    import torch
    from botorch.acquisition import qLogExpectedImprovement
    from botorch.acquisition import qLogNoisyExpectedImprovement
    from botorch.acquisition import qUpperConfidenceBound
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from botorch.optim import optimize_acqf
    from botorch.sampling.normal import SobolQMCNormalSampler
    from gpytorch.mlls import ExactMarginalLogLikelihood

    run_cfg = config["run"]
    mode = run_cfg["mode"]
    maximize = config["data"]["y_direction"][0] == "maximize"
    torch.manual_seed(run_cfg["seed"])

    rows, noise = read_table(config)
    train_x = torch.tensor([row[:-1] for row in rows], dtype=torch.double)
    train_y = torch.tensor([[row[-1]] for row in rows], dtype=torch.double)
    if bool(torch.isnan(train_y).any()):
        raise RunError("training targets contain NaN; clean the data before running BO")

    bounds = torch.tensor(config["bounds"], dtype=torch.double)
    low, high = bounds[:, 0], bounds[:, 1]
    span = high - low
    if config["normalize"]["inputs"]:
        train_x = (train_x - low) / span
        search_bounds = torch.stack([torch.zeros_like(low), torch.ones_like(low)])
    else:
        search_bounds = bounds.T

    train_Yvar = None
    if config["data"]["noise"]["mode"] == "known":
        train_Yvar = torch.tensor([[value] for value in noise], dtype=torch.double)
    elif config["data"]["noise"]["mode"] == "fixed":
        train_Yvar = torch.full_like(train_y, config["data"]["noise"]["value"])

    def denormalize(points: list[list[float]]) -> list[list[float]]:
        if not config["normalize"]["inputs"]:
            return points
        return [[low[i].item() + value * span[i].item() for i, value in enumerate(point)] for point in points]

    def build_model():
        if train_Yvar is None:
            return SingleTaskGP(train_x, train_y)
        return SingleTaskGP(train_x, train_y, train_Yvar=train_Yvar)

    best_index = int(train_y.argmax() if maximize else train_y.argmin())
    best_so_far = float(train_y[best_index])
    best_iteration = 0
    target = config["objective"]["target"]
    started = time.time()

    sampler = SobolQMCNormalSampler(
        sample_shape=torch.Size([config["sampler"]["num_samples"]])
    )
    kwargs = config["acquisition"]["kwargs"]
    q = config["budget"]["batch_size"]
    optimizer = config["optimizer"]
    iterations: list[dict] = []
    stopped_reason = None
    evaluations = len(rows)

    for iteration in range(1, config["budget"]["iterations"] + 1):
        wall_cap = config["budget"]["max_wall_time_s"]
        if wall_cap is not None and time.time() - started > wall_cap:
            stopped_reason = "max_wall_time_s"
            break
        if config["budget"]["max_evaluations"] is not None and evaluations >= config["budget"]["max_evaluations"]:
            stopped_reason = "max_evaluations"
            break

        round_started = time.time()
        model = build_model()
        fit_gpytorch_mll(
            ExactMarginalLogLikelihood(model.likelihood, model),
            optimizer_kwargs={"options": {"maxiter": config["model"]["fit"]["max_iter"]}},
        )
        name = config["acquisition"]["name"]
        if name == "qLogExpectedImprovement":
            acqf = qLogExpectedImprovement(model=model, best_f=best_so_far, sampler=sampler)
        elif name == "qLogNoisyExpectedImprovement":
            acqf = qLogNoisyExpectedImprovement(model=model, X_baseline=train_x, sampler=sampler)
        else:
            acqf = qUpperConfidenceBound(model=model, beta=kwargs.get("beta", 0.1))

        candidates, _ = optimize_acqf(
            acqf,
            bounds=search_bounds,
            q=q,
            num_restarts=optimizer["num_restarts"],
            raw_samples=optimizer["raw_samples"],
            options=optimizer["options"] or None,
        )
        proposals = denormalize(candidates.tolist())
        observations: list[float | None] = [None] * len(proposals)
        if mode == "optimize":
            if evaluator is None:
                raise RunError("optimize mode needs execution.evaluator")
            for index, point in enumerate(proposals):
                value = float(evaluator(point))
                if value != value:
                    raise RunError("the evaluator returned NaN")
                observations[index] = value
                evaluations += 1
                next_x = [low[i].item() + item * span[i].item() for i, item in enumerate(point)]
                train_x = torch.cat([train_x, torch.tensor([next_x], dtype=torch.double)])
                train_y = torch.cat([train_y, torch.tensor([[value]], dtype=torch.double)])
                improved = value > best_so_far if maximize else value < best_so_far
                if improved:
                    best_so_far = value
                    best_index = len(train_y) - 1
                    best_iteration = iteration
        iterations.append(
            {
                "iteration": iteration,
                "proposals": proposals,
                "observations": observations,
                "best_so_far": best_so_far,
                "wall_time_s": round(time.time() - round_started, 3),
            }
        )

        if config["budget"]["stop_on_target"] and target is not None:
            reached = best_so_far >= target if maximize else best_so_far <= target
            if reached:
                stopped_reason = "objective.target"
                break

    wall_time = time.time() - started
    reached = (
        None
        if target is None
        else (best_so_far >= target if maximize else best_so_far <= target)
    )
    payload = {
        "initial": {
            "n": len(rows),
            "best_so_far": float(train_y[: len(rows)].max() if maximize else train_y[: len(rows)].min()),
        },
        "iterations": iterations,
        "final": {
            "best_so_far": best_so_far,
            "best_iteration": best_iteration,
            "best_x": train_x[best_index].tolist() if not config["normalize"]["inputs"] else denormalize([train_x[best_index].tolist()])[0],
            "recommended": iterations[-1]["proposals"][0] if iterations else None,
            "n_observations": evaluations,
            "n_proposed": sum(len(item["proposals"]) for item in iterations),
            "stopped_reason": stopped_reason,
        },
        "metrics": {
            "best_so_far": best_so_far,
            "best_iteration": best_iteration,
            "evaluations": evaluations - len(rows),
            "target": target,
            "target_reached": reached,
            "time_to_target": round(wall_time, 3) if reached else None,
        },
    }
    return payload, {"wall_time_s": round(wall_time, 3)}


def build_results(
    config: dict,
    config_path: Path,
    status: str,
    payload: dict | None,
    error: str | None,
    timing: dict,
    env: dict,
) -> dict:
    results = {
        "run_meta": {
            "schema_version": SCHEMA,
            "combo_id": config.get("run", {}).get("combo_id"),
            "generated_at": datetime.now().strftime("%Y-%m-%d"),
            "mode": config.get("run", {}).get("mode"),
            "status": status,
            "error": error,
            "wall_time_s": timing.get("wall_time_s", 0.0),
            "seed": config.get("run", {}).get("seed"),
            "config": {
                "path": str(config_path),
                "sha256": file_sha256(config_path),
                "effective": effective_config(config),
            },
            "env": env,
            "execution": {
                "kind": "runner",
                "entrypoint": "scripts/run_bo.py",
                "script_sha256": file_sha256(HERE),
            },
        },
        "data": {
            "path": config.get("data", {}).get("path"),
            "n_initial": config.get("data", {}).get("n_initial"),
            "x_columns": config.get("data", {}).get("x_columns"),
            "y_columns": config.get("data", {}).get("y_columns"),
        },
        "initial": None,
        "iterations": [],
        "final": None,
        "metrics": None,
    }
    if payload:
        results.update(
            {
                "initial": payload["initial"],
                "iterations": payload["iterations"],
                "final": payload["final"],
                "metrics": payload["metrics"],
            }
        )
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--output", type=Path, help="results.json path (default: beside the config)")
    parser.add_argument("--dry-run", action="store_true", help="validate the config only")
    args = parser.parse_args()

    try:
        config = load_json(args.config)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Cannot read config: {exc}", file=sys.stderr)
        return 1
    errors = validate_config(config) + runner_support_errors(config)
    if errors:
        print("\n".join(f"- {error}" for error in errors), file=sys.stderr)
        return 1
    config["_config_dir"] = str(args.config.resolve().parent)
    if args.dry_run:
        print(f"Config is valid for the runner: {args.config}")
        print(f"  combo_id: {config['run']['combo_id']}")
        print(f"  model/acquisition: {config['model']['name']} / {config['acquisition']['name']}")
        print(f"  mode: {config['run']['mode']}")
        return 0

    env = {"python": sys.version.split()[0], "torch": None, "botorch": None}
    started = time.time()
    output_path = (args.output or args.config.with_name("results.json")).resolve()
    try:
        import botorch
        import torch

        env["torch"] = torch.__version__
        env["botorch"] = botorch.__version__
        evaluator = (
            load_evaluator(config["execution"]["evaluator"], Path(config["_config_dir"]))
            if config["execution"]["evaluator"]
            else None
        )
        payload, timing = run(config, evaluator)
    except Exception as exc:  # noqa: BLE001 - recorded in results.json, never swallowed
        results = build_results(
            config,
            args.config,
            "failed",
            None,
            f"{type(exc).__name__}: {exc}",
            {"wall_time_s": round(time.time() - started, 3)},
            env,
        )
        output_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Run failed, recorded in {output_path}: {exc}", file=sys.stderr)
        return 1
    results = build_results(config, args.config, "completed", payload, None, timing, env)
    output_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
