"""Validate candidate.json against its profile and the copied matrices."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path
from typing import Any

try:
    from .match_components import (
        DEFAULT_ACQUISITION_MATRIX_PATH,
        DEFAULT_SURROGATE_MATRIX_PATH,
        MATCHER_VERSION,
        file_sha256,
        load_json,
        match_role_entries,
    )
except ImportError:
    from match_components import (
        DEFAULT_ACQUISITION_MATRIX_PATH,
        DEFAULT_SURROGATE_MATRIX_PATH,
        MATCHER_VERSION,
        file_sha256,
        load_json,
        match_role_entries,
    )


def _check_meta(meta: Any, profile_path: Path, matrices: dict, errors: list[str]) -> None:
    if not isinstance(meta, dict):
        errors.append("candidate_meta must be a JSON object")
        return
    expected = {"generated_at", "matcher_version", "profile", "matrices"}
    missing = expected - set(meta)
    extra = set(meta) - expected
    if missing:
        errors.append(f"candidate_meta is missing: {', '.join(sorted(missing))}")
    if extra:
        errors.append(f"candidate_meta has unexpected keys: {', '.join(sorted(extra))}")
    if meta.get("matcher_version") != MATCHER_VERSION:
        errors.append(f"candidate_meta.matcher_version must be {MATCHER_VERSION!r}")
    generated_at = meta.get("generated_at")
    if not isinstance(generated_at, str) or not generated_at.strip():
        errors.append("candidate_meta.generated_at must be a non-empty string")
    else:
        try:
            date.fromisoformat(generated_at)
        except ValueError:
            errors.append("candidate_meta.generated_at must use YYYY-MM-DD format")

    recorded_profile = meta.get("profile")
    if not isinstance(recorded_profile, dict):
        errors.append("candidate_meta.profile must be a JSON object")
    else:
        if not isinstance(recorded_profile.get("path"), str) or not recorded_profile["path"].strip():
            errors.append("candidate_meta.profile.path must be a non-empty string")
        if recorded_profile.get("sha256") != file_sha256(profile_path):
            errors.append(
                "candidate_meta.profile.sha256 does not match the profile used for validation"
            )

    recorded_matrices = meta.get("matrices")
    if not isinstance(recorded_matrices, dict):
        errors.append("candidate_meta.matrices must be a JSON object")
        return
    for role, matrix_path in matrices.items():
        entry = recorded_matrices.get(role)
        if not isinstance(entry, dict):
            errors.append(f"candidate_meta.matrices.{role} must be a JSON object")
            continue
        if entry.get("sha256") != file_sha256(matrix_path):
            errors.append(
                f"candidate_meta.matrices.{role}.sha256 does not match the matrix used for validation"
            )
        if entry.get("schema_version") != load_json(matrix_path).get("schema_version"):
            errors.append(
                f"candidate_meta.matrices.{role}.schema_version does not match the matrix"
            )
        if not isinstance(entry.get("path"), str) or not entry["path"].strip():
            errors.append(f"candidate_meta.matrices.{role}.path must be a non-empty string")


def validate_candidate(
    candidate: Any,
    profile: Any,
    profile_path: Path,
    surrogate_matrix_path: Path = DEFAULT_SURROGATE_MATRIX_PATH,
    acquisition_matrix_path: Path = DEFAULT_ACQUISITION_MATRIX_PATH,
) -> list[str]:
    errors: list[str] = []
    if not isinstance(candidate, dict):
        return ["candidate root must be a JSON object"]
    if not isinstance(profile, dict):
        return ["profile root must be a JSON object"]

    expected_top_level = {"candidate_meta", "surrogate", "acquisition"}
    if set(candidate) != expected_top_level:
        errors.append(
            "candidate top-level keys must be exactly candidate_meta, surrogate, acquisition"
        )

    matrices = {
        "surrogate": Path(surrogate_matrix_path),
        "acquisition": Path(acquisition_matrix_path),
    }
    try:
        _check_meta(candidate.get("candidate_meta"), Path(profile_path), matrices, errors)
    except OSError as exc:
        return errors + [f"cannot read files referenced by candidate_meta: {exc}"]

    try:
        loaded = {role: load_json(path) for role, path in matrices.items()}
    except (OSError, json.JSONDecodeError) as exc:
        return errors + [f"cannot load component matrices: {exc}"]

    for role, matrix in loaded.items():
        role_profile = profile.get(role)
        actual = candidate.get(role)
        if not isinstance(role_profile, dict):
            errors.append(f"profile.{role} must be a JSON object")
            continue
        if not isinstance(actual, dict):
            errors.append(f"candidate.{role} must be a JSON object")
            continue
        expected = match_role_entries(role, role_profile, matrix)
        if actual != expected:
            errors.append(
                f"candidate.{role} does not match deterministic matcher output for this profile and matrix"
            )
    return errors


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True, type=Path, help="Path to candidate.json")
    parser.add_argument("--profile", required=True, type=Path, help="Path to profile.json")
    parser.add_argument(
        "--surrogate-matrix",
        type=Path,
        default=DEFAULT_SURROGATE_MATRIX_PATH,
        help="Path to surrogate_model_matrix.json",
    )
    parser.add_argument(
        "--acquisition-matrix",
        type=Path,
        default=DEFAULT_ACQUISITION_MATRIX_PATH,
        help="Path to acquisition_function_matrix.json",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        candidate = load_json(args.candidate)
        profile = load_json(args.profile)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Invalid candidate/profile JSON: {exc}", file=sys.stderr)
        return 1
    errors = validate_candidate(
        candidate,
        profile,
        args.profile,
        args.surrogate_matrix,
        args.acquisition_matrix,
    )
    if errors:
        print("\n".join(f"- {error}" for error in errors), file=sys.stderr)
        return 1
    print(f"Valid candidate output: {args.candidate}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
