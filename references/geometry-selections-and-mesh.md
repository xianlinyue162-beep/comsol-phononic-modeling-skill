# Geometry, Selections, and Mesh

## Contents

1. Build the physical topology
2. Use real 3D volumes
3. Make selections semantic
4. Audit periodic geometry
5. Guard manufacturability
6. Design the mesh
7. Verify convergence

## Build the Physical Topology

Use the intended graph or continuum topology as the geometry contract:

```text
lattice vectors and finite extents
→ site/resonator centers
→ internal coupling modules
→ cross-cell coupling modules
→ walls, plates, inclusions, or host medium
→ defects and finite terminations
→ Boolean operations
→ named selections
```

For cavity/tube networks, represent every cavity and route as a connected fluid volume. For elastic models, represent every ligament and resonator as a connected solid volume. For coupled models, create non-overlapping fluid and solid domains with the intended wet interface.

Use `Form Union` for ordinary bonded/continuous models. Use `Assembly` and pairs only when contact, slip, nonconforming mesh, or deliberate disconnected components require them.

## Use Real 3D Volumes

Require finite:

- cavity/resonator volume;
- tube, neck, ligament, or bridge cross-section;
- plate/pipe/wall thickness;
- host fluid/solid volume;
- defect and boundary geometry.

Do not deliver a 2D plane-stress/plane-strain model, work-plane sketch, beam graph, or post-processing network as the formal model.

For a finite-thickness structure periodic in-plane, use a 3D component with `k={kx,ky,0}`. For a volume-periodic structure, define `a1`, `a2`, `a3` and three periodic face-pair families.

## Make Selections Semantic

Use:

| Dimension | Typical selections |
|---:|---|
| 3 | fluid, solid, resonator, route, PML, material domains |
| 2 | wet interface, port, exterior wall, periodic source/destination |
| 1 | edge probes, line integrations |
| 0 | point probes |

Name source and destination sides separately. Record expected dimension, entity count range, area/volume, bounding box, and adjacency.

After `geom.run`:

1. Resolve each selection.
2. Verify it is non-empty.
3. Verify every entity belongs to the intended domain.
4. Verify no selection includes an unintended internal face.
5. Verify source and destination sides have equal area and the declared translation.

Do not hard-code final entity IDs as the only physics binding.

## Audit Cross-Cell and Periodic Geometry

A cross-cell route split by a periodic boundary represents one physical connection. Give its exit and entry pieces:

```text
shared route_id
distinct piece_role
translation vector
source/destination site
periodic side
```

Check both a single cell and a tiled view. A route that appears disconnected in one cell may close after tiling; a route that appears plausible in one cell may collide after tiling.

Emit:

```text
geometry bounding box
periodic source/destination face sets
face areas and normals
translation residual
Floquet pair and wave-vector readback
tiled adjacency audit
```

For curved or non-orthogonal lattices, use the actual lattice-vector mapping rather than axis-aligned assumptions.

## Guard Manufacturability

Set project-specific thresholds for:

- minimum channel/ligament width;
- minimum wall/plate thickness;
- minimum clearance;
- minimum port/contact area;
- maximum aspect ratio;
- supported overhang or fabrication constraint;
- tolerance envelope.

Hard fail on:

```text
disconnected intended path
unintended positive-volume overlap
fluid-solid overlap outside the interface policy
zero or negative feature size
sliver or nearly coincident face
floating island
sealed route stub
missing periodic mate
empty critical selection
feature below manufacturing or mesh threshold
```

Use machine-readable geometry metrics plus 1×1 and tiled audit figures. A visual pass does not replace geometry metrics; a metric pass that contradicts the GUI requires a better guard.

## Design the Mesh

Resolve all of:

- shortest relevant wavelength;
- smallest channel, ligament, wall, neck, or gap;
- curvature and fillets;
- material interfaces;
- periodic-face compatibility;
- thermoviscous or structural boundary layers when used.

Record:

```text
mesh profile
global and local sizes
element type
element counts by type/domain
minimum and average quality
periodic compatibility
DOF count
mesh signature
```

Do not infer sparse direct-solver memory from DOF count alone.

## Verify Convergence

Choose decision observables before refinement:

- target eigenfrequencies and gaps;
- band bandwidth;
- WSL spacing;
- avoided-crossing gap;
- transmission or Q;
- projection weights;
- edge localization;
- invariant or Wilson-loop result.

Compare at least two justified meshes for decision-quality evidence. Require stable mode/subspace identity across meshes; frequency convergence without eigenvector convergence is insufficient for projector, topology, or dynamic-state claims.

Keep the geometry and physics fixed during a mesh-convergence comparison. Record changed mesh settings, element counts, quality, DOF, backend, runtime, and observable deltas.
