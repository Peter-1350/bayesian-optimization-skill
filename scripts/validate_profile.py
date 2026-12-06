"""Validate a BO profile against the copied matrices (schema 3.0)."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path
from typing import Any


SKILL_ROOT = Path(__file__).resolve().parents[1]
KNOWLEDGE_ROOT = SKILL_ROOT / "knowledge" / "botorch-tool"

BUCKETS = ("require", "forbid", "prefer")
CLASSES = ("data", "property", "prerequisite")
ALLOWED_CLASSES = {
    "require": {"data", "property"},
    "forbid": {"data", "property", "prerequisite"},
    "prefer": {"property"},
}
ROLES = (
    ("surrogate", "surrogate-models/surrogate_model_matrix.json", "models"),
    ("acquisition", "acquisition-functions/acquisition_function_matrix.json", "functions"),
)


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_matrix(role: str, knowledge_root: Path) -> tuple[dict, dict[str, dict]]:
    """Return (matrix, feature_catalog) for a role."""
    for name, relative, _ in ROLES:
        if name == role:
            matrix = load_json(knowledge_root / relative)
            return matrix, matrix["feature_catalog"]
    raise KeyError(role)


def _check_meta(meta: Any, errors: list[str]) -> None:
    if not isinstance(meta, dict):
        errors.append("profile_meta must be a JSON object")
        return
    expected = {"schema_version", "name", "generated_from", "generated_at"}
    missing = expected - set(meta)
    extra = set(meta) - expected
    if missing:
        errors.append(f"profile_meta is missing: {', '.join(sorted(missing))}")
    if extra:
        errors.append(f"profile_meta has unexpected keys: {', '.join(sorted(extra))}")
    for field in sorted(expected):
        if not isinstance(meta.get(field), str) or not meta[field].strip():
            errors.append(f"profile_meta.{field} must be a non-empty string")
    if meta.get("schema_version") != "3.0":
        errors.append('profile_meta.schema_version must be "3.0"')
    generated_at = meta.get("generated_at")
    if isinstance(generated_at, str) and meta.get("schema_version") == "3.0":
        try:
            date.fromisoformat(generated_at)
        except ValueError:
            errors.append("profile_meta.generated_at must use YYYY-MM-DD format")


def validate_profile(profile: Any, knowledge_root: Path = KNOWLEDGE_ROOT) -> list[str]:
    errors: list[str] = []
    if not isinstance(profile, dict):
        return ["profile root must be a JSON object"]

    expected_top_level = {"profile_meta", "surrogate", "acquisition"}
    missing = expected_top_level - set(profile)
    extra = set(profile) - expected_top_level
    if missing:
        errors.append(f"missing top-level keys: {', '.join(sorted(missing))}")
    if extra:
        errors.append(f"unexpected top-level keys: {', '.join(sorted(extra))}")
    _check_meta(profile.get("profile_meta"), errors)

    for role, _, entries_key in ROLES:
        try:
            matrix, catalog = load_matrix(role, knowledge_root)
        except (OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
            errors.append(f"cannot load the {role} feature catalog: {exc}")
            continue

        value = profile.get(role)
        if not isinstance(value, dict):
            errors.append(f"{role} must be a JSON object")
            continue
        role_errors = _check_role(role, value, catalog, matrix.get(entries_key, []))
        errors.extend(role_errors)
    return errors


def _check_role(role: str, value: dict, catalog: dict[str, dict], entries: list[dict]) -> list[str]:
    errors: list[str] = []
    extra_keys = set(value) - set(BUCKETS)
    if extra_keys:
        errors.append(f"{role} has unexpected keys: {', '.join(sorted(extra_keys))}")
    missing_keys = set(BUCKETS) - set(value)
    if missing_keys:
        errors.append(f"{role} is missing buckets: {', '.join(sorted(missing_keys))}")

    buckets: dict[str, list[str]] = {}
    for bucket in BUCKETS:
        features = value.get(bucket)
        if not isinstance(features, list) or not all(isinstance(item, str) for item in features):
            errors.append(f"{role}.{bucket} must be an array of strings")
            continue
        buckets[bucket] = features
        if len(features) != len(set(features)):
            errors.append(f"{role}.{bucket} contains duplicate features")
        unknown = sorted(set(features) - set(catalog))
        if unknown:
            errors.append(f"{role}.{bucket} contains unknown features: {', '.join(unknown)}")
        wrong_class = sorted(
            feature
            for feature in set(features) & set(catalog)
            if catalog[feature]["class"] not in ALLOWED_CLASSES[bucket]
        )
        if wrong_class:
            described = ", ".join(f"{f} ({catalog[f]['class']})" for f in wrong_class)
            allowed = ", ".join(sorted(ALLOWED_CLASSES[bucket]))
            errors.append(f"{role}.{bucket} only accepts {allowed} features, got: {described}")

    if len(buckets) == len(BUCKETS):
        pairs = (("require", "forbid"), ("require", "prefer"), ("forbid", "prefer"))
        for left, right in pairs:
            overlap = sorted(set(buckets[left]) & set(buckets[right]))
            if overlap:
                errors.append(
                    f"{role} features in both {left} and {right}: {', '.join(overlap)}"
                )
        if not buckets["require"] and not buckets["forbid"]:
            errors.append(
                f"{role} needs at least one require or forbid feature; "
                "an empty hard filter would accept every entry in the matrix"
            )

    if "require" in buckets:
        coverage = {
            feature: sum(1 for entry in entries if entry["feature_vector"].get(feature) == 1)
            for feature in buckets["require"]
            if feature in catalog
        }
        unsatisfiable = sorted(feature for feature, count in coverage.items() if count == 0)
        if unsatisfiable:
            errors.append(
                f"{role}.require is unsatisfiable (no matrix entry satisfies it): "
                f"{', '.join(unsatisfiable)}"
            )
    return errors


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, type=Path, help="Path to profile.json")
    parser.add_argument(
        "--knowledge-root",
        type=Path,
        default=KNOWLEDGE_ROOT,
        help="Path to the copied knowledge/botorch-tool directory",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        profile = load_json(args.profile)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Invalid profile JSON: {exc}", file=sys.stderr)
        return 1
    errors = validate_profile(profile, args.knowledge_root)
    if errors:
        print("\n".join(f"- {error}" for error in errors), file=sys.stderr)
        return 1
    print(f"Valid profile: {args.profile}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
