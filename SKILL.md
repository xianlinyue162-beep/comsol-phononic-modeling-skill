---
name: comsol-phononic-modeling
description: "Use when Codex works on COMSOL-based phononic, sonic-crystal, acoustic metamaterial, elastic-wave, or periodic wave-physics modeling: unit-cell geometry, Bloch/Floquet boundaries, band structures, Brillouin-zone k-paths, coupling routes, topology/BCP or AB-only workflows, reverse-engineering diagnostics, band resemblance, X-point/contact classification, gateblocked recovery, projection/mode tracking, geometry guards, solver runners, or staged evidence chains."
---

# COMSOL Phononic Modeling

## Purpose

Use this skill for guarded COMSOL modeling of periodic wave systems: acoustic pressure models, elastic or structural phononic crystals, sonic crystals, acoustic metamaterials, coupled cavity/duct networks, and related band-structure workflows. Treat local files and generated evidence as authoritative; never fill missing COMSOL evidence with assumptions.

This skill is general: route names, band numbers, and Hamiltonian labels from one project are examples, not requirements. Apply the same evidence ladder to any phononic, acoustic, elastic-wave, mechanical metamaterial, or periodic-wave model.

## First Moves

1. Read the current project guidance (`AGENTS.md`, handoff, README, or stage docs), then inspect the newest `reports/`, manifests, logs, and output directories.
2. Identify the active physics branch: acoustics, elasticity, multiphysics, AB-only audit, full Hamiltonian/BCP, isolated route calibration, geometry-only preflight, or post-processing only.
3. Record permissions before acting:
   ```text
   solve_permission = true|false
   model_save_permission = true|false
   image_export_permission = true|false
   diagnostic_permission = true|false
   final_acceptance_permission = true|false
   cudss_permission = false unless explicitly and safely authorized
   ```
4. Use CodeGraph for structural questions about builders, runners, analyzers, and symbol call paths. Use literal file reads for CSV/JSON/log/Markdown evidence.
5. Prefer the repo's own Java/Python COMSOL runners and file-evidence chain. Use external COMSOL tools only when the current project explicitly enables them.

## Reference Map

Load only the references needed for the task:

- `references/project-protocol.md` for staged work, permissions, artifacts, documentation sync, and decision gates.
- `references/geometry-hard-rules.md` for manufacturable geometry, v20-style parent-cell route construction, route contact, endpoint tuning blocks, route-route overlap, periodic tiling, cavities/resonators, ports, Floquet face readback, and visual audits.
- `references/band-and-solver-validation.md` for Bloch/Floquet setup, k-paths, solver configuration, band tracking, reverse-engineering mode, band-resemblance diagnostics, BCP/X-point contact classification, target matching, and reporting.
- `references/coupling-sign-and-heff.md` for route-level positive/negative coupling validation, two-cavity/two-layer/bilayer even-odd sign rules, full-network contamination, Fourier leakage, and probe/H_eff assembly diagnostics.
- `references/ab-only-ratio-corrected-fitting.md` for AB-only/no-AA-BB/no-ABdiag HAB fitting: free-coefficient diagnosis, conservative ratio-corrected geometry candidates, diagnostic gates, and minimal full41 verification.
- `references/troubleshooting.md` for COMSOL Java/API failures, Windows paths, locked `.mph`, static scans, gateblocked workflows, image/export pitfalls, and recovery patterns.

## Operating Modes

Choose the narrowest mode that can answer the question:

| Mode | Purpose | Allowed conclusion |
|---|---|---|
| Readback / audit | Inspect model tree, geometry, boundaries, selections, manifests, metrics, or existing solver output | factual state only |
| Reverse Engineering Mode | Infer what effective target a clean simulated band pair already resembles; fit signs, contact location, scale/offset, and band identity from evidence | diagnostic success conditions, not final success |
| Diagnostic solve / postprocess | Run or analyze a reduced or explicitly requested diagnostic to rank candidates, estimate participation/leakage, or test a hypothesis | exploratory/diagnostic/candidate evidence |
| Engineering candidate | Preserve a candidate whose tracking, subspace, resemblance, and contamination metrics are coherent enough to justify stronger recheck | candidate evidence only |
| Final acceptance | Declare stage pass, target success, BCP/topological success, or final physical acceptance | only if the project's final gate allows it |

Reverse Engineering Mode is valid when the model does not match the original target but shows a clean, reproducible two-band or few-band structure that resembles an alternative target. Do not discard it just because `final_acc` or the original final target is blocked. Instead, name the alternative target, quantify the resemblance, record the missing final evidence, and keep the conclusion at diagnostic/candidate level.

## Gate Layers

Separate gate decisions by what they control:

- **Safety gates** control actions that mutate state or spend expensive resources: COMSOL solve, `.mph` save, image/export, full-BZ/full41/large sweeps, special solver backends, and final acceptance claims.
- **Diagnostic gates** control bounded evidence gathering: readback, existing-data post-processing, reduced k-path solves, participation audits, projection consistency checks, and versioned inspection drafts.
- **Final acceptance gates** control only whether Codex may say "success", "stage pass", "final acceptance", or equivalent. A blocked final gate must not stop legal diagnostic analysis.

