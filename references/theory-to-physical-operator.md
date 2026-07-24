# Theory-to-Physical Operator

## Contents

1. Verify the target
2. Compile real-space terms
3. Map terms to physical modules
4. Calibrate modules in isolation
5. Treat sign and phase correctly
6. Realize orbital and mediated couplings
7. Diagnose model-class limits
8. Define operator-reproduction evidence

## Verify the Target

Before COMSOL, test the target Hamiltonian or reduced operator:

- Hermiticity over the full parameter domain;
- analytic versus numeric eigenvalues;
- declared symmetries;
- periodic closure;
- Fourier reconstruction;
- expected degeneracies, gaps, and limiting cases;
- exact finite-sample construction if boundary states are a target.

Save the checked coefficient table and target metrics. Do not derive geometry from an unverified plot or hand-transcribed formula.

For a Bloch operator:

```text
H(k) = sum_R H_R exp(i k·R)
```

record every `R`, matrix block, conjugate partner, physical meaning, and required sign/phase. Verify reconstruction at random and high-symmetry points.

## Compile Real-Space Terms

Use a deterministic compiler from theory to modules:

```text
target basis
→ onsite blocks
→ same-cell couplings
→ translated couplings
→ longer-range or diagonal couplings
→ orbital/synthetic terms
→ finite-boundary rule
```

Each compiled term should carry:

```text
term_id
source and destination degrees of freedom
translation R
target coefficient
Hermitian-conjugate partner
physical module class
calibration artifact
implementation status
```

Reject ambiguous translations. A sign error in `R`, source/destination order, or conjugation can produce a visually plausible but wrong band structure.

## Map Terms to Physical Modules

Typical mappings:

| Target term | Acoustic implementation | Elastic implementation |
|---|---|---|
| onsite | cavity volume/height, local neck, material property | mass, pillar, inclusion, local stiffness |
| real coupling | tube/neck/shared aperture | ligament, bridge, contact |
| cross-cell coupling | route split at a Floquet face | bridge or ligament paired across periodic faces |
| internal doublet | degenerate cavity orbitals | degenerate structural modes |
| mediated coupling | auxiliary cavity/duct Schur path | auxiliary resonator/bridge |
| loss | viscothermal/impedance/radiation model | material damping/radiation |

Use modules with real geometry and named selections. Preserve intended cross-cell connectivity.

## Calibrate Modules in Isolation

Build the smallest coupon that measures one module:

- one resonator for onsite calibration;
- two resonators for coupling magnitude and parity;
- one translated route for boundary-phase readback;
- one auxiliary mediator for Schur-complement calibration;
- a zero-field primitive cell for global scale and reference subspace.

For a two-site real coupling, identify even/odd field character first, then use frequency order. Do not infer sign from route length or a single phase sample alone.

Record:

```text
geometry and material parameters
mode fields or signed probes
frequency split
parity/phase decision
fit range and residual
mesh sensitivity
valid and retired module versions
```

Recalibrate when endpoint loading, boundary truncation, surrounding routes, or material state changes.

## Treat Sign and Phase Correctly

Separate:

```text
Bloch translation phase
internal physical sign or orbital phase
basis convention
probe convention
```

The Floquet boundary supplies `exp(i k·R)`. A desired coefficient such as `-exp(i k·R)` requires an additional physical or basis-verified negative factor.

Do not certify a full-network term from an isolated route alone. After assembly, audit:

- local loading;
- onsite self-energy;
- interference with other routes;
- unintended route intersections;
- Fourier leakage;
- source/destination pair convention;
- probe or effective-basis mapping.

If an isolated module is certified but the full network fails, diagnose assembly before retuning the module.

## Realize Orbital and Mediated Couplings

A scalar passive pressure field does not automatically realize arbitrary complex hopping. Use an explicit internal mechanism:

- nearly degenerate `p_x/p_y` or other orbital doublet;
- circular combinations `p_±`;
- auxiliary-cavity Schur complement;
- synthetic dimension;
- active or time-modulated coupling;
- gyroscopic/nonreciprocal material;
- another declared multiphysics mechanism.

For a mediator, partition:

```text
H = [[H_main, V],
     [V†, H_aux]]
```

and verify the eliminated operator:

```text
H_eff(E) = H_main + V (E - H_aux)^(-1) V†
```

Check the operating frequency dependence, auxiliary-sector leakage, symmetry, and fabrication tolerance. A dispersion fit from the resulting geometry is only support until the FE subspace and effective operator are projected.

## Diagnose Model-Class Limits

Stop geometry sweeps when:

- the target term is outside the span of available modules;
- improving one coefficient creates larger off-target terms;
- the physical basis cannot support the required internal phase;
- the apparent match depends on unstable raw mode order;
- auxiliary-sector leakage is not controlled;
- the same geometry knob controls incompatible terms.

Choose a new basis, mediator, synthetic dimension, active mechanism, or model family. Do not hide a missing operator term with affine band fitting.

## Define Operator-Reproduction Evidence

Use four levels:

| Level | Required evidence | Allowed statement |
|---|---|---|
| Dispersion resemblance | tracked/identified bands and quantitative shape comparison | spectrum is supported |
| Effective-operator support | projected low-energy matrix and term residuals | target terms are supported within tolerance |
| Strict operator reproduction | verified FE inner product, normalized projector, converged eigenvectors/subspace, term-by-term operator match | operator is reproduced within declared scope |
| Topological proof | strict projector plus invariant, parameter-space convergence, and required boundary tests | declared topological property is proven |

Do not move upward from visual similarity, low frequency RMSE, or a proxy participation score.
