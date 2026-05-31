---
name: comsol-phononic-modeling
description: "Use when Codex works on COMSOL-based phononic, sonic-crystal, acoustic metamaterial, elastic-wave, or periodic wave-physics modeling: unit-cell geometry, Bloch/Floquet boundary conditions, band structures, eigenfrequency studies, Brillouin-zone k-paths, coupling routes, defect/cavity modes, topology/BCP or AB-only workflows, projection/mode tracking, geometry guards, manufacturability audits, solver runners, or staged Java/Python COMSOL evidence chains."
---

# COMSOL Phononic Modeling

## Purpose

Use this skill for guarded COMSOL modeling of periodic wave systems: acoustic pressure models, elastic or structural phononic crystals, sonic crystals, acoustic metamaterials, coupled cavity/duct networks, and related band-structure workflows. Treat local files and generated evidence as authoritative; never fill missing COMSOL evidence with assumptions.

## First Moves

1. Read the current project guidance (`AGENTS.md`, handoff, README, or stage docs), then inspect the newest `reports/`, manifests, logs, and output directories.
2. Identify the active physics branch: acoustics, elasticity, multiphysics, AB-only audit, full Hamiltonian/BCP, isolated route calibration, geometry-only preflight, or post-processing only.
3. Record permissions before acting:
   ```text
   solve_permission = true|false
   model_save_permission = true|false
   image_export_permission = true|false
   cudss_permission = false unless explicitly and safely authorized
   ```
4. Use CodeGraph for structural questions about builders, runners, analyzers, and symbol call paths. Use literal file reads for CSV/JSON/log/Markdown evidence.
5. Prefer the repo's own Java/Python COMSOL runners and file-evidence chain. Use external COMSOL tools only when the current project explicitly enables them.

## Reference Map

Load only the references needed for the task:

- `references/project-protocol.md` for staged work, permissions, artifacts, documentation sync, and decision gates.
- `references/geometry-hard-rules.md` for manufacturable geometry, route contact, route-route overlap, periodic tiling, cavities, ports, and visual audits.
- `references/band-and-solver-validation.md` for Bloch/Floquet setup, k-paths, solver configuration, band tracking, target matching, and reporting.
- `references/coupling-sign-and-heff.md` for route-level positive/negative coupling validation, two-cavity/two-layer/bilayer even-odd sign rules, full-network contamination, Fourier leakage, and probe/H_eff assembly diagnostics.
- `references/ab-only-ratio-corrected-fitting.md` for AB-only/no-AA-BB/no-ABdiag HAB fitting: free-coefficient diagnosis, conservative ratio-corrected geometry candidates, diagnostic gates, and minimal full41 verification.
- `references/troubleshooting.md` for COMSOL Java/API failures, Windows paths, locked `.mph`, static scans, image/export pitfalls, and recovery patterns.

## Workflow

1. **Orient**: locate the latest real evidence boundary, current target, input model(s), output directory, and prior failure reason.
2. **Contract**: write or verify the physics and geometry contract before modeling: lattice, unit cell, route/feature list, boundary conditions, signs/phases, material parameters, target metrics, and hard guards.
   When a coupling sign matters, separate route-level sign certification from full-network, AB-only, and full-H acceptance.
3. **Preflight**: compile/check scripts, run static scans, verify paths, and run no-solve guards before expensive COMSOL jobs.
4. **Build geometry**: generate only continuous, named, inspectable, manufacturable geometry. Save `.mph` only when authorized and only to stage-local output directories.
5. **Guard**: fail fast on geometry defects: pads, missing endpoint covers, junction gaps, cavity/duct overlap, route-route overlap, bad clearances, missing required terms, or stale figures.
6. **Screen**: use reduced k-point solves only for ranking. Do not treat screening as final validation.
7. **Recheck**: validate winners with the required full k-path, projection/mode tracking, and target-specific metrics.
8. **Decide**: if the branch is saturated, geometry is invalid, tracking is unreliable, or the effective model is wrong, stop sweeping and change the model class or hypothesis.
9. **Synchronize**: update reports, manifests, metrics, figures, handoffs, and `_stage_docs` copies before calling a stage complete.

## Hard Stops

- Stop before solve or model save when permission is absent or unclear.
- Stop before solve when any geometry guard fails.
- Stop before downstream candidate generation when a required route sign, boundary condition, Fourier/locality property, or model assumption is unverified.
- Stop before re-tuning a route sign when the route already has valid isolated sign evidence; diagnose full-network loading, self-energy, boundary convention, Fourier leakage, or probe/H_eff mapping first.
- Stop when visual inspection contradicts metrics; update the guard so the issue becomes machine-checkable.
- Do not use fixed mode indices, raw eigenfrequency scatter, or a visually plausible plot as proof of band matching.

## Common Mistakes

| Mistake | Correct action |
|---|---|
| Treat fixed mode numbers as physical bands | Use pressure/field overlap, cavity/subspace projection, or mode tracking |
| Treat reduced k-point screening as acceptance | Recheck with the full target k-path and tracking |
| Mix AB-only and full-H targets | State the active Hamiltonian and gate separately |
| Treat route-level negative coupling as full-network success | Keep route sign, AB-only, and full-H/projection gates separate |
| Re-tune a verified negative route after full-network failure | Check AB_same, diagonal routes, same-sublattice self-energy, boundary phase convention, route-route overlap, and probe/H_eff mapping first |
| Trust COMSOL/PowerShell stdout for non-ASCII paths | Verify UTF-8 CSV/JSON manifests and actual file existence |
| Let static scans self-match forbidden strings | Split sentinel strings and scan only intended files |
| Add pads to hide bad contacts | Redesign routes with real joints/covers and guard metrics |
| Ignore route-route overlap because cavities do not overlap | Compute route-pair overlap/clearance and block screening if positive |
| Fix only `.mph` or only a schematic | Patch builder, guard/analyzer, tests, and regenerated figures together |
| Keep sweeping widths after architecture failure | Reformulate topology, boundary representation, probes, or effective model |