If a requested action is gateblocked:

1. Read the gate JSON and identify whether the blocked item is action execution, diagnostic evidence, or final success language.
2. If only final acceptance is blocked, continue legal diagnostics and report `final_acceptance_claim = false`.
3. If diagnostics are blocked because the request name is too broad, rerun the gate with a narrower request such as `readback`, `existing_data_postprocess`, `reduced_diagnostic_solve`, `participation_audit`, `projection_consistency_audit`, or `versioned_inspection_draft`.
4. If the project has no narrow diagnostic path, add or request a scoped diagnostic exception through the project's stage-state/gate mechanism; keep final acceptance false.
5. Never reinterpret `BLOCKED` as permission for the exact blocked action.

## Workflow

1. **Orient**: locate the latest real evidence boundary, current target, input model(s), output directory, and prior failure reason.
2. **Contract**: write or verify the physics and geometry contract before modeling: lattice, unit cell, route/feature list, boundary conditions, signs/phases, material parameters, target metrics, and hard guards.
   When a coupling sign matters, separate route-level sign certification from full-network, AB-only, and full-H acceptance.
3. **Preflight**: compile/check scripts, run static scans, verify paths, and run no-solve guards before expensive COMSOL jobs.
4. **Build geometry**: generate only continuous, named, inspectable, manufacturable geometry. Keep resonators, main routes, boundary pieces, joints/covers, and endpoint tuning blocks semantically separate. Save `.mph` only when authorized and only to stage-local output directories.
5. **Guard**: fail fast on geometry defects: pads, missing endpoint covers, junction gaps, cavity/duct overlap, route-route overlap, bad clearances, missing readback, missing periodic/Floquet face pairs, or stale figures.
6. **Screen**: use reduced k-point solves only for ranking or reverse-engineering diagnostics. Do not treat screening as final validation.
7. **Classify**: for clean two-band or few-band candidates, classify band resemblance, contact point, tracking continuity, subspace quality, and contamination before changing geometry.
8. **Recheck**: validate winners with the required full k-path, projection/mode tracking, participation/leakage, and target-specific metrics.
9. **Decide**: if the branch is saturated, geometry is invalid, tracking is unreliable, or the effective model is wrong, stop sweeping and change the model class or hypothesis. If the model resembles a different coherent target, preserve it as a reverse-engineered diagnostic candidate.
10. **Synchronize**: update reports, manifests, metrics, figures, handoffs, and `_stage_docs` copies before calling a stage complete.

## Hard Stops

- Stop before solve or model save when permission is absent or unclear.
- Stop before solve when any geometry guard fails.
- Stop before downstream candidate generation when a required route sign, boundary condition, Fourier/locality property, or model assumption is unverified.
- Stop before re-tuning a route sign when the route already has valid isolated sign evidence; diagnose full-network loading, self-energy, boundary convention, Fourier leakage, or probe/H_eff mapping first.
- Stop when visual inspection contradicts metrics; update the guard so the issue becomes machine-checkable.
- Do not use fixed mode indices, raw eigenfrequency scatter, or a visually plausible plot as proof of band matching.
- Stop before final success language when `final_acc`, stage pass, BCP pass, or final acceptance is blocked; continue narrower legal diagnostics when available.

## Common Mistakes

| Mistake | Correct action |
|---|---|
| Treat fixed mode numbers as physical bands | Use pressure/field overlap, cavity/subspace projection, or mode tracking |
| Treat reduced k-point screening as acceptance | Recheck with the full target k-path and tracking |
| Let `final_acc` block all investigation | Downgrade to a legal diagnostic request and state that final success is not claimable |
| Throw away a clean band pair because it misses the original target | Enter Reverse Engineering Mode and quantify the alternative target it resembles |
| Call visual resemblance success | Use band-resemblance metrics, contact classification, tracking, subspace, and contamination audits |
| Treat an X-point or BCP-like near contact as final topology | Classify contact location and gap quality first; reserve BCP/topological success for final gates |
| Mix AB-only and full-H targets | State the active Hamiltonian and gate separately |
| Treat route-level negative coupling as full-network success | Keep route sign, AB-only, and full-H/projection gates separate |
| Re-tune a verified negative route after full-network failure | Check AB_same, diagonal routes, same-sublattice self-energy, boundary phase convention, route-route overlap, and probe/H_eff mapping first |
| Trust COMSOL/PowerShell stdout for non-ASCII paths | Verify UTF-8 CSV/JSON manifests and actual file existence |
| Let static scans self-match forbidden strings | Split sentinel strings and scan only intended files |
| Add pads to hide bad contacts | Redesign routes with real joints/covers and guard metrics |
| Ignore route-route overlap because cavities do not overlap | Compute route-pair overlap/clearance and block screening if positive |
| Fix only `.mph` or only a schematic | Patch builder, guard/analyzer, tests, and regenerated figures together |
| Keep sweeping widths after architecture failure | Reformulate topology, boundary representation, probes, or effective model |
