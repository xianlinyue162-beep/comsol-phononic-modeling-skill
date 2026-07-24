# Model Design Method

## Contents

1. Start from the decision
2. Select the model family
3. Translate the target into physical modules
4. Separate exact, calibrated, and proxy quantities
5. Parameterize by responsibility
6. Design the falsification path
7. Evolve the model without losing provenance

## Start From the Decision

Define the question the model must answer before opening COMSOL. Use a one-page model contract:

```text
research question
formal model family and dimension
active physics interfaces
physical degrees of freedom
lattice vectors or finite-device dimensions
boundary conditions
control parameters
primary observables
acceptance tests
falsifying tests
manufacturing and experimental constraints
claim boundary
```

Choose observables that decide the question. Examples:

- complete band gap, not only a high-symmetry-path gap;
- power transmission, not a two-point pressure ratio;
- tracked defect eigenmode and Q, not a visually localized field;
- finite-device attenuation, not a unit-cell dispersion alone;
- strict finite-element projector or invariant, not a dispersion fit;
- time-dependent native-FE band population, not a static avoided crossing.

If the requested conclusion cannot be decided by the proposed observable, redesign the study before building geometry.

## Select the Model Family

| Question | Formal 3D model family | Core boundary treatment |
|---|---|---|
| Bulk dispersion | periodic primitive cell | Bloch/Floquet on every periodic direction |
| Full 2D band surface | plate/tube cell periodic in two directions | two independent face pairs, `k={kx,ky,0}` |
| Full 3D bulk bands | volume-periodic cell | three face-pair families, `k={kx,ky,kz}` |
| Defect resonance | supercell or finite array | supercell periodicity or physical outer boundary |
| Waveguide | supercell strip or finite guide | periodic along guide or physical ports |
| Transmission device | finite device | ports plus PML/BEM or measured termination |
| WSL/static LZT | finite-gradient ribbon | finite along field, periodic along retained momentum |
| Dynamic LZT | transient finite-gradient model | verified Bloch gauge and native-FE initial state |
| Edge spectrum | finite ribbon | canonical missing-neighbor termination |
| Corner/hinge spectrum | finite sample | physical termination in two or three directions |

Do not let a convenient model family answer a different question. A primitive-cell band gap cannot establish finite-device insertion loss. A ribbon spectrum cannot replace a bulk invariant. A reduced Hamiltonian can screen designs but cannot replace the formal 3D model.

## Translate the Target Into Physical Modules

Build a term-to-module table before geometry:

| Target element | Physical interpretation | Module | Required calibration |
|---|---|---|---|
| onsite term | local resonance or stiffness | cavity, resonator, mass, pillar, inclusion | isolated resonance versus geometry/material |
| real same-cell coupling | local interaction | neck, tube, ligament, shared wall, near-field pair | two-site split and field parity |
| cross-cell coupling | translated interaction | route cut by a periodic face | adjacency, source/destination phase, reopening |
| sign-controlled coupling | internal phase/parity | calibrated path, orbital mode, mediator | isolated coupon under declared convention |
| complex/orbital coupling | multi-component internal state | doublet, circular basis, synthetic/modulated link, mediator | term-by-term effective-operator projection |
| loss | viscosity, damping, radiation, leakage | material loss, thermoviscous layer, impedance, PML/BEM | independent loss benchmark |
| field/gradient | position-dependent onsite or geometry | material or geometric schedule | zero-field calibration plus coupling-drift audit |

Assign every module:

```text
module_id
target term
physical domains
parameters and units
source/destination sites
periodic translation
selection tags
calibration fixture
valid range
known cross-couplings
retired variants
```

Preserve cross-cell modules. A route split at a periodic face can be essential adjacency, not redundant geometry.

## Separate Exact, Calibrated, and Proxy Quantities

Label quantities before using them:

- **Exact by construction**: lattice vectors, formal dimension, topology of an explicitly generated graph, declared boundary pairs.
- **Calibrated**: coupling versus width, resonance versus cavity height, material-gradient-to-onsite mapping.
- **Derived from solved FE data**: eigenfrequencies, tracked subspaces, energy participation, transmission.
- **Proxy**: sampled pressure moments, outer-cell pressure norm, heuristic route phase.
- **Claim-level evidence**: converged projector, invariant, native-FE dynamic population, verified finite-device response.

Never upgrade a proxy because it correlates with the desired result. A pressure moment that exceeds one is not a probability. A low leakage in a reduced basis is not a verified FE projector. A three-band ROM is not a native-FE transient.

## Parameterize by Responsibility

Group parameters:

```text
lattice and topology
resonator geometry
coupling geometry
finite termination and defects
materials and losses
Bloch/control parameters
mesh
solver
post-processing and acceptance
```

Use units in every parameter definition and artifact. State whether a parameter:

- changes only a study;
- changes material/physics state;
- requires Geometry + selection + Mesh rebuild;
- changes the model tree and therefore requires a new template version.

Do not reuse one parameter for unrelated roles. Keep boundary compensation separate from bulk coupling. Keep visualization thresholds separate from physics gates.

## Design the Falsification Path

Plan the smallest tests that can reject the model:

1. Analytic/reduced target self-test.
2. Module or bond coupon.
3. Build-only 3D readback.
4. Geometry and selection guards.
5. Mesh-quality and periodic-compatibility audit.
6. Few-point eigenfrequency smoke test.
7. Tracked path or reduced BZ.
8. Full target-space recheck.
9. Strict FE projection or finite-device validation.
10. Independent reopen verification.

Define stopping conditions at every level. Examples:

- cross-cell adjacency missing;
- route sign undetermined;
- geometry/selection readback inconsistent;
- target term outside the span of available physical modules;
- mode-count or mesh convergence fails;
- projector is not Hermitian/idempotent;
- finite boundary introduces unmodeled stubs or self-energy;
- dynamic solution frames cannot be extracted distinctly.

Stopping after a clean falsification is a successful research outcome. Record `PHYSICS_FAIL` or `MODEL_CLASS_REJECTED`; do not hide it behind a tooling pass.

## Evolve the Model Without Losing Provenance

Use this rule:

```text
same model tree + parameter change → new job-local run
geometry or selection semantics change → new template revision
physics interface or operator mechanism change → new model family
claim target changes → new contract
```

Freeze each accepted baseline with:

- model and generator hashes;
- COMSOL version;
- fixed tags;
- parameters and units;
- geometry and selection readback;
- mesh signature;
- solver and dataset provenance;
- claim boundary.

Do not overwrite an accepted baseline to create a finite sample, defect, or alternate termination. Derive a versioned job-local model and retain the source hash.
