# Troubleshooting

## Path And Encoding Problems

COMSOL batch logs and shells may mangle non-ASCII paths. Do not trust console echo alone.

Use:

- actual filesystem checks,
- UTF-8 CSV/JSON manifests,
- paths reconstructed from stage + variant ID,
- absolute paths in runner status,
- `Path.exists()` in analyzers.

If stdout says a path is garbled but the manifest and file exist, treat stdout as display evidence only.

## Static Scan Self-Hits

Static scans often catch their own search strings. Avoid false positives:

- Scan only the intended runner/source files.
- Split sentinel strings, e.g. `"model" + ".sol("`.
- Treat disabled environment variables such as `COMSOL_CUDSS_DISABLED_*` as not enabling cuDSS.
- Record a CSV of scan checks and expected values.

Common sensitive strings:

```text
model.sol(
.runAll(
model.save(
Image3D
model.result().export()
linsolver cudss
```

Match carefully and document false positives.

## COMSOL Compile And Batch Failures

Before long runs:

1. Run Python/Java syntax checks.
2. Compile Java runners.
3. Verify source `.mph` and output directories.
4. Run no-solve smoke steps when possible.
5. Record/restore COMSOL preference changes if the runner changes file permissions.

After failure:

1. Read compile log.
2. Read stdout/stderr.
3. Read COMSOL batch log tail.
4. Identify failure class: path, API, geometry, selection, mesh, solver, license, or locked file.
5. Fix the smallest proven cause before rerunning.

Do not rerun a failed long job without inspecting logs.

## Gateblocked Workflow

When a gate returns `BLOCKED`, do not stop thinking and do not reinterpret the blocked action as allowed. Unblock the workflow by reducing scope, fixing missing evidence, or adding a narrow diagnostic exception while keeping final acceptance false.

1. Capture the exact gate command, request name, JSON result, blocked field, and reason.
2. Classify the block:
   - **final-claim block**: `final_acc`, `final_acceptance`, `stage_pass`, BCP/topology success, or "claim success" is blocked;
   - **action block**: solve, model save, export, full-BZ/full41, CUDSS, or other expensive/mutating action is blocked;
   - **diagnostic block**: readback, existing-data postprocess, reduced solve, participation, projection, or inspection draft is blocked;
   - **state/config block**: gate script and stage-state files disagree, request name is too broad, or required evidence files are missing.
3. If only final acceptance is blocked, continue legal diagnostics and write:
   ```text
   final_acceptance_claim = false
   diagnostic_activity = <what was actually allowed and run>
   ```
4. If the request was too broad, run a narrower gate request before stopping. Common request names to try or add are:
   ```text
   readback
   existing_data_postprocess
   reduced_diagnostic_solve
   participation_audit
   projection_consistency_audit
   band_resemblance_diagnostic
   bcp_contact_classification
   versioned_inspection_draft
   ```
5. If the gate is blocked by missing evidence, produce the missing legal artifact first: metrics JSON, manifest, geometry guard, tracking table, raw/tracked comparison, participation/leakage table, or stage summary.
6. If no diagnostic request exists but the user asked for diagnostic work, patch the project's gate/state mechanism only for a named, bounded diagnostic exception. Add a test or recorded gate-check proving:
   ```text
   diagnostic_request = ALLOWED
   final_acceptance_allowed = false
   solve/save/export permissions = only those explicitly needed
   ```
7. If a save is needed only for human inspection, prefer a versioned inspection-draft request. Never overwrite a baseline or promote the draft to final.
8. If all lower-tier diagnostic routes are blocked, report the blocking condition and the smallest project-local change needed to open a diagnostic path.

Never self-set final success fields, final BCP pass, or project completion simply to escape a blocked gate.

## Known Failure Patterns

