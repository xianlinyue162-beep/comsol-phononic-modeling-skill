#!/usr/bin/env python3
"""Validate claim dependencies in a COMSOL phononic-modeling stage contract."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any, Iterable


SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")
STATUSES = {
    "PLANNED",
    "PREPARED_NOT_RUN",
    "BUILT_NOT_MESHED",
    "MESHED_NOT_SOLVED",
    "SOLVED_NOT_EXTRACTED",
    "EXTRACTED_UNVALIDATED",
    "VALIDATED_WITH_SCOPE",
    "PHYSICS_FAIL",
    "BLOCKED",
    "FINALLY_ACCEPTED",
}
PERMISSION_KEYS = {
    "diagnostic",
    "model_build",
    "model_save",
    "mesh",
    "solve",
    "image_export",
    "final_acceptance",
    "special_solver",
}
EXECUTION_BOOL_KEYS = {
    "model_built",
    "geometry_guard_pass",
    "model_saved",
    "build_reopen_verified",
    "mesh_completed",
    "mesh_quality_pass",
    "mesh_convergence_pass",
    "solve_started",
    "solve_completed",
    "results_extracted",
    "final_model_saved",
    "final_reopen_verified",
}
FE_BOOL_KEYS = {
    "mode_identity_checked",
    "dof_mapping_verified",
    "vector_field_crosscheck_pass",
    "inner_product_verified",
    "strict_projector_completed",
    "projector_gates_pass",
    "eigenvector_tracking_completed",
    "effective_operator_comparison_completed",
    "mode_count_convergence_pass",
}
PHYSICS_BOOL_KEYS = {
    "dispersion_comparison_completed",
    "static_wsl_observed",
    "transient_solve_completed",
    "native_fe_projection_completed",
    "remote_band_leakage_gate_pass",
    "time_step_convergence_pass",
    "invariant_computed",
    "boundary_evidence_pass",
    "finite_size_convergence_pass",
}
CLAIM_BOOL_KEYS = {
    "geometry_ready",
    "dispersion_supported",
    "static_wsl_supported",
    "native_transient_field_solved",
    "operator_reproduction_proven",
    "dynamic_lzt_proven",
    "bulk_topology_proven",
    "bulk_boundary_correspondence_proven",
    "final_acceptance",
}


def nested(data: dict[str, Any], dotted: str, default: Any = None) -> Any:
    value: Any = data
    for key in dotted.split("."):
        if not isinstance(value, dict) or key not in value:
            return default
        value = value[key]
    return value


def require_dependencies(
    data: dict[str, Any],
    trigger: str,
    requirements: Iterable[str],
    errors: list[str],
) -> None:
    if nested(data, trigger) is not True:
        return
    for requirement in requirements:
        if nested(data, requirement) is not True:
            errors.append(f"{trigger}=true requires {requirement}=true")


def check_bool_fields(
    section_name: str,
    section: Any,
    keys: set[str],
    errors: list[str],
) -> None:
    if not isinstance(section, dict):
        errors.append(f"{section_name} must be an object")
        return
    for key in sorted(keys):
        if key not in section:
            errors.append(f"missing {section_name}.{key}")
        elif not isinstance(section[key], bool):
            errors.append(f"{section_name}.{key} must be boolean")


def resolve_artifact_path(contract_path: Path, raw_path: str) -> Path:
    candidate = Path(raw_path)
    if candidate.is_absolute():
        return candidate
    return (contract_path.parent / candidate).resolve()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def validate_artifacts(
    data: dict[str, Any],
    contract_path: Path,
    check_files: bool,
    errors: list[str],
    warnings: list[str],
) -> None:
    artifacts = data.get("artifacts")
    if not isinstance(artifacts, list):
        errors.append("artifacts must be an array")
        return

    for index, artifact in enumerate(artifacts):
        prefix = f"artifacts[{index}]"
        if not isinstance(artifact, dict):
            errors.append(f"{prefix} must be an object")
            continue
        status = artifact.get("status")
        if status not in {"valid", "diagnostic_only", "superseded", "invalid"}:
            errors.append(f"{prefix}.status must be valid, diagnostic_only, superseded, or invalid")
        used = artifact.get("used_for_claim", False)
        if not isinstance(used, bool):
            errors.append(f"{prefix}.used_for_claim must be boolean")
        if used and status in {"invalid", "superseded"}:
            errors.append(f"{prefix} is {status} but used_for_claim=true")

        expected_hash = artifact.get("sha256")
        if expected_hash is not None and not (
            isinstance(expected_hash, str) and SHA256_RE.fullmatch(expected_hash)
        ):
            errors.append(f"{prefix}.sha256 must be null or 64 hexadecimal characters")

        raw_path = artifact.get("path")
        if check_files and used:
            if not isinstance(raw_path, str) or not raw_path.strip():
                errors.append(f"{prefix}.path is required when --check-files and used_for_claim=true")
                continue
            resolved = resolve_artifact_path(contract_path, raw_path)
            if not resolved.is_file():
                errors.append(f"{prefix}.path does not exist: {resolved}")
                continue
            expected_size = artifact.get("size_bytes")
            if expected_size is not None and expected_size != resolved.stat().st_size:
                errors.append(
                    f"{prefix}.size_bytes={expected_size} does not match {resolved.stat().st_size}"
                )
            if expected_hash is not None:
                actual_hash = sha256_file(resolved)
                if actual_hash != expected_hash.upper():
                    errors.append(
                        f"{prefix}.sha256={expected_hash.upper()} does not match {actual_hash}"
                    )
        elif check_files and isinstance(raw_path, str) and raw_path.strip():
            resolved = resolve_artifact_path(contract_path, raw_path)
            if not resolved.exists():
                warnings.append(f"{prefix}.path is not present: {resolved}")


def validate_contract(
    data: Any,
    contract_path: Path,
    check_files: bool = False,
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(data, dict):
        return ["contract root must be a JSON object"], warnings

    for key in (
        "schema_version",
        "stage_id",
        "project",
        "scope",
        "permissions",
        "execution",
        "solver_gate",
        "fe_validation",
        "physics_validation",
        "claims",
        "artifacts",
        "invalid_artifacts",
        "blockers",
        "decision",
    ):
        if key not in data:
            errors.append(f"missing top-level field: {key}")

    if data.get("schema_version") != "1.0":
        errors.append("schema_version must equal '1.0'")
    if not isinstance(data.get("stage_id"), str) or not data.get("stage_id", "").strip():
        errors.append("stage_id must be a non-empty string")

    project = data.get("project")
    if not isinstance(project, dict):
        errors.append("project must be an object")
    elif project.get("formal_dimension") != 3:
        errors.append("project.formal_dimension must equal 3 for a formal deliverable")

    permissions = data.get("permissions")
    if not isinstance(permissions, dict):
        errors.append("permissions must be an object")
    else:
        for key in sorted(PERMISSION_KEYS):
            if key not in permissions:
                errors.append(f"missing permissions.{key}")
            elif permissions[key] is not None and not isinstance(permissions[key], bool):
                errors.append(f"permissions.{key} must be boolean or null")

    check_bool_fields("execution", data.get("execution"), EXECUTION_BOOL_KEYS, errors)
    check_bool_fields("fe_validation", data.get("fe_validation"), FE_BOOL_KEYS, errors)
    check_bool_fields(
        "physics_validation", data.get("physics_validation"), PHYSICS_BOOL_KEYS, errors
    )
    check_bool_fields("claims", data.get("claims"), CLAIM_BOOL_KEYS, errors)

    require_dependencies(
        data,
        "execution.model_built",
        ("permissions.model_build",),
        errors,
    )
    require_dependencies(
        data,
        "execution.model_saved",
        ("execution.model_built", "permissions.model_save"),
        errors,
    )
    require_dependencies(
        data,
        "execution.build_reopen_verified",
        ("execution.model_saved",),
        errors,
    )
    require_dependencies(
        data,
        "execution.mesh_completed",
        ("execution.model_built", "execution.geometry_guard_pass", "permissions.mesh"),
        errors,
    )
    require_dependencies(
        data,
        "execution.mesh_quality_pass",
        ("execution.mesh_completed",),
        errors,
    )
    require_dependencies(
        data,
        "execution.mesh_convergence_pass",
        ("execution.mesh_quality_pass",),
        errors,
    )
    require_dependencies(
        data,
        "execution.solve_started",
        ("execution.mesh_completed", "execution.mesh_quality_pass", "permissions.solve"),
        errors,
    )
    require_dependencies(
        data,
        "execution.solve_completed",
        ("execution.solve_started",),
        errors,
    )
    if nested(data, "execution.final_model_saved") is True:
        if nested(data, "permissions.model_save") is not True:
            errors.append(
                "execution.final_model_saved=true requires permissions.model_save=true"
            )
        if not (
            nested(data, "execution.model_built") is True
            or nested(data, "execution.solve_completed") is True
        ):
            errors.append(
                "execution.final_model_saved=true requires a built or solved model"
            )
    require_dependencies(
        data,
        "execution.final_reopen_verified",
        ("execution.final_model_saved",),
        errors,
    )

    if nested(data, "execution.results_extracted") is True and nested(
        data, "execution.solve_completed"
    ) is not True:
        mode = nested(data, "scope.mode")
        diagnostic = nested(data, "permissions.diagnostic")
        if mode not in {"readback", "audit", "postprocess"} or diagnostic is not True:
            errors.append(
                "execution.results_extracted=true without a completed solve requires "
                "scope.mode=readback|audit|postprocess and permissions.diagnostic=true"
            )

    backend_actual = nested(data, "execution.backend_actual")
    if isinstance(backend_actual, str) and backend_actual.lower() == "cudss":
        require_dependencies(
            data,
            "solver_gate.cudss_probe_completed",
            ("permissions.special_solver",),
            errors,
        )
        if nested(data, "solver_gate.cudss_probe_completed") is not True:
            errors.append("execution.backend_actual=cudss requires a completed cuDSS probe")
        if nested(data, "solver_gate.mesh_signature_match") is not True:
            errors.append("execution.backend_actual=cudss requires mesh_signature_match=true")
        required = nested(data, "solver_gate.required_device_memory_bytes")
        free = nested(data, "solver_gate.live_free_device_memory_bytes")
        limit = nested(data, "solver_gate.ratio_limit")
        if not all(isinstance(value, (int, float)) and value >= 0 for value in (required, free)):
            errors.append("cuDSS use requires non-negative required/free memory values")
        elif free == 0:
            errors.append("cuDSS live_free_device_memory_bytes must be greater than zero")
        elif not isinstance(limit, (int, float)) or not 0 < limit <= 1:
            errors.append("solver_gate.ratio_limit must be in (0,1]")
        elif required > limit * free:
            errors.append(
                f"cuDSS required/free ratio {required / free:.6f} exceeds limit {limit:.6f}"
            )
        if str(nested(data, "solver_gate.decision", "")).lower() != "cudss":
            errors.append("execution.backend_actual=cudss requires solver_gate.decision='cudss'")

    require_dependencies(
        data,
        "claims.geometry_ready",
        ("execution.model_built", "execution.geometry_guard_pass"),
        errors,
    )
    require_dependencies(
        data,
        "claims.dispersion_supported",
        (
            "execution.results_extracted",
            "fe_validation.mode_identity_checked",
            "physics_validation.dispersion_comparison_completed",
        ),
        errors,
    )
    require_dependencies(
        data,
        "claims.static_wsl_supported",
        (
            "execution.results_extracted",
            "fe_validation.mode_identity_checked",
            "physics_validation.static_wsl_observed",
        ),
        errors,
    )
    require_dependencies(
        data,
        "claims.native_transient_field_solved",
        (
            "execution.solve_completed",
            "physics_validation.transient_solve_completed",
        ),
        errors,
    )
    require_dependencies(
        data,
        "claims.operator_reproduction_proven",
        (
            "fe_validation.dof_mapping_verified",
            "fe_validation.vector_field_crosscheck_pass",
            "fe_validation.inner_product_verified",
            "fe_validation.strict_projector_completed",
            "fe_validation.projector_gates_pass",
            "fe_validation.eigenvector_tracking_completed",
            "fe_validation.effective_operator_comparison_completed",
            "fe_validation.mode_count_convergence_pass",
            "execution.mesh_convergence_pass",
        ),
        errors,
    )
    require_dependencies(
        data,
        "claims.dynamic_lzt_proven",
        (
            "physics_validation.transient_solve_completed",
            "physics_validation.native_fe_projection_completed",
            "physics_validation.remote_band_leakage_gate_pass",
            "physics_validation.time_step_convergence_pass",
            "fe_validation.strict_projector_completed",
            "fe_validation.projector_gates_pass",
            "execution.mesh_convergence_pass",
        ),
        errors,
    )
    require_dependencies(
        data,
        "claims.bulk_topology_proven",
        (
            "fe_validation.strict_projector_completed",
            "fe_validation.projector_gates_pass",
            "fe_validation.eigenvector_tracking_completed",
            "fe_validation.mode_count_convergence_pass",
            "physics_validation.invariant_computed",
            "execution.mesh_convergence_pass",
        ),
        errors,
    )
    require_dependencies(
        data,
        "claims.bulk_boundary_correspondence_proven",
        (
            "claims.bulk_topology_proven",
            "physics_validation.boundary_evidence_pass",
            "physics_validation.finite_size_convergence_pass",
        ),
        errors,
    )

    blockers = data.get("blockers")
    if not isinstance(blockers, list):
        errors.append("blockers must be an array")
        blockers = []
    invalid_artifacts = data.get("invalid_artifacts")
    if not isinstance(invalid_artifacts, list):
        errors.append("invalid_artifacts must be an array")
        invalid_artifacts = []
    else:
        invalid_paths = {
            item if isinstance(item, str) else item.get("path")
            for item in invalid_artifacts
            if isinstance(item, (str, dict))
        }
        for index, artifact in enumerate(data.get("artifacts", [])):
            if (
                isinstance(artifact, dict)
                and artifact.get("used_for_claim") is True
                and artifact.get("path") in invalid_paths
            ):
                errors.append(
                    f"artifacts[{index}] is listed in invalid_artifacts "
                    "but used_for_claim=true"
                )

    decision = data.get("decision")
    if not isinstance(decision, dict):
        errors.append("decision must be an object")
        decision = {}
    status = decision.get("status")
    if status not in STATUSES:
        errors.append(f"decision.status must be one of: {', '.join(sorted(STATUSES))}")

    any_execution = any(nested(data, f"execution.{key}") is True for key in EXECUTION_BOOL_KEYS)
    any_physics = any(
        nested(data, f"physics_validation.{key}") is True for key in PHYSICS_BOOL_KEYS
    )
    if status == "PREPARED_NOT_RUN" and (any_execution or any_physics):
        errors.append("PREPARED_NOT_RUN cannot contain completed execution/physics flags")

    final_claim = nested(data, "claims.final_acceptance")
    if final_claim is True:
        require_dependencies(
            data,
            "claims.final_acceptance",
            (
                "permissions.final_acceptance",
                "execution.final_reopen_verified",
                "decision.validation_pass",
            ),
            errors,
        )
        acceptance_hash = decision.get("acceptance_manifest_sha256")
        if not (
            isinstance(acceptance_hash, str) and SHA256_RE.fullmatch(acceptance_hash)
        ):
            errors.append(
                "final acceptance requires decision.acceptance_manifest_sha256 "
                "with 64 hexadecimal characters"
            )
        if blockers:
            errors.append("final acceptance requires an empty blockers array")
        substantive = (
            "geometry_ready",
            "dispersion_supported",
            "static_wsl_supported",
            "native_transient_field_solved",
            "operator_reproduction_proven",
            "dynamic_lzt_proven",
            "bulk_topology_proven",
            "bulk_boundary_correspondence_proven",
        )
        if not any(nested(data, f"claims.{key}") is True for key in substantive):
            errors.append("final acceptance requires at least one substantive claim")
        if status != "FINALLY_ACCEPTED":
            errors.append("claims.final_acceptance=true requires status=FINALLY_ACCEPTED")
    elif status == "FINALLY_ACCEPTED":
        errors.append("status=FINALLY_ACCEPTED requires claims.final_acceptance=true")

    validate_artifacts(data, contract_path, check_files, errors, warnings)
    return errors, warnings


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate a COMSOL phononic-modeling stage contract."
    )
    parser.add_argument("contract", type=Path)
    parser.add_argument(
        "--check-files",
        action="store_true",
        help="Verify referenced artifact paths, sizes, and SHA-256 values.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
        help="Emit a machine-readable validation result.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    contract_path = args.contract.resolve()
    try:
        with contract_path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, json.JSONDecodeError) as exc:
        errors = [f"cannot read valid JSON contract: {exc}"]
        warnings: list[str] = []
    else:
        errors, warnings = validate_contract(data, contract_path, args.check_files)

    result = {
        "contract": str(contract_path),
        "validation_pass": not errors,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
    }
    if args.json_output:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("STAGE_CONTRACT_VALIDATION=" + ("PASS" if not errors else "FAIL"))
        for warning in warnings:
            print(f"WARNING: {warning}")
        for error in errors:
            print(f"ERROR: {error}")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
