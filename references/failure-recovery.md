# Failure Recovery

## Contents

1. Diagnose the actual stage
2. Prefer discriminating tests
3. Recover geometry and selections
4. Recover band and projector workflows
5. Recover transient extraction
6. Handle Windows paths and COMSOL API failures
7. Invalidate bad evidence

## Diagnose the Actual Stage

State what failed:

```text
compile
model build
geometry
selection/readback
mesh
solver configuration
assembly
solve
extraction
tracking/projector
physics gate
save
reopen verification
```

Read the smallest relevant logs and artifacts. Do not rerun a long COMSOL job before identifying the failure class.

## Prefer Discriminating Tests

Use:

- build-only/no-solve readback for geometry;
- isolated module coupons for coupling;
- five k points and two mode counts for a projector;
- one interior and one boundary parameter point for a finite sample;
- 3–5 time frames for nested transient extraction;
- exact finite-H comparison for a ribbon;
- one same-mesh compatibility probe for cuDSS.

Choose a test that can falsify one hypothesis. Avoid broad sweeps that mix geometry, tracking, and solver failures.

## Recover Geometry and Selections

| Symptom | Likely cause | Recovery |
|---|---|---|
| empty material/physics domain | stale selection | rerun geometry and rebuild/read selections |
| wrong periodic faces | numeric IDs or loose box selection | use named source/destination selections and planar/area checks |
| mesh slivers | overlaps, tiny gaps, nearly coincident faces | inspect Boolean policy and minimum-feature guards |
| finite edge modes shift unexpectedly | cropped cross-cell stubs | regenerate canonical missing-neighbor termination |
| route looks connected but guard fails | visual crossing without volume connection | add explicit joint/continuous sweep and contact metric |
| tiled model collides | cross-cell audit missing | inspect 3×3 or equivalent lattice tiling |

Fix the generator and guard, then regenerate derived models and figures. Do not patch only the MPH or only the schematic.

## Recover Band and Projector Workflows

| Symptom | Likely cause | Recovery |
|---|---|---|
| vertical-stripe band plot | all raw modes plotted at every k | use tracked/identified band tables |
| discontinuous branch | fixed raw order | use FE overlap/subspace tracking |
| projection weight outside `[0,1]` | proxy or wrong metric/basis | verify DOFs, metric, Gram matrix, and normalized projector |
| unstable operator terms | ill-conditioned basis or mode contamination | expand/repair reference subspace and run mode-count pilot |
| low frequency error but wrong topology | dispersion-only fit | compute strict FE eigenvectors/projector and invariant |
| full-network term wrong after coupon pass | loading, boundary convention, leakage, probe mapping | decompose the current projected operator before retuning |

Do not call a sampled pressure moment a projector. Do not use frequency convergence as eigenvector convergence.

## Recover Transient Extraction

A solved transient MPH can contain one outer solution object with many inner time levels.

If frames repeat:

1. Stop using the output table.
2. Mark it invalid.
3. Inspect `mphsolinfo`/solution layout.
4. Map actual saved times to inner solution indices.
5. Extract two adjacent frames.
6. Prove physical probe differences.
7. Verify field block, vector length, and coordinate units.
8. Recheck `t=0` projection.

Do not process the full time series until the small diagnostic passes.

## Handle Windows Paths and COMSOL API Failures

For Chinese paths:

- write JSON/CSV/Markdown as UTF-8;
- use ASCII PowerShell variable names on Windows PowerShell 5.1;
- pass paths through explicit arguments or UTF-8 config;
- verify actual file existence and hashes instead of trusting console echo;
- resolve `.mph` files before constructing entrypoints.

For COMSOL API failures:

1. Check local Javadoc, Record Code, or Save as Java.
2. Inspect a nearby working runner.
3. Compile the smallest change.
4. Run geometry/readback before mesh.
5. Run mesh before solve.

Do not guess feature types or property keys.

## Invalidate Bad Evidence

When an artifact is wrong:

1. Keep or quarantine it only if needed for provenance.
2. Add an adjacent `INVALID_DO_NOT_USE` marker.
3. Record the exact failure and discovery date.
4. Set its manifest status to `invalid`.
5. Remove it from every claim dependency.
6. Produce a replacement only after the corrected test passes.

A tooling success can end in `PHYSICS_FAIL`. A completed solve can end in `PROJECTION_UNPROVEN`. Preserve those outcomes honestly.
