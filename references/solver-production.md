# Solver and Production Workflow

## Contents

1. Stage the run
2. Guard active processes and baselines
3. Build and mesh separately
4. Gate cuDSS from the exact mesh
5. Fall back to CPU safely
6. Run checkpoints and verification
7. Record backend evidence

## Stage the Run

Use stage-local directories:

```text
inputs/
model/
tables/
diagnostics/
figures/
logs/
checkpoints/
manifest.json
```

Copy the immutable template into the job directory. Verify its hash before use. Do not write production results into the template directory.

Split phases:

```text
compile
build
reopen-verify-build
mesh
reopen-verify-mesh
compatibility probe
solve/scan
extract
save/checkpoint
reopen-verify-final
```

Make every phase resumable and explicit.

## Guard Active Processes and Baselines

Before opening COMSOL:

1. Inspect active COMSOL, `mphserver`, MATLAB, and relevant Java jobs.
2. Do not terminate user processes.
3. Do not load or overwrite a baseline already open in the GUI.
4. Resolve the actual source MPH; do not assume a historical path.
5. Check RAM, temporary disk, output disk, and license availability.

Use a job-local copy because `mphopen`/`mphload` does not provide a reliable application-level lock contract.

## Build and Mesh Separately

A build-only model should prove:

- formal 3D geometry;
- non-empty selections and correct assignments;
- fixed study/solver/result tree;
- no mesh run unless declared;
- no solve.

A mesh-ready model should prove:

- same model/template lineage;
- geometry and selection readback still valid;
- complete mesh;
- quality gates;
- element/DOF counts and mesh signature;
- no solve unless declared.

Do not call a build or mesh a simulation result.

## Gate cuDSS From the Exact Mesh

Use:

```text
mesh accepted
→ freeze model/mesh signature
→ same-mesh cuDSS compatibility/minimum-memory probe
→ parse the maximum reported minimum device memory
→ query live GPU memory.free immediately before production
→ require required_bytes <= 0.85 * free_bytes
→ require signatures to match
```

If the probe reports multiple minimum values, use the maximum. Record:

```text
probe model hash
mesh signature
probe k/parameter point
requested modes
required bytes
live free bytes
ratio
gate threshold
decision
log path and hash
```

A user memory limit or memory factor does not prove the matrix minimum.

## Fall Back to CPU Safely

Use CPU MUMPS when:

- the estimate is missing;
- the mesh signature differs;
- GPU telemetry fails;
- required memory exceeds the gate;
- compatibility probe fails;
- cuDSS is not authorized.

Then verify host RAM and temporary disk. If CPU resources are also insufficient, stop and reduce model/mesh size or choose a different solver strategy. Do not silently start an unsafe job.

## Run Checkpoints and Verification

For scans:

- use a schema-checked parameter table;
- write a per-point status row;
- checkpoint after bounded blocks;
- flush tables/logs;
- never let jobs share writable artifacts;
- retain failed-point context.

After completion:

1. Verify expected parameter count and no duplicate/missing points.
2. Verify output tables and solution provenance.
3. Save only when authorized.
4. Hash the solved/checkpoint MPH.
5. Reopen the final model independently.
6. Verify tables, datasets, plot groups, and embedded parameters.
7. Ensure the verifier does not save.

## Record Backend Evidence

Keep:

```text
backend_requested
backend_configured
compatibility_probe_passed
backend_actual
matrix_assembly_completed
solve_completed
results_extracted
model_saved
reopen_verified
physics_validation_passed
```

as separate fields. Do not infer one from another.
