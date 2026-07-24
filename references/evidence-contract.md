# Evidence Contract

## Contents

1. Use a fail-closed contract
2. Record permissions
3. Track execution state
4. Track validation and claims
5. Preserve artifacts and invalidation
6. Finalize with a manifest hash
7. Use the bundled tools

## Use a Fail-Closed Contract

Create a stage contract before execution:

```powershell
python scripts/create_stage_contract.py STAGE_ID output\stage_contract.json `
  --model-family MODEL_FAMILY `
  --mode build
```

The template sets all execution, validation, and claim flags false. Change a flag only from a cited artifact.

Use explicit statuses:

```text
PLANNED
PREPARED_NOT_RUN
BUILT_NOT_MESHED
MESHED_NOT_SOLVED
SOLVED_NOT_EXTRACTED
EXTRACTED_UNVALIDATED
VALIDATED_WITH_SCOPE
PHYSICS_FAIL
BLOCKED
FINALLY_ACCEPTED
```

## Record Permissions

Use boolean or null values:

```text
diagnostic
model_build
model_save
mesh
solve
image_export
final_acceptance
special_solver
```

Null means not granted. Record the user/stage authorization in `scope.authorization_evidence`.

The validator rejects:

- a saved model without `model_save=true`;
- a mesh run without `mesh=true`;
- a solve without `solve=true`;
- final acceptance without `final_acceptance=true`;
- cuDSS actual use without `special_solver=true`.

## Track Execution State

Keep separate:

```text
model_built
geometry_guard_pass
model_saved
build_reopen_verified
mesh_completed
mesh_quality_pass
mesh_convergence_pass
solve_started
solve_completed
results_extracted
final_model_saved
final_reopen_verified
```

Require causal order. For example, `solve_completed` requires a complete accepted mesh and an authorized solve. `results_extracted` requires a completed solve unless the contract explicitly identifies existing-data post-processing.

## Track Validation and Claims

Finite-element validation:

```text
mode_identity_checked
dof_mapping_verified
vector_field_crosscheck_pass
inner_product_verified
strict_projector_completed
projector_gates_pass
eigenvector_tracking_completed
effective_operator_comparison_completed
mode_count_convergence_pass
```

Physics validation:

```text
dispersion_comparison_completed
static_wsl_observed
transient_solve_completed
native_fe_projection_completed
remote_band_leakage_gate_pass
invariant_computed
boundary_evidence_pass
finite_size_convergence_pass
```

Claims:

```text
geometry_ready
dispersion_supported
static_wsl_supported
native_transient_field_solved
operator_reproduction_proven
dynamic_lzt_proven
bulk_topology_proven
bulk_boundary_correspondence_proven
final_acceptance
```

The validator enforces key dependencies. Project-specific gates may be stricter.

`native_transient_field_solved` means that a native-FE transient solution exists. It does not imply time-dependent band projection or `dynamic_lzt_proven`.

## Preserve Artifacts and Invalidation

Each artifact entry may contain:

```json
{
  "role": "tracked_band_table",
  "path": "tables/tracked.csv",
  "sha256": "64_HEX_DIGITS",
  "status": "valid",
  "used_for_claim": true
}
```

Use `status` values:

```text
valid
diagnostic_only
superseded
invalid
```

Keep an invalidation marker beside a stale artifact. State the failure reason and replacement. Never delete the marker while the artifact remains.

The validator rejects an invalid/superseded artifact marked `used_for_claim=true`. With `--check-files`, it also checks paths, sizes, and hashes where supplied.

## Finalize With a Manifest Hash

Before final acceptance:

1. Resolve every blocker.
2. Freeze the stage contract and artifact hashes.
3. Set `decision.validation_pass=true`.
4. Compute the acceptance-manifest SHA-256.
5. Embed the hash and final flags only when authorized.
6. Reopen the final MPH with an independent verifier.
7. Verify the embedded hash, model tree, tables, plots, and flags.
8. Keep the verifier read-only.

Final acceptance is invalid when:

- blockers remain;
- invalid artifacts support claims;
- the acceptance hash is absent or malformed;
- the final MPH was not reopened;
- a prerequisite claim is unproven.

## Use the Bundled Tools

Validate:

```powershell
python scripts/validate_stage_contract.py output\stage_contract.json
```

Emit JSON:

```powershell
python scripts/validate_stage_contract.py output\stage_contract.json --json
```

Check referenced files and hashes:

```powershell
python scripts/validate_stage_contract.py output\stage_contract.json --check-files
```

The generic validator protects claim boundaries. Keep project-local geometry, physics, convergence, and acceptance validators as additional gates.
