# WSL, LZT, and Topology

## Contents

1. Calibrate zero field
2. Implement a field or gradient
3. Establish static WSL evidence
4. Separate static and dynamic LZT
5. Prepare native-FE dynamics
6. Extract transient solutions safely
7. Keep topology independent

## Calibrate Zero Field

Before applying a gradient:

1. Solve the zero-field 3D model.
2. Track the target bands/subspace.
3. Fit the intended reduced parameters from FE data.
4. Verify mesh and periodic-boundary consistency.
5. Save the baseline model, manifest, and readback.

Use the zero-field FE calibration to map a dimensionless field to a material or geometry change. Do not treat an arbitrary geometry schedule as the theoretical field.

## Implement a Field or Gradient

Distinguish mechanisms:

| Mechanism | Main effect | Required audit |
|---|---|---|
| material/sound-speed gradient | changes local wave speed or stiffness | interface smoothing, route/material contamination |
| cavity/resonator geometry gradient | changes local resonance | simultaneous coupling and mesh drift |
| mass/stiffness loading | changes structural onsite response | mode-shape and coupling changes |
| synthetic/control parameter | changes an external or modulated term | implementation and gauge provenance |

For a geometry gradient, rebuild Geometry, named selections, and Mesh. Measure both onsite change and coupling drift. Do not call it a pure onsite field unless the coupling audit supports that approximation.

Use a finite direction for the field and retain only the physically intended Bloch directions.

## Establish Static WSL Evidence

Check:

- ladder count and spacing;
- linearity versus row/site coordinate;
- localization/IPR;
- boundary participation;
- mesh convergence;
- reciprocal or symmetry consistency;
- mode/subspace tracking.

For an avoided crossing, record:

```text
crossing parameter
minimum sampled and fitted gap
mode/subspace overlap
site/row/orbital identity exchange
neighboring-band isolation
mesh and sampling sensitivity
```

Allowed claim:

```text
static WSL or static avoided-crossing signature observed
```

Do not convert it into a dynamic transition probability.

## Separate Static and Dynamic LZT

Use:

| Evidence | Allowed conclusion |
|---|---|
| static ladder and avoided crossing | static WSL/LZT signature |
| calibrated few-band time evolution | ROM dynamic candidate |
| native-FE transient field solved | time-domain field exists |
| verified native-FE band projection | time-dependent target/remote populations |
| convergence and leakage gates | native-FE dynamic `P_LZ` within scope |

Keep numeric ROM estimates labeled as ROM. The smallest static gap is not automatically the highest useful transfer point; slopes, coupling, preparation, and remote-band leakage matter.

## Prepare Native-FE Dynamics

Build the initial state from zero-field FE modes:

1. Extract and normalize the reference subspace with the FE metric.
2. Align phases or parallel-transport across momentum samples.
3. Construct the intended wavepacket or localized state.
4. Verify Bloch-gauge and periodic-face consistency.
5. Interpolate/map into the transient model with explicit units.
6. Check `t=0` target-band closure and remote-band leakage.

Do not launch a full transient run when the initial projector or field mapping fails.

## Extract Transient Solutions Safely

Distinguish outer and inner solution indices. A time-dependent solution may store one outer object with many inner time levels. Do not assume `getU(solnum)` addresses time frames.

Before processing hundreds of frames:

1. Create a job-local diagnostic containing 3–5 time levels if possible.
2. Map saved times to outer/inner solution identifiers.
3. Extract two adjacent frames.
4. Prove they differ at physical probes.
5. Verify vector length and field block.
6. Verify coordinate-unit conversion.
7. Project `t=0` and check the prepared population.
8. Only then process the full time series.

Mark any repeated-row or wrong-index projection artifact invalid and keep the invalidation marker beside it.

Dynamic evidence should include:

```text
P_target(t)
P_partner(t)
P_remote(t)
metric closure
time-step convergence
mesh convergence
preparation sensitivity
final P_LZ definition
```

## Keep Topology Independent

WSL or LZT can probe band geometry, but neither automatically proves topology.

Require the topology-specific evidence:

- correct bulk parameter-space dimension;
- strict FE eigenvectors/projector;
- gauge-continuous overlap chain;
- QGT, Berry curvature, Wilson loop, Chern/Zak/Hopf or other declared invariant;
- grid/mesh/subspace convergence;
- symmetry or control cases;
- finite-boundary evidence when required.

Keep:

```text
static WSL
static avoided crossing
ROM LZT
native-FE dynamic LZT
QGT/quantum geometry
bulk topology
boundary topology
```

as separate status fields.
