# Geometry Hard Rules

## Applicability

Use these rules for phononic and sonic-crystal geometries in COMSOL: air cavities and ducts, elastic solids and inclusions, locally resonant metamaterials, pillar/plate systems, waveguides, defect cavities, coupled resonators, and any periodic unit cell where small geometric mistakes can invalidate a band structure.

The words "route" and "duct" below mean any intended wave-coupling path: acoustic tube, solid bridge, elastic neck, ligament, channel, support, port, or resonator connector. Adapt the metric names to the project, but keep the same principle: no ambiguous geometry may enter a solve.

## Core Geometry Contract

Every route/connector must be a real, manufacturable 3D feature. It must be continuous, named, and inspectable in both a single cell and a periodic tile view. For acoustic models, air channels must be open and connected; for elastic models, solid ligaments must be physically connected; for multiphysics models, the correct domain (fluid, solid, piezo, membrane, etc.) must be assigned.

Hard fail if any of these are true:

```text
pad_block_count > 0
missing_endpoint_cover_count > 0
junction_gap_count > 0
cavity_duct_overlap_volume_mm3 > 0
route_route_overlap_volume_mm3 > 0
```

If a stage defines additional guards such as `diag_boundary_cover_count` or a route-pair clearance threshold, enforce them before solve.

## V20-Inspired Parent-Cell Pattern

The route3 v020 inspection draft is a useful geometry pattern, but its coordinates and route names are project-specific. Generalize the pattern, not the private target:

- build a real 3D parent cell, not a 2D sketch or post-processing-only diagram;
- separate **resonator domains**, **main coupling routes**, and **endpoint tuning blocks**;
- assign every generated primitive a stable `feature`, `role`, `route_id`, and `piece_role`;
- log every feature center and size in physical units;
- use one explicit union or assembly policy and record whether internal boundaries are kept;
- run geometry guards and periodic face readback before any solve or acceptance claim.

For a rectangular/block-based model, each primitive should be traceable in a table like:

```text
BOX,feature=<tag>,role=cavity|duct|joint|tuner|support,
route_id=<physical route or resonator id>,
piece_role=<same-cell, boundary-exit, boundary-entry, endpoint-tuner, ...>,
cx=<...>,cy=<...>,cz=<...>,sx=<...>,sy=<...>,sz=<...>
```

For non-block geometries, emit equivalent centerline, radius/width, thickness, endpoint, and domain readback. The important point is auditability: a later agent must be able to reconstruct what touches what without opening the GUI.

## Resonator / Route / Tuner Separation

Do not mix the physical roles of geometry features.

| Role | Required evidence | Common failure |
|---|---|---|
| Resonator or cavity domain | location, size, material/physics domain, probe/region label | accidental size change hidden inside route tuning |
| Main internal route | route ID, endpoint IDs, width/thickness, centerline, same-cell semantics | route floats near a resonator but does not face-contact it |
| Boundary/foldback route | route ID shared across exit/entry pieces, distinct `piece_role`, periodic side, width/thickness, z/layer | exit and entry pieces use stale or ambiguous boundary selections |
| Joint/cover block | corner/junction/end-cap location and same width as adjacent route unless validated otherwise | visual crossing without physical contact |
| Endpoint tuning block | delta/contact length, endpoint scope, whether topology/global width changed | treating a tiny compensation block as a new untracked coupling path |

Endpoint tuning is allowed in diagnostic geometry only when it is explicitly declared as a local perturbation. Record:

```text
endpoint_scope = source_side|destination_side|both|specific_port
delta_contact_len_mm = <value>
topology_changed = false unless intentionally redesigned
global_width_changed = false unless intentionally redesigned
affected_route_id = <route family>
paired_internal_and_boundary_tuners = true|false
```

For symmetric endpoints, add paired tuner blocks rather than a single off-axis sliver. For boundary routes, apply the same endpoint treatment to the corresponding exit and entry pieces unless the stage intentionally tests asymmetry.

## Coupling Rod Rules

Use these rules for `AB_same`, `AB_x_plus`, `AB_y_minus`, `AB_diag_two_boundary`, `AA_x_neighbor`, `BB_y_neighbor`, and future coupling rods:

