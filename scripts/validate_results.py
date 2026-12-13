"""Validate a runner result against `references/results_template.json` (schema 2)."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

try:
    from .validate_config import validate_config
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from validate_config import validate_config

SCHEMA = 2
MODES = {"propose", "optimize"}
STATUSES = {"completed", "failed"}
EXECUTION_KINDS = {"runner", "script"}
SHA256 = re.compile(r"^[0-9a-f]{64}$")


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_point(value: Any, dimension: int) -> bool:
    return (
        isinstance(value, list)
        and len(value) == dimension
        and all(_is_number(item) for item in value)
    )


def _check_meta(meta: Any, errors: list[str]) -> dict:
    if not isinstance(meta, dict):
        errors.append("run_meta must be a JSON object")
        return {}
    expected = {
        "schema_version",
        "combo_id",
        "generated_at",
        "mode",
        "status",
        "error",
        "wall_time_s",
        "seed",
        "config",
        "env",
        "execution",
    }
    missing = expected - set(meta)
    extra = set(meta) - expected
    if missing:
        errors.append(f"run_meta is missing: {', '.join(sorted(missing))}")
    if extra:
        errors.append(f"run_meta has unexpected keys: {', '.join(sorted(extra))}")
    if meta.get("schema_version") != SCHEMA:
        errors.append(f"run_meta.schema_version must be {SCHEMA}")
    if not isinstance(meta.get("combo_id"), str) or not meta.get("combo_id", "").strip():
        errors.append("run_meta.combo_id must be a non-empty string")
    if meta.get("mode") not in MODES:
        errors.append(f"run_meta.mode must be one of {sorted(MODES)}")
    if meta.get("status") not in STATUSES:
        errors.append(f"run_meta.status must be one of {sorted(STATUSES)}")
    if not _is_number(meta.get("wall_time_s")) or meta.get("wall_time_s", -1) < 0:
        errors.append("run_meta.wall_time_s must be a non-negative number")
    if not isinstance(meta.get("seed"), int) or isinstance(meta.get("seed"), bool):
        errors.append("run_meta.seed must be an integer")
    generated_at = meta.get("generated_at")
    if not isinstance(generated_at, str):
        errors.append("run_meta.generated_at must be a YYYY-MM-DD string")
    else:
        try:
            date.fromisoformat(generated_at)
        except ValueError:
            errors.append("run_meta.generated_at must use YYYY-MM-DD format")

    config = meta.get("config")
    if not isinstance(config, dict):
        errors.append("run_meta.config must be a JSON object")
    else:
        if set(config) != {"path", "sha256", "effective"}:
            errors.append("run_meta.config must hold exactly path, sha256, effective")
        if not isinstance(config.get("path"), str) or not config.get("path", "").strip():
            errors.append("run_meta.config.path must be a non-empty string")
        if not isinstance(config.get("sha256"), str) or not SHA256.match(config.get("sha256", "")):
            errors.append("run_meta.config.sha256 must be 64 lowercase hex characters")
        effective = config.get("effective")
        if not isinstance(effective, dict):
            errors.append("run_meta.config.effective must be the resolved config object")
        else:
            for error in validate_config(effective):
                errors.append(f"run_meta.config.effective is invalid: {error}")
            for field, source in (("combo_id", meta.get("combo_id")), ("seed", meta.get("seed"))):
                if effective.get("run", {}).get(field) != source:
                    errors.append(
                        f"run_meta.config.effective.run.{field} disagrees with run_meta.{field}"
                    )
            if effective.get("run", {}).get("mode") != meta.get("mode"):
                errors.append("run_meta.config.effective.run.mode disagrees with run_meta.mode")

    env = meta.get("env")
    if not isinstance(env, dict) or set(env) != {"python", "torch", "botorch"}:
        errors.append("run_meta.env must hold exactly python, torch, and botorch")
    elif not isinstance(env.get("python"), str):
        errors.append("run_meta.env.python must be a version string")

    execution = meta.get("execution")
    if not isinstance(execution, dict) or set(execution) != {
        "kind",
        "entrypoint",
        "script_sha256",
    }:
        errors.append("run_meta.execution must hold exactly kind, entrypoint, script_sha256")
    else:
        if execution.get("kind") not in EXECUTION_KINDS:
            errors.append(f"run_meta.execution.kind must be one of {sorted(EXECUTION_KINDS)}")
        if not isinstance(execution.get("entrypoint"), str) or not execution.get("entrypoint", "").strip():
            errors.append("run_meta.execution.entrypoint must be a non-empty string")
        digest = execution.get("script_sha256")
        if not isinstance(digest, str) or not SHA256.match(digest):
            errors.append(
                "run_meta.execution.script_sha256 must hash the code that produced the run"
            )

    error_text = meta.get("error")
    if meta.get("status") == "failed":
        if not isinstance(error_text, str) or not error_text.strip():
            errors.append("a failed run must record run_meta.error")
    elif error_text is not None:
        errors.append("run_meta.error must be null unless status is failed")
    return meta


def validate_results(results: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(results, dict):
        return ["results root must be a JSON object"]
    expected = {"run_meta", "data", "initial", "iterations", "final", "metrics"}
    missing = expected - set(results)
    extra = set(results) - expected
    if missing:
        errors.append(f"results is missing: {', '.join(sorted(missing))}")
    if extra:
        errors.append(f"results has unexpected keys: {', '.join(sorted(extra))}")

    meta = _check_meta(results.get("run_meta"), errors)
    failed = meta.get("status") == "failed"
    effective = (
        meta.get("config", {}).get("effective")
        if isinstance(meta.get("config"), dict)
        else None
    )
    effective_data = effective.get("data", {}) if isinstance(effective, dict) else {}
    dimension = (
        len(effective_data.get("x_columns", []))
        if isinstance(effective_data.get("x_columns"), list)
        else None
    )

    data = results.get("data")
    if not isinstance(data, dict) or set(data) != {"path", "n_initial", "x_columns", "y_columns"}:
        errors.append("data must hold exactly path, n_initial, x_columns, y_columns")
    else:
        for field in ("path", "n_initial", "x_columns", "y_columns"):
            if data.get(field) != effective_data.get(field):
                errors.append(f"data.{field} disagrees with run_meta.config.effective.data.{field}")

    initial = results.get("initial")
    if initial is None and failed:
        initial = {}
    elif not isinstance(initial, dict):
        errors.append("initial must be a JSON object")
        initial = {}
    initial_n = None
    if initial:
        if not isinstance(initial.get("n"), int) or initial.get("n", 0) < 1:
            errors.append("initial.n must be a positive integer")
        else:
            initial_n = initial["n"]
        if not _is_number(initial.get("best_so_far")):
            errors.append("initial.best_so_far must be a number")

    iterations = results.get("iterations")
    if not isinstance(iterations, list):
        errors.append("iterations must be an array")
        iterations = []
    running_best = initial.get("best_so_far")
    maximise = True
    if isinstance(effective_data, dict):
        directions = effective_data.get("y_direction")
        if isinstance(directions, list) and directions:
            maximise = directions[0] == "maximize"
    observations = 0
    proposals = 0
    for index, item in enumerate(iterations, start=1):
        if not isinstance(item, dict):
            errors.append(f"iterations[{index - 1}] must be a JSON object")
            continue
        if set(item) != {"iteration", "proposals", "observations", "best_so_far", "wall_time_s"}:
            errors.append(
                f"iterations[{index - 1}] must hold exactly iteration, proposals, "
                "observations, best_so_far, wall_time_s"
            )
        if item.get("iteration") != index:
            errors.append(f"iterations[{index - 1}].iteration must be {index}")
        if not _is_number(item.get("wall_time_s")) or item.get("wall_time_s", -1) < 0:
            errors.append(f"iterations[{index - 1}].wall_time_s must be a non-negative number")
        batch = item.get("proposals")
        values = item.get("observations")
        if not isinstance(batch, list) or not batch:
            errors.append(f"iterations[{index - 1}].proposals must be a non-empty array")
            continue
        if dimension is not None and not all(_is_point(point, dimension) for point in batch):
            errors.append(
                f"iterations[{index - 1}].proposals must hold one {dimension}-d point per entry"
            )
        if not isinstance(values, list) or len(values) != len(batch):
            errors.append(f"iterations[{index - 1}].observations must align with proposals")
            continue
        proposals += len(batch)
        for position, value in enumerate(values):
            if value is None:
                continue
            if not _is_number(value):
                errors.append(
                    f"iterations[{index - 1}].observations[{position}] must be a number or null"
                )
                continue
            observations += 1
            if running_best is not None:
                running_best = max(running_best, value) if maximise else min(running_best, value)
        if not _is_number(item.get("best_so_far")):
            errors.append(f"iterations[{index - 1}].best_so_far must be a number")
        elif running_best is not None and abs(item["best_so_far"] - running_best) > 1e-9:
            errors.append(
                f"iterations[{index - 1}].best_so_far does not match the observed trajectory"
            )
        if meta.get("mode") == "propose" and any(value is not None for value in values):
            errors.append(f"propose mode must not report observations (iteration {index})")
        if (
            meta.get("mode") == "optimize"
            and meta.get("status") == "completed"
            and any(value is None for value in values)
        ):
            errors.append(f"optimize mode must report every observation (iteration {index})")

    final = results.get("final")
    if final is None and failed:
        final = {}
    elif not isinstance(final, dict):
        errors.append("final must be a JSON object")
        final = {}
    if final:
        expected_final = {
            "best_so_far",
            "best_iteration",
            "best_x",
            "recommended",
            "n_observations",
            "n_proposed",
            "stopped_reason",
        }
        if set(final) != expected_final:
            errors.append(f"final must hold exactly {', '.join(sorted(expected_final))}")
        if not _is_number(final.get("best_so_far")):
            errors.append("final.best_so_far must be a number")
        elif running_best is not None and abs(final["best_so_far"] - running_best) > 1e-9:
            errors.append("final.best_so_far does not match the observed trajectory")
        if not isinstance(final.get("best_iteration"), int) or isinstance(
            final.get("best_iteration"), bool
        ):
            errors.append("final.best_iteration must be an integer")
        if final.get("n_observations") != (initial_n or 0) + observations:
            errors.append("final.n_observations must equal the initial rows plus evaluated points")
        if final.get("n_proposed") != proposals:
            errors.append("final.n_proposed must equal the number of proposed points")
        if not (final.get("stopped_reason") is None or isinstance(final.get("stopped_reason"), str)):
            errors.append("final.stopped_reason must be null or a string")
        for field in ("recommended", "best_x"):
            value = final.get(field)
            if value is None:
                continue
            if dimension is not None and not _is_point(value, dimension):
                errors.append(f"final.{field} must be a {dimension}-d point or null")

    metrics = results.get("metrics")
    if metrics is None and failed:
        metrics = {}
    elif not isinstance(metrics, dict):
        errors.append("metrics must be a JSON object")
        metrics = {}
    if metrics:
        expected_metrics = {
            "best_so_far",
            "best_iteration",
            "evaluations",
            "target",
            "target_reached",
            "time_to_target",
        }
        if set(metrics) != expected_metrics:
            errors.append(f"metrics must hold exactly {', '.join(sorted(expected_metrics))}")
        else:
            if _is_number(metrics.get("best_so_far")) and _is_number(final.get("best_so_far")):
                if abs(metrics["best_so_far"] - final["best_so_far"]) > 1e-9:
                    errors.append("metrics.best_so_far must equal final.best_so_far")
            if metrics.get("evaluations") != observations:
                errors.append("metrics.evaluations must equal the number of evaluated points")
            if metrics.get("best_iteration") != final.get("best_iteration"):
                errors.append("metrics.best_iteration must equal final.best_iteration")
            target = metrics.get("target")
            reached = metrics.get("target_reached")
            if target is None:
                if reached is not None or metrics.get("time_to_target") is not None:
                    errors.append("metrics.target_reached and time_to_target must be null without a target")
            elif reached is not None and _is_number(final.get("best_so_far")):
                expected_reached = (
                    final["best_so_far"] >= target if maximise else final["best_so_far"] <= target
                )
                if reached != expected_reached:
                    errors.append("metrics.target_reached disagrees with final.best_so_far")
                if reached and metrics.get("time_to_target") is None:
                    errors.append("a reached target must record metrics.time_to_target")
                if not reached and metrics.get("time_to_target") is not None:
                    errors.append("an unreached target must not record metrics.time_to_target")
    return errors


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", required=True, type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        results = json.loads(args.results.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Invalid results JSON: {exc}", file=sys.stderr)
        return 1
    errors = validate_results(results)
    if errors:
        print("\n".join(f"- {error}" for error in errors), file=sys.stderr)
        return 1
    print(f"Valid results: {args.results}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
