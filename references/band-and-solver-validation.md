# Band And Solver Validation

## Identify The Active Target

Do not guess the band target. Read current docs and state the active target in every metrics file and summary. Periodic wave projects may target:

- acoustic pressure bands,
- elastic displacement bands,
- coupled acoustic-structure bands,
- scalar sonic-crystal gaps,
- tight-binding or effective-Hamiltonian analogs,
- AB-only or subblock audits,
- full Hamiltonian/topological targets,
- defect/cavity resonance alignment,
- transmission/finite-supercell validation rather than band structure.

Do not let a convenient target replace the requested one.

## Unit Cell And Boundary Conditions

Before solving, verify:

- lattice vectors and unit-cell dimensions,
- material parameters and units,
- cavity/solid/fluid domains included in the intended physics,
- periodic, Floquet, Bloch, symmetry, or anti-periodic boundary conditions,
- named selections or readback evidence for every boundary pair,
- `k` variables are defined inside the COMSOL model when GUI reproduction is needed,
- sign convention for phase factors and path labels.

Do not rely on remembered GUI boundary numbers. Use named selections, tables, or runtime readback.

If the user needs to reopen the `.mph` and inspect bands in COMSOL GUI, the model must contain the relevant sweep parameters, dataset, and plot group. Python-only CSV names such as a post-processed `k_path` are not enough for a GUI x-axis expression.

## Solver Setup

For eigenfrequency band structures, record:

- physics interface and study type,
- eigensolver (`ARPACK`, FEAST, direct, iterative, etc.),
- number of eigenfrequencies,
- search shift or frequency window,
- units,
- mesh settings,
- parameter sweep variables,
- solver backend and whether special GPU/direct solver settings are disabled or enabled.

Run compile/syntax checks and small smoke tests before long sweeps.

When delivering a GUI-replayable solved model, verify that the result tree is present and that the plotted curves use tracked or otherwise meaningful bands. A raw "all eigenfrequencies versus k" plot usually produces vertical stripes and is not a band-identity proof.

## K-path Protocol

Define the Brillouin-zone path explicitly:

- high-symmetry point labels,
- `(kx, ky, kz)` values,
- path coordinate,
- number of points,
- endpoint duplication policy,
- branch consistency expectations.

Reduced paths are for screening only. Common workflow:

1. few-point smoke solve,
2. reduced screening path,
3. full path recheck,
4. tracked-band acceptance.

Only the full recheck with valid tracking should decide the final candidate.

## Tracking And Mode Identity

Raw eigenfrequency mode index is not a physical band identity. Use one or more of:

- pressure-field or displacement-field overlap,
- energy localization,
- cavity/subspace projection,
- symmetry character,
- modal assurance criterion,
- continuity/Viterbi tracking,
- endpoint lock or high-symmetry branch checks,
- probe vectors tied to physical sites/ports.

Record tracking reliability. If tracking is unreliable, fix probes/subspace/tracking before claiming the band matches.

## Target Matching

Choose metrics appropriate to the target:

- high-symmetry gaps or frequencies,
- normalized gap-shape RMSE,
- flat-band bandwidth,
- band inversion/order,
- Chern/Zak/parity/topological index if the model supports it,
- projector overlap,
- defect-mode localization,
- finite-supercell edge/defect confirmation,
- residual or Fourier-term energy for effective models.

Keep subblock audits separate from full-target gates. For example, an AB-only four-term cancellation can diagnose a coupling subblock but cannot certify a full Hamiltonian with same-sublattice terms.

## Effective-Model Diagnostics

Use fitted or projected models to guide engineering, not to hide failures:

- Map residual terms to physical mechanisms.
- Separate diagonal/onsite terms from off-diagonal/coupling terms.
- Compare boundary phase convention against the model's Bloch factors.
- Check whether a geometric route can actually realize the desired term.
- If route signs are already certified, treat full-network failure as a possible assembly or mapping problem before changing the route sign.
- Audit contamination from same-cell connectors, diagonal/boundary routes, same-sublattice self-energy, onsite imbalance, route-route overlap, Fourier leakage, and probe/H_eff basis choices.
- If the architecture lacks a required term, reformulate instead of sweeping widths.

For detailed route-level sign rules and full-network contamination patterns, see `coupling-sign-and-heff.md`.

## Reporting Results

For every solve/comparison, report:

- source `.mph` and candidate ID,
- geometry/guard status,
- solver settings,
- k-path size,
- target definition,
- tracked band table path,
- high-symmetry values,
- error metrics,
- tracking reliability,
- pass/fail decision,
- next branch.

Human-facing summaries should explain the mismatch in plain language. Plots are evidence only when tied to tracked data and the active target.
