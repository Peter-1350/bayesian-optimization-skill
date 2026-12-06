"""Validate a runner results.json against the run contract (schema 1)."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

try:
    from .run_bo import validate_config
except ImportError:
    from run_bo import validate_config

SCHEMA = 1
MODES = {"propose", "optimize"}
STATUSES = {"completed", "failed"}
DIRECTIONS = {"maximize", "minimize"}
SHA256 = re.compile(r"^[0-9a-f]{64}$")


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_point(value: Any, dimension: int) -> bool:
    return (
        isinstance(value, list)
        and len(value) == dimension
        and all(_is_number(item) for item in value)
    )


def validate_results(results: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(results, dict):
        return ["results root must be a JSON object"]

    expected = {"run_meta", "data", "objective", "initial", "iterations", "final"}
    missing = expected - set(results)
    extra = set(results) - expected
    if missing:
        errors.append(f"results is missing: {', '.join(sorted(missing))}")
    if extra:
        errors.append(f"results has unexpected keys: {', '.join(sorted(extra))}")

    meta = results.get("run_meta")
    if not isinstance(meta, dict):
        return errors + ["run_meta must be a JSON object"]
    if meta.get("schema_version") != SCHEMA:
        errors.append(f"run_meta.schema_version must be {SCHEMA}")
    if not isinstance(meta.get("combo_id"), str) or not meta.get("combo_id", "").strip():
        errors.append("run_meta.combo_id must be a non-empty string")
    if not isinstance(meta.get("seed"), int) or isinstance(meta.get("seed"), bool):
        errors.append("run_meta.seed must be an integer")
    if meta.get("mode") not in MODES:
        errors.append(f"run_meta.mode must be one of {sorted(MODES)}")
    if meta.get("status") not in STATUSES:
        errors.append(f"run_meta.status must be one of {sorted(STATUSES)}")
    if not _is_number(meta.get("wall_time_s")) or meta.get("wall_time_s", -1) < 0:
        errors.append("run_meta.wall_time_s must be a non-negative number")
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
                if effective.get(field) != source:
                    errors.append(f"run_meta.config.effective.{field} disagrees with run_meta.{field}")

    env = meta.get("env")
    if not isinstance(env, dict) or not isinstance(env.get("python"), str):
        errors.append("run_meta.env must hold at least a python version string")

    error_text = meta.get("error")
    if meta.get("status") == "failed":
        if not isinstance(error_text, str) or not error_text.strip():
            errors.append("a failed run must record run_meta.error")
    elif error_text is not None:
        errors.append("run_meta.error must be null unless status is failed")

    objective = results.get("objective")
    if not isinstance(objective, dict) or objective.get("direction") not in DIRECTIONS:
        return errors + [f"objective.direction must be one of {sorted(DIRECTIONS)}"]
    maximise = objective["direction"] == "maximize"

    data = results.get("data")
    dimension = None
    initial_n = None
    if not isinstance(data, dict):
        errors.append("data must be a JSON object")
    else:
        x_columns = data.get("x_columns")
        if not isinstance(x_columns, list) or not x_columns:
            errors.append("data.x_columns must be a non-empty array")
        else:
            dimension = len(x_columns)
        for field in ("path", "y_column"):
            if not isinstance(data.get(field), str) or not data.get(field, "").strip():
                errors.append(f"data.{field} must be a non-empty string")

    failed = meta.get("status") == "failed"
    initial = results.get("initial")
    if initial is None and failed:
        initial = {}
    elif not isinstance(initial, dict):
        errors.append("initial must be a JSON object")
    elif initial:
        if not isinstance(initial.get("n"), int) or initial.get("n", 0) < 1:
            errors.append("initial.n must be a positive integer")
        else:
            initial_n = initial["n"]
        if not _is_number(initial.get("best_so_far")):
            errors.append("initial.best_so_far must be a number")

    iterations = results.get("iterations")
    running_best = initial.get("best_so_far") if isinstance(initial, dict) else None
    observations = 0
    proposals = 0
    if not isinstance(iterations, list):
        errors.append("iterations must be an array")
        iterations = []
    for index, item in enumerate(iterations, start=1):
        if not isinstance(item, dict):
            errors.append(f"iterations[{index - 1}] must be a JSON object")
            continue
        if item.get("iteration") != index:
            errors.append(f"iterations[{index - 1}].iteration must be {index}")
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
                running_best = (
                    max(running_best, value) if maximise else min(running_best, value)
                )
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
    elif final:
        if not _is_number(final.get("best_so_far")):
            errors.append("final.best_so_far must be a number")
        elif running_best is not None and abs(final["best_so_far"] - running_best) > 1e-9:
            errors.append("final.best_so_far does not match the observed trajectory")
        if final.get("n_observations") != (initial_n or 0) + observations:
            errors.append("final.n_observations must equal the initial rows plus evaluated points")
        if final.get("n_proposed") != proposals:
            errors.append("final.n_proposed must equal the number of proposed points")
        for field in ("recommended", "best_x"):
            value = final.get(field)
            if value is None:
                continue
            if dimension is not None and not _is_point(value, dimension):
                errors.append(f"final.{field} must be a {dimension}-d point or null")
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
