# Project Protocol

## Scope

Use this protocol for COMSOL phononic, sonic-crystal, acoustic metamaterial, elastic-wave, or other periodic wave-physics projects where Codex must build models, inspect `.mph` files, run staged solvers, compare bands, or maintain a reproducible evidence chain.

The protocol is intentionally stage-based because COMSOL modeling failures often come from skipping evidence: a geometry that "looks fine" may be unprintable, a solver result may be on the wrong mode branch, and a figure may be stale. Each stage should leave machine-readable proof of what happened.

## Orientation Checklist

Before touching geometry, solver settings, reports, or scripts:

1. Read the current project guide: `AGENTS.md`, `README`, handoff, lab notebook, or newest stage summary.
2. Inspect newest `reports/`, manifests, logs, and output directories.
3. Identify the active model class:
   - pressure acoustics,
   - elastic/solid mechanics,
   - coupled acoustic-structure,
   - reduced tight-binding/effective-H post-processing,
   - geometry-only preflight,
   - isolated fixture calibration,
   - full periodic band structure.
4. Identify the lattice, unit cell, dimensionality, material model, boundary conditions, and target k-path.
5. Identify current permissions: solve, save `.mph`, image export, GPU/direct solver settings, external files.
6. Record source `.mph`, output `.mph`, report paths, and stage directory before running COMSOL.
7. Prefer current local evidence over memory, old summaries, or historical stage names.

## Permission Contract

Every material stage should record:

```text
solve_permission = true|false
model_save_permission = true|false
image_export_permission = true|false
cudss_permission = false unless explicitly authorized and justified
```

Rules:

- Do not solve without current solve permission.
- Do not save `.mph` without current save permission.
- Do not use COMSOL image export unless explicitly requested; script figures are usually better for audits.
- Do not enable cuDSS or other special solver backends unless the stage explicitly allows it.
- Do not inherit permission silently from a prior stage; write it into runner status and summary.
- If a user authorizes a block of work, quote the authorization in metrics/summary and constrain the runner to that block.

## Stage Ladder

Use stage names as evidence boundaries, not decoration:

1. **Readback/preflight**: prove paths, environment, model tree, selections, variables, parameters, and physics interfaces.
2. **Theory/model contract**: define active target, Hamiltonian or PDE form, signs/phases, material parameters, k-path, pass metrics, and forbidden shortcuts.
3. **Geometry contract**: list required solids, voids, routes, ports, boundaries, joints/covers, clearances, and guard thresholds.
4. **Geometry generation**: create or edit `.mph` only when save permission exists; save only under stage-local `model/`.
5. **Geometry guard / visual audit**: compute geometry metrics and generate script figures before solving.
6. **Screening**: reduced k-point solve used only to rank candidates.
7. **Full recheck**: full k-path solve and mode/projection tracking for decision-quality evidence.
8. **Decision**: compare against the target and decide continue/refine/stop/reformulate.
9. **Handoff/docs**: summarize state, artifacts, permissions, next step, and hard rules.

When the user asks for faster progress, batch adjacent contract/guard/doc-only stages, but do not drop metrics, static scans, figures, logs, or `_stage_docs` sync.

## Required Artifacts

Choose artifacts that match the stage:

- Metrics JSON with pass/fail, permissions, counts, and next stage.
- Manifest CSV for generated or selected models; rebuild absolute paths from variant IDs when stdout encoding is unreliable.
- Geometry guard table with defect counts and route-pair audits.
- Solver status JSON and COMSOL stdout/stderr/batch logs for batch runs.
- Frequency/probe/tracked-band tables for solves.
- Ranking table for screening.
- Full recheck metrics and high-symmetry comparison tables.
- Script-generated figures for geometry, k-path, tracked bands, overlays, and residuals.
- Markdown summary/handoff in `reports/`.
- `_stage_docs` copy under `output/_organized_by_stage/<stage>/_stage_docs/`.

Do not call a stage complete until stage-local docs match the latest reports.

Do not delete large stdout, probe, or tracked-band logs just because they are large. First summarize the evidence, preserve the durable reduced tables, and record any compression/archive path in the stage docs.

## Engineering Planning

Pick the next branch from evidence:

| Evidence | Likely branch |
|---|---|
| Missing endpoint/contact/cover | Fix geometry topology and covers |
| Cavity/duct overlap | Move or reroute; do not solve |
| Route-route overlap | Add route-pair guard, change layer/topology/clearance, regenerate `.mph` and figures |
| Boundary selection uncertainty | Add named selections or runtime readback |
| Isolated route sign fails | Rebuild isolated fixture or route mechanism |
| Target Fourier term energy low | Reformulate boundary/effective model |
| Reduced screening winner fails full recheck | Inspect leakage/tracking; do not trust screening |
| Mode tracking unreliable | Repair probes/subspace/tracking before geometry sweeps |
| Width sweeps give tiny improvements | Stop blind sweeps and change topology or assumptions |

## Documentation Style

Use the project's language. Write short, concrete summaries:

- what actually ran,
- what was only planned,
- what was inferred from post-processing,
- what was blocked by permission,
- what is safe or unsafe to do next.

For band comparisons, explain why the simulated band does or does not match the target; do not provide only plots or raw numbers.
