"""List the feature vocabulary of one role, with class and matrix coverage."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
MATRICES = {
    "surrogate": (
        SKILL_ROOT / "knowledge" / "botorch-tool" / "surrogate-models" / "surrogate_model_matrix.json",
        "models",
    ),
    "acquisition": (
        SKILL_ROOT / "knowledge" / "botorch-tool" / "acquisition-functions" / "acquisition_function_matrix.json",
        "functions",
    ),
}


def list_features(role: str) -> list[tuple[str, str, int, int, str]]:
    path, entries_key = MATRICES[role]
    matrix = json.loads(path.read_text(encoding="utf-8"))
    entries = matrix[entries_key]
    rows = []
    for name, meta in matrix["feature_catalog"].items():
        coverage = sum(1 for entry in entries if entry["feature_vector"].get(name) == 1)
        rows.append((name, meta["class"], coverage, len(entries), meta["description"]))
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--role", choices=sorted(MATRICES), required=True)
    args = parser.parse_args()
    for name, feature_class, coverage, total, description in list_features(args.role):
        print(f"{name} [{feature_class}] {coverage}/{total}\n    {description}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