1. Build real rods, not placeholder `Block` sketches.
2. Keep rods outside cavity volumes except at explicit physical ports.
3. Allow only exterior face-contact or documented port connection to resonators.
4. Do not insert a rod body into a resonator/cavity interior.
5. Keep every segment same-height and width-compatible at contact faces unless the stage explicitly introduces a validated taper.
6. Add same-width `joint_*` or `cover_*` blocks at corners, T/Y junctions, lane/neck interfaces, endpoints, and periodic cuts.
7. Do not rely on two rectangular blocks visually crossing; prove face contact through coordinates, guard tables, or GUI inspection.
8. Do not add old local pads just to hide discontinuities. Default is strict no-pad.
9. Keep routes printable: avoid floating pieces, needle-thin necks, tiny sliver overlaps, and unsupported islands.
10. Preserve stable names for routes, segments, covers, endpoints, selections, ports, and probes.
11. Do not allow different route families to occupy the same acoustic volume. For example, `BB_y_neighbor` and `AB_y_minus` must have positive clearance or a documented non-interacting layer separation; a visual overlap or computed `route_route_overlap_volume_mm3 > 0` blocks screening.
12. Build polyline routes as explicit axis-aligned or curved segments plus joint blocks. A bend is not valid unless the adjacent pieces face-contact through a named joint/cover or a validated continuous curve.
13. For boundary routes, split the same physical route into named exit and entry pieces instead of one ambiguous through-boundary object. The shared `route_id` preserves physical identity; `piece_role` preserves which side of the periodic cut each piece belongs to.
14. Boundary-center features must be clamped or offset so their physical thickness stays inside the unit cell while still touching the periodic face.

For non-acoustic projects, translate the same checks:

- solid ligaments must not accidentally fuse unless intended,
- holes/voids must not close when tiled,
- inclusions must not collide with boundaries or each other,
- thin flexures must meet manufacturing and meshability limits,
- ports/probes must lie in the intended physical domain.

## Route-Route Overlap Guard

Different coupling routes may cross in projection, but they must not overlap as 3D acoustic ducts unless a stage explicitly introduces and validates a physical junction. This is especially important when adding full BCP same-sublattice terms near existing AB boundary routes.

Guard/analyzer stages should compute or record:

- `route_route_overlap_volume_mm3` across all route pairs with different `route_id`.
- Pair-specific overlap rows for risky pairs such as `BB_y_neighbor` vs `AB_y_minus` and `AA_x_neighbor` vs `AB_x_plus`.
- Minimum vertical or geometric clearance for visually close route pairs.
- A route-pair audit figure, not only a full-network overview, when GUI inspection reports a suspected overlap.

Any positive route-route overlap blocks screening and full solves. The fix is to change route placement, layer height, topology, or width and then regenerate both the `.mph` geometry and script audit figures.

## Periodic Boundary Routes

Boundary-crossing routes need special care:

- Inspect both `1x1` and `3x3` views. A route that appears floating in `1x1` may be continuous only after periodic tiling, and the reverse can also reveal false continuity.
- For diagonal/two-boundary routes, ensure the path closes on real periodic cell boundaries.
- Add explicit endpoint covers at boundary cuts when the route has small face contact or ambiguous touching.
- Keep long chain segments same-width, same-height, and exactly face-contacting.
- Do not assume GUI boundary numbers are stable. Use readback, named selections, tables, or screenshots when boundary identity matters.
- In elastic/solid models, also check whether periodic faces remain compatible meshes or selected pairs after geometry edits.
- In 3D layered designs, verify vertical clearances as actual 3D separation, not only projection separation.

Every periodic model should emit:

```text
GEOMETRY_BBOX_READBACK = xmin,xmax,ymin,ymax,zmin,zmax,tol
PERIODIC_FACE_SET_READBACK(axis=x) = source_faces,destination_faces
PERIODIC_FACE_SET_READBACK(axis=y) = source_faces,destination_faces
FLOQUET_PAIR_READBACK(axis=x|y) = source_faces,destination_faces,kFloquet
```

Hard fail if a periodic face set is empty, source/destination faces are not explicitly assigned, or the readback does not match the active Bloch/Floquet variables. For non-rectangular lattices, use the equivalent lattice-vector face-pair readback.

## Manufacturability And Meshability

Guard both physics and fabrication:

- Minimum channel/ligament width must be above the project threshold.
- Minimum wall thickness must be above the print/machining threshold.
- No unsupported islands, floating solids, needle slivers, or accidental thin sheets.
- No zero-length segments, negative block sizes, or nearly coincident faces that create mesh slivers.
- Mesh size must resolve the narrowest physical feature and the shortest relevant wavelength.
- Boolean union/difference operations should be explicit; do not depend on visually overlapping blocks to imply a physical connection.
- If internal boundaries are disabled (`intbnd=false`), confirm the union still represents the intended connected domain.
- Record a manufacturability readback with cell size, resonator size, route widths/thicknesses, route width ratios when relevant, material domain, and minimum wall/clearance threshold.
- Confirm the final geometry entity counts and bounding box after the geometry run; do not rely on pre-run construction logs alone.

