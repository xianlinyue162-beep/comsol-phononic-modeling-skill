#!/usr/bin/env python3
"""Create a fail-closed COMSOL phononic-modeling stage contract."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")
SKILL_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_PATH = SKILL_ROOT / "assets" / "stage-contract.template.json"


def load_template() -> dict[str, Any]:
    with TEMPLATE_PATH.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"Template must be a JSON object: {TEMPLATE_PATH}")
    return data


def create_contract(args: argparse.Namespace) -> dict[str, Any]:
    data = load_template()
    data["stage_id"] = args.stage_id
    data["created_at"] = (
        datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    )
    data["project"]["model_family"] = args.model_family
    data["project"]["comsol_version"] = args.comsol_version
    data["project"]["job_directory"] = args.job_directory
    data["project"]["source_model"]["path"] = args.source_model
    data["project"]["source_model"]["sha256"] = args.source_sha256
    data["scope"]["mode"] = args.mode
    data["scope"]["target"] = args.target
    data["scope"]["authorization_evidence"] = args.authorization_evidence
    return data


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Create a fail-closed stage contract from the bundled template."
    )
    parser.add_argument("stage_id", help="Stable stage identifier.")
    parser.add_argument("output", type=Path, help="Output JSON path.")
    parser.add_argument("--model-family")
    parser.add_argument("--comsol-version")
    parser.add_argument("--job-directory")
    parser.add_argument("--source-model")
    parser.add_argument("--source-sha256")
    parser.add_argument(
        "--mode",
        default="readback",
        choices=("readback", "audit", "build", "mesh", "solve", "postprocess", "finalize"),
    )
    parser.add_argument("--target")
    parser.add_argument("--authorization-evidence")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite an existing output contract.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.source_sha256 and not SHA256_RE.fullmatch(args.source_sha256):
        parser.error("--source-sha256 must contain exactly 64 hexadecimal characters")

    output = args.output.resolve()
    if output.exists() and not args.force:
        parser.error(f"output already exists; use --force to replace it: {output}")

    data = create_contract(args)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.write("\n")

    print(f"CREATED_STAGE_CONTRACT={output}")
    print("STATUS=PREPARED_NOT_RUN")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