| Symptom | Likely cause | Fix |
|---|---|---|
| Block size non-positive | Route formula produced zero/negative segment | Add parameter guard or redesign candidate |
| `String.format` failure | Placeholder count mismatch | Compile and count every `%s/%f/%d` |
| `.mph` missing but manifest row exists | Encoding/path mismatch or save outside stage | Rebuild path and verify file exists |
| `.mph` cannot be overwritten | GUI or COMSOL process has file locked | Save to a new stage/fix directory |
| Boundary condition binds wrong face | Numeric boundary ID changed | Use named selections/readback |
| Mesh fails after geometry edit | Sliver, overlap, bad union, tiny clearance | Inspect geometry guard and feature sizes |
| Bands look like vertical stripes | All eigenfrequencies plotted at each k | Plot tracked bands or mode-wide table correctly |
| COMSOL GUI plot opens but does not respond | Missing result tree, dataset, PlotGroup, or in-model k-path variables | Add reproducible dataset/plot group and define the sweep variables inside the `.mph` |
| Screening winner fails full recheck | Reduced k path overfit | Decide from full tracked recheck |
| `final_acc` blocked but the user asked for diagnostics | Final claim and diagnostic work were conflated | Run or add a lower-tier diagnostic request; keep final claim false |
| Gate blocks every request name | Request is too broad or no diagnostic exception exists | Add a named bounded diagnostic request with tests/state evidence |
| BCP or X-point claim blocked | Final topology/contact claim requires stricter evidence | Run contact classification and band resemblance only as diagnostic/candidate evidence |
| User sees route overlap in GUI but guard passes | Guard only checked cavity overlap | Add route-route overlap and pair-clearance metrics |
| User still sees a broken contact after a "fix" | Builder, analyzer, and schematic are out of sync | Patch all three and regenerate `.mph` plus figures |
| Plotting script fails on one Python runtime | Bundled/runtime Python lacks a needed plotting package | Detect a working project Python or document the fallback; do not hardcode a broken runtime |
| Large screening logs look disposable | Probe/stdout tables can be decision evidence | Preserve, compress, or summarize them; do not delete solely because they are large |

## Visual-Inspection Feedback

When the user points to an image or GUI feature:

1. Identify the exact artifact: screenshot, image path, `.mph`, stage, feature names.
2. Trace it to the generator: Java builder, analyzer, schematic script, or COMSOL model.
3. Reproduce the defect with coordinates or a table.
4. Add or update a test/guard metric that fails on the defect.
5. Patch the generator, not only the rendered picture.
6. Regenerate `.mph` when authorized.
7. Regenerate full and route-only audit figures.
8. Verify the metric and show updated artifact paths.

## Route-Route Overlap Recovery

If different routes visually intersect or share volume:

1. Compute 3D bounding-box or COMSOL geometry overlap by route pair.
2. Distinguish allowed face-contact junctions from forbidden positive-volume overlap.
3. Add pair-specific rows for suspected pairs, for example `BB_y_neighbor` vs `AB_y_minus`.
4. Decide whether to fix by layer height, lateral reroute, width, topology, or explicit validated junction.
5. Regenerate stage-local `.mph` and visual audits.
6. Block screening until `route_route_overlap_volume_mm3 = 0` and the pair-specific clearance is acceptable.

## COMSOL API Discipline

Do not guess COMSOL Java API calls when local docs, Javadoc, programming reference, or nearby working runners exist.

Keep changes incremental:

- compile,
- create/load minimal model,
- run geometry,
- verify selections/readback,
- mesh,
- solve only after guards and permissions.

## Plotting And Images

Use script-generated figures for guard illustrations unless the user requests COMSOL export. Generate:

- `1x1` unit-cell view,
- periodic `3x3` or larger tiling,
- route-only contact audit,
- route-pair overlap audit,
- k-path plots,
- theory vs tracked overlay,
- gap-shape/error plots.

Before delivery, check that images exist, are nonblank, labels do not overlap, and the figure corresponds to the current model/stage.

For GUI-replayable `.mph` delivery, include the actual result dataset, one-dimensional plot group, and in-model sweep variables needed by the plot. A plot that only exists in Python post-processing is not the same as a clickable COMSOL GUI plot.

## Artifact Preservation

COMSOL runners can produce very large stdout, probe, and tracked-band tables. Treat them as evidence until the stage summary records what they contain and where the durable reduced tables live. If storage pressure matters, compress or archive them with a manifest rather than silently deleting them.

## File Editing Issues

When editing Chinese Markdown, long handoffs, or path-heavy docs:

- Prefer stable ASCII anchors or marker blocks.
- Preserve hard rules and explicit "pitfall" sections unless the user asks to change them.
- Avoid broad rewrites of historical reports unless requested.
- If `apply_patch` cannot match garbled context, patch around stable headings or replace a bounded block.
