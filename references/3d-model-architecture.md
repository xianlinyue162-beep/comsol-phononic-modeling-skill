# 3D Model Architecture

## Contents

1. Four production layers
2. Deterministic Java builder
3. Fixed MPH template
4. Scientific driver
5. Batch production
6. Stable tags and readback
7. Template versioning

## Four Production Layers

Use:

```text
Java deterministic builder
→ fixed MPH template
→ MATLAB/Python scientific driver
→ Java or COMSOL Batch production runner
```

Do not create and delete model-tree nodes inside a parameter sweep. Build a stable tree once, then update declared parameters and run fixed studies.

## Deterministic Java Builder

Create nodes in a predictable order:

```text
parameters and units
→ component and 3D geometry
→ geometry primitives and Boolean policy
→ named selections and periodic pairs
→ materials
→ physics interfaces and couplings
→ mesh
→ study and solver
→ datasets, evaluations, tables, and plot groups
→ readback and save
```

Emit:

```text
<template>.mph
<template>_manifest.json
<template>_readback.json or CSV
builder stdout/stderr/compile log
```

Fail in the builder when:

- geometry dimension is not 3;
- a required selection is empty;
- fluid and solid domains overlap incorrectly;
- periodic source/destination faces are missing or incompatible;
- geometry entity counts or bounding boxes are implausible;
- the fixed study/solver/dataset tags are absent;
- a build-only template unexpectedly contains a solution.

Inspect current COMSOL properties with Record Code, Save as Java, local Javadoc, or a nearby working runner. Do not guess property keys.

## Fixed MPH Template

Treat the template as read-only. Record:

```text
COMSOL version
generator version and hash
template SHA-256
formal dimension
component/geometry/mesh/physics/study/solver/dataset tags
parameter names, units, ranges, and rebuild class
selection tags and expected entity dimensions/counts
baseline geometry/mesh signature
```

Separate parameters:

| Class | Examples | Action |
|---|---|---|
| Study-only | `kx`, `ky`, `kz`, frequency shift, requested modes | rerun study |
| Physics/material | density, sound speed, damping, bias/field | update material/physics; rerun |
| Geometry | radius, height, width, defect position, finite size | rerun geometry, selections, and mesh |
| Mesh | `hmax`, `hmin`, boundary-layer settings | rerun existing mesh |
| Tree-changing | new route, physics interface, pair, result schema | rebuild and version template |

Never rely on the active dataset or the first solution. Read fixed tags from the manifest.

## Scientific Driver

Load a job-local template copy. For each parameter point:

1. Set declared parameters with units.
2. Rebuild only the required layers.
3. Run the fixed study.
4. Extract only required observables.
5. Write a per-point status row immediately.
6. Save a checkpoint after a bounded block.

Use:

- `mphglobal` for frequencies and global expressions;
- `mphint2` for domain/boundary/edge integrals;
- `mpheval` or `mphinterp` for sampled fields;
- `mphgetu` and `mphxmeshinfo` for complete FE vectors and DOF layout;
- `mphsolinfo`, `mphsolutioninfo`, and `mphdatasetinfo` for provenance;
- `mphmeshstats` for mesh size and quality.

Keep scalar status and metrics in CSV/JSON. Store large arrays in HDF5/MAT. Preserve full-solution MPH only for templates, checkpoints, representative failures, and final GUI deliverables.

## Batch Production

Generate a schema-checked parameter table and split it into independent jobs. Give every job:

```text
job_id
stage directory
template copy
parameter block
checkpoint path
stdout/stderr/batch log
status CSV
manifest
```

Do not let concurrent jobs write the same CSV, MAT, HDF5, checkpoint, or MPH. Treat paired coordinates such as `(kx,ky)` as rows, not independent parameter lists that may create an accidental Cartesian product.

Before production:

1. Check active COMSOL/MATLAB/Java processes.
2. Do not terminate or overlap user jobs.
3. Verify input hashes and output paths.
4. Compile and run a no-solve or few-point smoke test.
5. Gate the solver backend from the exact mesh.

## Stable Tags and Readback

Use stable semantic tags:

```text
comp1
geom1
mesh1
physics tags
periodic source/destination selections
study and solver tags
dataset tags
integration/evaluation tags
table and plot-group tags
```

Do not encode long-term semantics in numeric entity IDs. After geometry changes, resolve named selections again and record effective entities.

Readback should cover:

- formal dimension and model label;
- parameters and units;
- domain/boundary/edge/point counts;
- bounding box;
- selection entity dimensions and counts;
- periodic face areas, normals, translations, and pairing;
- material and physics domain assignments;
- mesh completeness, element counts, and quality;
- study/solver/dataset/result tags;
- solution count and parameter values if solved.

## Template Versioning

Increment the template version when any of these change:

- model-tree topology;
- geometry topology or route semantics;
- selection meaning;
- physics interface;
- periodic-pair convention;
- solver/result schema;
- FE projector basis definition.

Keep old templates immutable. Record parent hash and migration reason in the new manifest.
