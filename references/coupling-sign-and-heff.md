# Coupling Sign And Effective-H Diagnostics

## Scope

Use this reference when a phononic, acoustic, elastic, or metamaterial model is built from intended coupling routes and the result must reproduce a tight-binding, effective Hamiltonian, Fourier, or BCP-like target. The route names below are examples; apply the same logic to any periodic route family, cavity pair, two-layer/bilayer representative fixture, resonator connector, ligament, port, or boundary-crossing coupling path.

## Keep Validation Levels Separate

Never collapse these into one pass/fail flag:

- **Route-level sign certification**: an isolated or representative fixture proves that a physical connector realizes a positive, negative, or near-zero sign under a declared convention.
- **Route library certification**: a reusable route design is allowed for later network assembly, while older failed designs remain retired.
- **Subblock audit**: an AB-only, HAB-only, or other matrix-subblock check diagnoses part of the Hamiltonian.
- **Full-network acceptance**: the complete geometry, boundary conditions, probes, and solver reproduce the requested full effective model.
- **Band acceptance**: projection-tracked bands match the target along the required k-path.

A route may pass route-level negative coupling and still fail the full-network or band target after assembly.

## Two-Cavity / Two-Layer / Representative-Route Negative Coupling Rule

For a dual-cavity, two-layer, bilayer, two-resonator, or representative isolated-route fixture, do not infer sign from mode order alone. First identify mode parity from complex field readout at the two intended sites or ports:

```text
eta = Re(p_A * conj(p_B)) / (abs(p_A) * abs(p_B))
```

Use the project threshold unless a better one is specified:

```text
eta > 0.5     -> even-like
eta < -0.5    -> odd-like
abs(eta) <= 0.5 -> undetermined
```

After assigning even-like and odd-like modes, classify the sign:

```text
f_even < f_odd -> negative coupling
f_even > f_odd -> positive coupling
abs(f_even - f_odd) < near_zero_threshold -> near-zero / not sign-certified
```

Common near-zero threshold is `1 Hz`, but use the project-specific value if the current contract defines one. Record `eta`, selected mode IDs, `f_even`, `f_odd`, split, threshold, source fixture, geometry guard status, and sign decision. If parity is undetermined or the split is near-zero, do not force a sign.

This rule generalizes to elastic or multiphysics models by replacing complex pressure with the relevant signed modal probe: displacement, velocity potential, pressure, strain, flux, or a port projection. The key is the same: identify even/odd character from fields first, then use frequency order.

## Length-Family And Phase Heuristics Are Not Enough

Half-integer route length, near-pi phase, or an intuitive path delay can guide design, but none of them alone certifies negative coupling. Treat them as prefilters:

1. geometry is physical, no-intrusion, and face-contacting at the intended ports;
2. route length or phase family is plausible;
3. isolated even/odd sign evidence passes;
4. periodic/Floquet phase convention is verified after removing the expected Bloch factor;
5. full-network Fourier/projection behavior is checked separately.

If these disagree, label the candidate as a conflict candidate and stop using the heuristic as a hard rule.

## Periodic Negative Terms

For a periodic effective model, a negative hopping term is often a product of a translation phase and an internal sign. For example:

```text
-exp(i*kx)   = exp(i*kx) * exp(i*pi)
-exp(-i*ky)  = exp(-i*ky) * exp(i*pi)
```

The Floquet/Bloch boundary supplies the translation factor. The physical route must supply the extra sign under the declared convention. When auditing route phase, remove the expected Bloch factor before deciding whether the route is near the intended positive or negative branch.

Do not apply a negative-coupling near-pi rule to a route whose target term is positive diagonal or boundary-interference-like. A diagonal two-boundary route may be a positive term even if it crosses multiple periodic edges.

## Verified Route Libraries

When a route design is corrected or superseded:

- name the verified design and the retired design explicitly;
- keep the desired sign, inferred sign, length family, source stage, and fixture evidence in a table;
- block reuse of retired branches even if their geometry still exists;
- allow full-network assembly to reuse verified route modules without re-litigating their sign each time.

If a later full-network target fails, do not automatically mark the verified route sign as failed. First check assembly contamination and effective-model mapping.

## Full-Network Contamination Modes

A verified route can be corrupted after insertion into a full unit cell. Common mechanisms:

- **Local route loading**: `AB_same` or another same-cell connector changes the impedance seen by neighbor routes and shifts their apparent split or phase.
- **Boundary/diagonal interference**: diagonal or multi-boundary routes can add mixed Fourier terms, conjugate terms, or unintended phase offsets if periodic cuts or source/destination conventions are wrong.
- **Same-sublattice self-energy**: AA/BB neighbor routes, ligaments, or cavities can add diagonal `I`/`Z` residuals that change the gap shape even when AB signs are correct.
- **Onsite imbalance**: fabrication geometry, cavity volume mismatch, or port loading shifts the two sites before coupling is even measured.
- **Accidental junctions**: route-route overlap, too-small clearance, or visually hidden 3D intersections can create an unplanned network path.
- **Endpoint and port loading**: covers, tapers, necks, and boundary truncations change the effective impedance of a route.
- **Boundary convention mismatch**: swapped source/destination selections, conjugated Floquet factors, stale named selections, or GUI numbering drift can flip or rotate the intended term.
- **Probe/H_eff mapping error**: a bad cavity subspace, fixed mode index, weak projector overlap, or unstable endpoint branch can make a correct physical route look wrong.
- **Fourier leakage**: a geometry knob intended to tune one term also creates off-target constant, sine, cosine, diagonal, or longer-range terms.

The response is not an automatic width sweep. Build diagnostics that isolate which mechanism is active.

## Effective-H / Fourier Diagnostics

When a full-network result fails after route signs pass:

1. Recompute the current effective model from tracked modes or field projections; do not reuse stale residuals from older candidates.
2. Decompose into diagonal/onsite and off-diagonal terms, then into Pauli-like or block-specific channels if applicable.
3. Fit residuals to the active Fourier dictionary: constants, first-neighbor cos/sin terms, diagonal terms, and any known longer-range leakage.
4. Compare the residual direction against available geometry knobs or architecture branches.
5. Separate target-term correction from off-target leakage.
6. Recheck probe basis sensitivity, projector overlap, endpoint consistency, and branch identity.

If the target residual is outside the span of available geometry directions, or corrections mainly produce off-target leakage, stop sweeping and change the architecture, probe, boundary representation, or effective-model assumption.

## Evidence Labels To Use

Use explicit labels in metrics and reports:

```text
route_sign_certified = true|false
route_library_pass = true|false
subblock_audit_pass = true|false
full_network_certified = true|false
projection_tracking_reliable = true|false
target_match_pass = true|false
```

Avoid vague labels such as `negative coupling done` unless the report states which validation level is done. A clear statement is better:

```text
AB_x route-level negative sign certified by isolated eta/even-odd rule;
full-network BCP target still not certified because assembly residual remains.
```
