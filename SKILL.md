---
name: comsol-phononic-modeling
description: Build, audit, refactor, or validate formal 3D COMSOL phononic-crystal, sonic-crystal, acoustic-metamaterial, elastic-wave, cavity-tube, periodic-wave, or acoustic-topology models. Use for theory-to-geometry/operator mapping, Java template builders, named selections, Bloch/Floquet bands, finite ribbons or supercells, WSL/LZT studies, strict finite-element eigenvector projection, QGT/Wilson/topology evidence, cuDSS/MUMPS production gating, manifests and handoffs, or diagnosis of geometry, band, solver, projection, and claim-boundary failures.
---

# COMSOL Phononic Modeling

## Work From Evidence

Treat the live project as the source of truth. Read the nearest `AGENTS.md`, current-model description, handoff, stage contract, newest manifests, diagnostics, logs, and lightweight tables before proposing or executing work.

Keep these statements distinct:

```text
planned
prepared_not_run
built_not_meshed
meshed_not_solved
solved_not_extracted
extracted_not_validated
validated_with_scope
physics_fail
finally_accepted
```

Never convert one state into another from intent, a plot, a configured backend, or an old summary.

## Establish Scope Before Acting

Record the current authorization:

```text
diagnostic_permission
model_build_permission
model_save_permission
mesh_permission
solve_permission
image_export_permission
final_acceptance_permission
special_solver_permission
```

Do not open, build, mesh, solve, save, export, or finalize a COMSOL model merely because documentation work, inspection, or theory review was requested. Preserve read-only baselines and use job-local copies for every authorized mutation.

Use `scripts/create_stage_contract.py` to create a fail-closed stage contract. Use `scripts/validate_stage_contract.py` before claiming a stage result. See `references/evidence-contract.md`.

## Design From the Research Question

Choose the model family from the observable that must be demonstrated:

| Research target | Primary model |
|---|---|
| Bulk bands or complete gap | 3D periodic unit cell, Eigenfrequency |
| Defect mode, localization, or Q | 3D supercell or finite defect cavity |
| Waveguide or bend loss | 3D finite/periodic waveguide plus ports or radiation treatment |
| TL/STL/IL or attenuation | 3D finite device with physical fluid regions and ports/PML/BEM |
| WSL or static avoided crossing | 3D finite-gradient ribbon with one or more retained periodic directions |
| Dynamic LZT | calibrated static model plus native-FE transient preparation and projection |
| Edge, hinge, or corner evidence | bulk cell plus correctly terminated finite geometry |
| Bulk topology | full eigenvector/projector workflow over the required parameter space |

Define the claim and the falsifying test before drawing geometry. Decompose the target into physical degrees of freedom, onsite terms, coupling modules, boundary conditions, losses, observables, and manufacturing constraints. Record which terms are exact, approximate, calibrated, or unavailable in the chosen physics.

Read `references/model-design-method.md`.

## Keep Formal Models 3D

Create formal deliverables as 3D components:

```java
Model model = ModelUtil.create("Model");
model.component().create("comp1", true);
model.component("comp1").geom().create("geom1", 3);
```

Use 2D coordinates, work planes, sketches, reduced Hamiltonians, ROMs, and cross-section calculations only as inputs or diagnostics. Do not present them as the formal COMSOL model.

Choose the active physics deliberately:

- Use Pressure Acoustics for rigid-wall fluid cavity/duct networks.
- Use Solid Mechanics for volumetric elastic phononic crystals.
- Use Pressure Acoustics + Solid Mechanics + Acoustic–Structure Boundary for coupled fluid-solid models.
- Use PML or BEM only for finite open radiation models, not periodic eigenfrequency cells.
- Use Shell or Beam only as an explicitly labeled reduced comparison.

## Use the Four-Layer Architecture

Separate responsibilities:

```text
deterministic Java model builder
→ fixed read-only MPH template + manifest/readback
→ MATLAB/Python scientific driver and analysis
→ Java/COMSOL Batch production jobs with checkpoints
```

Freeze model-tree tags in the template. Change only parameters during scans. If a change requires creating, deleting, or renaming model nodes, return to the Java builder and version a new template.

Classify parameters before running:

| Parameter class | Required action |
|---|---|
| Bloch vector, frequency shift, requested modes | rerun the fixed study |
| Geometry dimensions, defect position, cavity height, route topology | rebuild Geometry, named selections, and Mesh |
| Mesh sizes | update and rerun the existing Mesh |
| Material or loss parameters | update physics/material state and rerun the required study |
| Model-tree or physics-interface change | generate a new template version |

Read `references/3d-model-architecture.md` for fixed tags, template provenance, and production boundaries.

## Build Geometry That Encodes the Intended Graph

Construct real three-dimensional volumes for cavities, solids, tubes, ligaments, walls, plates, and defects. Preserve cross-cell features that carry physical adjacency across a periodic cut.

Use stable named selections:

| Entity dimension | Use |
|---:|---|
| 3 | fluid/solid/material/PML domains |
| 2 | interfaces, ports, periodic source/destination faces |
| 1 | edges and line integrations |
| 0 | points |

After every geometry rebuild:

1. Run the geometry.
2. Re-resolve every critical selection.
3. Verify non-empty effective entities.
4. Verify periodic-face area, orientation, translation, and pairing.
5. Rebuild the mesh.
6. Reopen and read back the saved model when saving is authorized.

Fail before meshing or solving on disconnected routes, unintended overlap, wrong-domain physics, periodic-face mismatch, zero/sliver features, insufficient clearance, or unmanufacturable dimensions.

Read `references/geometry-selections-and-mesh.md`.

## Map the Target Operator Before Fitting Bands

Start from a checked target:

