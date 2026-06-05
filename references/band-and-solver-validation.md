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

## Reverse Engineering Mode

Use Reverse Engineering Mode when a simulated band pair or small subspace is clean and reproducible but does not match the original declared target. The purpose is to infer a coherent alternative target, not to bypass final acceptance.

Required evidence:

- source model, variant ID, solver settings, k-grid, and tracked band IDs;
- original target and proposed alternative target;
- raw order vs tracked order;
- gap map and contact-point candidate;
- common affine fit in frequency or omega^2, with scale/offset recorded;
- residual map or high-symmetry residual table;
- tracking transitions, subspace/projection quality, and contamination/participation if available.

Allowed conclusion format:

```text
reverse_engineering_mode = true
resembles_target = <alternative target name>
physical_evidence_level = diagnostic|candidate
final_acceptance_claim = false
missing_final_evidence = <projection, leakage, participation, full grid, topology index, etc.>
```

Do not discard a coherent alternative target because `final_acc` is blocked or because the original final target is still false. Keep it as diagnostic/candidate evidence until the project explicitly decides whether the alternative target is acceptable.

## Band-Resemblance Diagnostic Acceptance

Use this for statements such as "band10/band11 resemble the theory" or any analogous two-band/few-band claim. Fixed band numbers are only labels; the evidence must come from tracked identity and shape.

Minimum diagnostic package:

| Metric | Diagnostic use |
|---|---|
| `contact_gap_at_target` | whether the pair nearly touches at the predicted point |
| `min_gap_location` | whether the smallest gap is at or near the predicted point |
| `flat_band_bandwidth` | whether the companion/flat-like band stays narrow enough for the model |
| `dispersive_band_residual_rmse` | whether the dispersive band shape follows theory |
| `joint_residual_rmse` | whether both bands share one affine scale/offset |
| `shape_correlation` or normalized RMSE | whether similarity survives normalization |
| `subspace_min_overlap` | whether the selected pair is isolated/clean |
| `tracking_transition_count` | whether identity swaps occurred |
| `raw_tracked_mismatch_count` | whether fixed raw order is misleading |
| `participation_or_leakage` | whether resemblance comes from the intended physical subspace |

Suggested diagnostic thresholds are intentionally lighter than final acceptance and must be scaled to the project:

```text
min_gap_location near expected contact point, preferably exactly on the sampled point
tracking_transition_count = 0
raw_tracked_mismatch_count = 0 for the reported pair, or mismatch explained by tracking
subspace_min_overlap >= 0.85, preferably >= 0.90
joint normalized RMSE <= 0.10-0.15, or a documented project-specific tolerance
flat-band bandwidth below the branch diagnostic limit
participation/leakage does not show material contamination when computable
```

If these pass, Codex may write:

```text
band_resemblance_diagnostic_acceptance = true
This is diagnostic/candidate evidence only, not stage pass or final acceptance.
```

Final success still requires the project's final gate, full target evidence, and any required projection/topological/leakage checks.

## BCP / X-Point Contact Classification

Use contact classification for band-crossing point (BCP), avoided crossing, Dirac-like, exceptional, or high-symmetry contact claims. The same workflow applies to Gamma, X, Y, M, K, or arbitrary k-points.

Compute:

```text
gap(k) = abs(f_upper(k) - f_lower(k))
K_min = argmin gap(k)
Delta_target = gap(K_target)
contact_location_error = distance(K_min, K_target) in reciprocal coordinates or grid steps
relative_contact_gap = Delta_target / max(band_span, median_gap, project_scale)
```

Classify conservatively:

| Class | Conditions | Allowed statement |
|---|---|---|
| no_contact | gap is not locally small or pair is not clean | no contact evidence |
| off_target_contact | `K_min` is real but away from target | contact exists away from target |
| near_target_avoided_crossing | target gap is small, but not minimum or curvature/order is inconsistent | possible avoided crossing |
| target_contact_diagnostic | `K_min` is at/near target, gap is small, tracking/subspace clean | diagnostic contact evidence |
| target_contact_candidate | diagnostic contact plus full-grid or dense-path stability and contamination checks | candidate evidence |
| final_BCP_or_topology | all project final gates and topological/projection requirements pass | final claim allowed |

For an X-point contact, record `K_target = X = (pi, 0)` or the project's X convention, `Delta_X`, grid resolution, and whether the full-BZ min gap is at X. Do not use a Gamma-gap metric to reject an X-target candidate unless the active theory predicts Gamma contact.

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