For diagnostic variants that change stiffness/loading with small local blocks, the variant is acceptable only if:

```text
geometry_guard_final = pass
cavity_route_overlap = 0
route_route_overlap = 0
main route topology unchanged unless the variant says otherwise
endpoint_tuner_count and endpoint_tuner_scope recorded
no new floating island or unsupported sliver
```

### Diagonal/two-boundary contact audit

For `AB_diag_two_boundary` and any `(+x,-y)` route, do not treat a generic full-network overview image as proof of continuity. Audit the route at three levels:

1. **Builder**: add same-width `cover_*` blocks at x-plus, x-minus, y-minus, y-plus periodic truncation points and at the adjoining in-cell junctions such as `seg_37/seg_38`.
2. **Guard/analyzer**: emit a specific cover metric, for example `diag_boundary_cover_count`, and fail before solve if it is below the stage contract.
3. **Figures**: generate both the full `1x1/3x3` schematic and an `AB_diag`-only `3x3` boundary-contact audit image; record `ab_diag_boundary_cover_count_1x1` and `ab_diag_boundary_cover_count_3x3` in the figure metrics.

The root cause of repeated diagonal-contact misses is usually split ownership: the `.mph` builder, analyzer guard, and script schematic each encode geometry separately. Fixing only one layer can leave stale or hand-drawn figures that still show broken contacts. Repair all three layers and run a fresh red/green test.

## Route Semantics

Always separate route geometry from theoretical term semantics:

| Route | Typical role | Sign/phase rule |
|---|---|---|
| `AB_same` | on-cell AB term | positive/same-phase branch unless current contract says otherwise |
| `AB_x_plus` | x-neighbor AB term | negative branch; validate beyond a single phase probe |
| `AB_y_minus` | y-neighbor AB term | negative branch; reuse only verified fixture evidence |
| `AB_diag_two_boundary` | diagonal/two-boundary AB term | positive diagonal branch; do not apply near-pi negative rule |
| `AA_x_neighbor` | full BCP same-sublattice term | excluded in AB-only; allowed only in full BCP branch |
| `BB_y_neighbor` | full BCP same-sublattice term | excluded in AB-only; allowed only in full BCP branch |

If current docs mention verified libraries, respect them. For example, a verified `AB_y_minus L2p5` branch may be allowed while an older `L3p5` branch remains forbidden.

## Negative Coupling Validation

Do not certify negative coupling from a single phase-probe value. For the full two-cavity or representative-route rule, including `eta`, even/odd mode identity, frequency-order sign classification, and near-zero handling, see `coupling-sign-and-heff.md`.

Use layered evidence:

1. Effective length family near the intended half-integer branch.
2. Isolated even/odd or equivalent route-fixture sign evidence.
3. Floquet route phase after the appropriate Bloch factor is removed.
4. Full network interference and Fourier locality.
5. Projection-tracked band behavior at the target k-points.

A half-integer length family is a design hint, not proof. If it conflicts with Fourier locality, isolated sign, or full-network behavior, label it as a conflict candidate and stop using it as a hard constraint.

When a route-level negative sign has already been certified by a valid isolated fixture or route library, a later full-network failure should trigger an assembly diagnosis before any sign retune. Check route loading, same-sublattice self-energy, diagonal/boundary interference, route-route overlap, boundary phase convention, Fourier leakage, and probe/H_eff mapping.

## Guard Implementation

A geometry guard should compute or record:

- Route segment count and cover count.
- Joint count and whether every polyline bend has a joint/cover.
- Endpoint cover coverage.
- Endpoint tuner count, scope, delta length/area, and whether it is paired between same-cell and boundary pieces.
- Junction gap count.
- Pad block count.
- Cavity and duct overlap volume.
- Route-route overlap volume and route-pair clearance for different `route_id` ducts.
- Diagonal boundary cover count when applicable.
- Script-schematic cover counts for any route that crosses periodic boundaries.
- Minimum face-contact area or explicit endpoint contact status when available.
- Geometry entity readback: points, edges, faces, domains, and bounding box after `geom.run`.
- Periodic face set and Floquet pair readback for every active lattice direction.
- Candidate ID, source model path, generated model path, and stage.

Guard failures should block screening and full solves. The fix is geometry redesign, not a solver rerun.

## User GUI Feedback

When the user points to a red-boxed area, an apparent floating rod, an embedded rod, a weak contact, or an unprintable structure:

1. Inspect that exact feature first.
2. Fix the `.mph` geometry if saving is authorized.
3. Regenerate 1x1 and 3x3 script schematics.
4. Update guard metrics and summary docs.
5. Only then consider solving.
