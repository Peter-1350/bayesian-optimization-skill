"""Match surrogate/acquisition candidates from profile features (schema 3.0)."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_SURROGATE_MATRIX_PATH = (
    ROOT_DIR
    / "knowledge"
    / "botorch-tool"
    / "surrogate-models"
    / "surrogate_model_matrix.json"
)
DEFAULT_ACQUISITION_MATRIX_PATH = (
    ROOT_DIR
    / "knowledge"
    / "botorch-tool"
    / "acquisition-functions"
    / "acquisition_function_matrix.json"
)
MATCHER_VERSION = "2"

try:
    from .validate_profile import validate_profile
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from validate_profile import validate_profile


def load_json(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def recorded_path(path: Path) -> str:
    """Store a portable path: relative to the skill root when inside it."""
    try:
        return path.resolve().relative_to(ROOT_DIR).as_posix()
    except ValueError:
        return str(path.resolve())


def matrix_meta(path: Path, matrix: dict) -> dict:
    return {
        "path": recorded_path(path),
        "schema_version": matrix.get("schema_version"),
        "sha256": file_sha256(path),
    }


def match_role_entries(role_name: str, role_profile: dict, matrix: dict) -> dict:
    require = role_profile.get("require", [])
    forbid = role_profile.get("forbid", [])
    prefer = role_profile.get("prefer", [])
    catalog = matrix.get("feature_catalog", {})

    entries_key = "models" if role_name == "surrogate" else "functions"
    prerequisites = [
        name
        for name, meta in catalog.items()
        if meta.get("class") == "prerequisite"
    ]

    matched = []
    for entry in matrix.get(entries_key, []):
        features = entry.get("feature_vector", {})
        if any(features.get(feature, 0) != 1 for feature in require):
            continue
        if any(features.get(feature, 0) == 1 for feature in forbid):
            continue
        prefer_hits = [feature for feature in prefer if features.get(feature, 0) == 1]
        matched.append(
            {
                "name": entry.get("name"),
                "score": len(prefer_hits),
                "prefer_hits": prefer_hits,
                "prerequisites": [name for name in prerequisites if features.get(name, 0) == 1],
            }
        )

    matched.sort(key=lambda item: (-item["score"], item["name"]))
    score_rank: dict[int, int] = {}
    for item in matched:
        item["tie_group"] = score_rank.setdefault(item["score"], len(score_rank))

    return {
        "require": require,
        "forbid": forbid,
        "prefer": prefer,
        "matches": matched,
        "match_count": len(matched),
    }


def match_candidates(
    profile_path: Path,
    output_path: Path | None = None,
    surrogate_matrix_path: Path | None = None,
    acquisition_matrix_path: Path | None = None,
    knowledge_root: Path | None = None,
) -> Path:
    profile_path = profile_path.resolve()
    if output_path is None:
        output_path = profile_path.parent / "candidate.json"
    output_path = output_path.resolve()

    surrogate_matrix_path = (
        surrogate_matrix_path or DEFAULT_SURROGATE_MATRIX_PATH
    ).resolve()
    acquisition_matrix_path = (
        acquisition_matrix_path or DEFAULT_ACQUISITION_MATRIX_PATH
    ).resolve()
    knowledge_root = knowledge_root or surrogate_matrix_path.parents[1]

    profile = load_json(profile_path)
    errors = validate_profile(profile, knowledge_root)
    if errors:
        raise ValueError(
            "profile failed validation, refusing to match:\n"
            + "\n".join(f"- {error}" for error in errors)
        )

    surrogate_matrix = load_json(surrogate_matrix_path)
    acquisition_matrix = load_json(acquisition_matrix_path)

    results = {
        "candidate_meta": {
            "generated_at": datetime.now().strftime("%Y-%m-%d"),
            "matcher_version": MATCHER_VERSION,
            "profile": {
                "path": recorded_path(profile_path),
                "sha256": file_sha256(profile_path),
            },
            "matrices": {
                "surrogate": matrix_meta(surrogate_matrix_path, surrogate_matrix),
                "acquisition": matrix_meta(acquisition_matrix_path, acquisition_matrix),
            },
        },
        "surrogate": match_role_entries(
            "surrogate", profile["surrogate"], surrogate_matrix
        ),
        "acquisition": match_role_entries(
            "acquisition", profile["acquisition"], acquisition_matrix
        ),
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        json.dump(results, handle, ensure_ascii=False, indent=2)

    return output_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Match surrogate/acquisition candidates from profile features."
    )
    parser.add_argument("--profile", required=True, help="Path to profile.json")
    parser.add_argument(
        "--output",
        help="Output path for candidate.json (default: same dir as profile)",
    )
    parser.add_argument("--surrogate-matrix", help="Path to surrogate_model_matrix.json")
    parser.add_argument(
        "--acquisition-matrix", help="Path to acquisition_function_matrix.json"
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        match_candidates(
            profile_path=Path(args.profile),
            output_path=Path(args.output) if args.output else None,
            surrogate_matrix_path=(
                Path(args.surrogate_matrix) if args.surrogate_matrix else None
            ),
            acquisition_matrix_path=(
                Path(args.acquisition_matrix) if args.acquisition_matrix else None
            ),
        )
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"Matching failed: {exc}", file=sys.stderr)
        return 1
    print(f"Wrote candidate output: {args.output or 'beside the profile'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