1. Verify Hermiticity and analytic eigenvalues.
2. Reconstruct the declared Fourier terms numerically.
3. List onsite, same-cell, cross-cell, longer-range, and complex/orbital terms.
4. Map each term to a physical module and a calibration test.
5. Mark terms that a scalar passive pressure field cannot realize directly.

Use cavity resonance for onsite terms and calibrated neck/tube/ligament modules for coupling. Let the Floquet boundary supply translation phase; require the physical module to supply any additional sign or orbital structure.

Do not infer arbitrary complex hopping from a scalar passive acoustic route. Validate a real physical mechanism such as an orbital doublet, circular basis, auxiliary-cavity Schur complement, synthetic dimension, modulation, or other explicitly modeled coupling.

Distinguish:

```text
dispersion resemblance
effective-operator support
strict operator reproduction
topological proof
```

Read `references/theory-to-physical-operator.md`.

## Validate Periodic Bands in Layers

Define the Bravais lattice, reciprocal coordinates, high-symmetry points, path coordinate, endpoint policy, and full-BZ dimensionality explicitly.

Do not confuse:

- a 1D path with a full 2D Brillouin zone;
- a 2D `f_n(kx,ky)` surface with a true 3D `(kx,ky,kz)` band volume;
- raw eigenvalue order with physical band identity;
- a converged frequency fit with converged eigenvectors.

Use overlaps, symmetry, energy participation, site/orbital projections, or subspace tracking. Treat degeneracies as subspaces. Apply phase alignment or parallel transport before adjacent-k comparisons.

For strict finite-element projection:

1. Extract complex eigenvectors with `mphgetu`.
2. Read DOF layout and coordinates with `mphxmeshinfo`.
3. Cross-check vectors against `mphinterp` or equivalent field samples.
4. Build and verify the finite-element mass/energy inner product.
5. Orthonormalize the physical reference basis.
6. Check Gram conditioning and projector Hermiticity/idempotency.
7. Enforce projection weights within numerical tolerance of `[0,1]`.
8. Compare mode-count and mesh convergence.
9. Only then compute overlap chains, Wilson loops, QGT, or invariants.

Read `references/bloch-bands-and-fe-projection.md`.

## Separate WSL, LZT, and Topology Evidence

Use this evidence ladder:

```text
zero-field calibration
→ finite-field static WSL ladder
→ static avoided crossing and identity exchange
→ calibrated reduced-model dynamic candidate
→ solved native-FE transient field
→ verified transient solution-vector extraction
→ native-FE time-dependent band projection
→ remote-band leakage and dynamic P_LZ
```

Do not skip a rung in the claim language. A static avoided crossing is not dynamic LZT. A ROM probability is not a native-FE probability. A completed transient solve is not a completed band projection.

Treat material-property gradients and geometry gradients as different physical mechanisms. A geometry gradient can change onsite response and coupling simultaneously; calibrate both.

Read `references/wsl-lzt-and-topology.md`.

## Build Finite Samples From Their Boundary Hamiltonian

Do not create an open boundary by blindly cropping a periodic model. Cropping can leave sealed cross-cell stubs that add acoustic or elastic self-energy instead of deleting the missing neighbor.

For ribbons and finite devices:

1. Generate only connections that exist in the finite graph.
2. Omit routes crossing a finite boundary.
3. Close the exterior with the intended physical wall or termination.
4. Keep interior cell geometry and coupling modules frozen.
5. Calibrate boundary onsite/self-energy corrections separately from bulk tuning.
6. Compare against the exact finite target Hamiltonian on the same sampled momenta.
7. Require projected-bulk-gap, localization, mode-identity, mesh, and size-convergence evidence.

Treat edge-localization weights as proxies unless they are built from a verified finite-element projector. Do not infer topology from red points, localized fields, or an in-gap count alone.

Read `references/finite-boundaries-and-devices.md`.

## Gate Solver Backends From the Actual Mesh

Select the backend in this order:

```text
mesh complete and quality accepted
→ record model/mesh signature
→ same-mesh cuDSS compatibility or minimum-memory probe
→ read live GPU free memory immediately before launch
→ required <= 0.85 * free and signatures match: cuDSS allowed
→ otherwise: CPU MUMPS
```

Treat missing estimates, signature mismatch, GPU-query failure, or ambiguous logs as a CPU fallback. A user memory-limit setting is not proof of the matrix minimum. Keep backend configured, backend actually used, assembly completed, solve completed, extraction completed, and physics accepted as separate fields.

Read `references/solver-production.md`.

## Finalize Only After Reopen Verification

Require a stage-local manifest containing inputs, hashes, parameters, permissions, model/mesh signatures, solver evidence, output hashes, invalidated artifacts, claim boundary, blockers, and next action.

Embed final flags into an MPH only after all required gates pass and the acceptance-manifest hash is frozen. Reopen the final MPH independently and verify:

- formal 3D geometry;
- complete mesh;
- expected studies, solutions, datasets, tables, and plot groups;
- embedded acceptance hash;
- no save by the verifier;
- exact claim flags.

Never reuse an artifact marked invalid, stale, superseded, repeated, or diagnostic-only as final evidence.

## Recover From Failures Without Widening Claims

Prefer the smallest discriminating test:

- use a 3–5-frame transient diagnostic before reopening hundreds of time layers;
- use a 5-point, two-mode-count FE projector pilot before a full path or BZ;
- use an isolated bond/module coupon before retuning a full network;
- use exact finite-H comparison before more boundary parameter sweeps;
- use a no-solve geometry/readback run before an expensive solve.

Stop and change the hypothesis or model class when the evidence shows an architecture limitation. A clean tooling pass may still be a physics fail.

Read `references/failure-recovery.md`.
