# Bloch Bands and Finite-Element Projection

## Contents

1. Define reciprocal space
2. Build periodic conditions
3. Solve and track modes
4. Extract finite-element vectors
5. Construct the metric and projector
6. Handle degeneracy and gauge
7. Pilot before production
8. Gate topology claims

## Define Reciprocal Space

Record:

```text
real-space lattice vectors
reciprocal lattice vectors
physical and dimensionless k convention
Bloch phase sign convention
high-symmetry coordinates
path segments and sampling
endpoint duplication policy
full-BZ domain and dimensionality
```

Keep these distinctions:

- a 1D high-symmetry path screens bands;
- a 1D periodic ribbon has a complete 1D BZ;
- a two-direction sweep gives surfaces `f_n(kx,ky)`;
- a true three-direction bulk problem depends on `(kx,ky,kz)` and needs slices, isosurfaces, or paths for display.

A path gap is not a complete gap unless the required BZ has been checked.

## Build Periodic Conditions

For every periodic direction:

1. Name source and destination boundary selections separately.
2. Verify equal area and compatible shape.
3. Verify the translation equals the lattice vector.
4. Verify normals and source/destination order.
5. Bind acoustic, structural, and coupled periodic conditions to the same physical wave vector.
6. Re-read the effective entities after every geometry change.

Store the `k` variables in the MPH when GUI replay is required. A Python-only path coordinate does not make a COMSOL plot reproducible.

## Solve and Track Modes

Record:

- physics and study;
- eigensolver and linear backend;
- search shift/window;
- requested modes;
- mesh signature;
- k-point table;
- dataset and solution tags.

Do not use fixed solver indices as band identities. Build a cost or overlap matrix from:

- FE inner-product overlaps;
- energy/site/orbital participation;
- symmetry character;
- modal assurance criterion;
- frequency continuity as a secondary cue.

At degeneracies, track the subspace rather than individual vectors. Report raw order, tracked order, swaps, low-overlap transitions, and unresolved points.

## Extract Finite-Element Vectors

Use `mphgetu` for complete complex vectors and `mphxmeshinfo` for DOF layout. Verify:

```text
solution/dataset/solnum provenance
vector length
field block and pressure/displacement DOF indices
complex output
constrained versus unconstrained representation
coordinate units
parameter and Bloch-phase readback
```

Cross-check selected vector entries or reconstructed fields against `mphinterp`/`mpheval`. COMSOL mesh coordinates may be in SI units while geometry interpolation uses a different display unit; test the unit transform explicitly.

Do not build a projector until vector, field, and coordinate consistency pass.

## Construct the Metric and Projector

Use a physically justified positive inner product:

```text
<u,v>_W = u† W v
```

Choose an acoustic energy/mass metric, structural mass/energy metric, or another derived FE metric appropriate to the physics. Do not concatenate unscaled pressure and displacement DOFs.

Given reference columns `B`, compute:

```text
G = B† W B
Q = B G^(-1/2)
Q† W Q = I
P = Q Q† W
```

Check:

- dimensions and field blocks;
- `G` positive definiteness and condition number;
- `Q†WQ≈I`;
- `P²≈P`;
- metric self-adjointness `P†W≈WP`;
- weights `u†WPu / u†Wu` within numerical tolerance of `[0,1]`;
- basis-selection overlap and exclusivity.

If working in whitened coordinates, check the equivalent Euclidean Hermitian projector. State which representation the residual uses.

## Handle Degeneracy and Gauge

For nondegenerate adjacent states, align the phase from their complex overlap. For a degenerate or nearly degenerate group:

1. Form the overlap matrix between adjacent subspaces.
2. Use SVD/polar decomposition for parallel transport.
3. Track the entire projector.
4. Record singular values and conditioning.

Do not choose a visually convenient gauge. Wilson loops, Berry connections, QGT, and related quantities require a consistent gauge or gauge-invariant discretization.

## Pilot Before Production

Use a few discriminating points before a path/BZ:

```text
origin/high-symmetry point
minimum-gap vicinity
BZ corner
generic interior point
problematic low-overlap point
```

Compare at least two requested mode counts on the same mesh. A practical pilot may use 16 and 24 modes, but derive thresholds from the project.

Example fail-closed checks:

```text
vector-to-field relative error
Gram condition number
orthonormality residual
projector idempotency and metric-adjoint residuals
weight bounds
frequency and projection convergence across mode counts
Bloch face-phase consistency
```

Stop before a full path if any check fails. Escalate mode count, basis, metric, or extraction method deliberately; do not average away the error.

## Gate Topology Claims

Require:

```text
correct parameter-space dimension
isolated band or declared subspace
strict FE projector
gauge/overlap continuity
mesh and k-grid convergence
symmetry checks
invariant calculation
negative/control case
boundary evidence when claiming bulk-boundary correspondence
```

A 2D parameter space cannot establish a three-momentum Hopf invariant. A low circular-sector leakage, a band fit, a localized edge field, or a proxy projector is insufficient.

Report:

```text
proven
supported only
unverified
```

for each dispersion, operator, invariant, and boundary claim separately.
