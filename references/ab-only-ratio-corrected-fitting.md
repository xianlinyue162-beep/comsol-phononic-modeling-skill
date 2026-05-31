# AB-Only Ratio-Corrected HAB Fitting

Use this reference when an AB-only or no-AA-BB diagnostic branch has a clear HAB theory target but the projection-tracked COMSOL bands still miss the target gap shape. Keep this separate from full-H / route1 BCP acceptance.

## Trigger

- Active model is AB-only, such as `Haa=0`, `Hbb=0`.
- Same-sublattice terms are intentionally absent, for example no `AA_x_neighbor` and no `BB_y_neighbor`.
- A route such as `AB_diag_two_boundary` may be intentionally removed for a no-ABdiag counterfactual.
- Projection tracking is reliable, but mapped theory vs COMSOL still has a systematic gap-shape mismatch.
- The mismatch is in high-symmetry ratios, not just in absolute Hz scale.

## Core Method

1. State the diagnostic boundary first.
   Record that the branch is AB-only/HAB calibration, not route1/full BCP progression or final acceptance.

2. Compare gap shape, not only overlay appearance.
   Always record `Gamma:X:M:Y:Gamma` normalized to the `M` gap, gap-shape RMSE, overlay RMSE in Hz, and minimum projection overlap.

3. Fit a free effective HAB model.
   For a no-ABdiag three-term target, fit:

   ```text
   HAB = c0 + cx exp(i kx) + cy exp(-i ky)
   ```

   If this free fit has small residual while the equal-coefficient theory does not, the dominant problem is effective coefficient imbalance, not tracking failure. Interpret the coefficients as an effective readout of `AB_same`, `AB_x_plus`, and `AB_y_minus`.

4. Convert coefficient imbalance into geometry candidates conservatively.
   Do not assume width-to-coupling response is linear. Create an exact-ratio candidate plus interpolated step candidates, such as 50%, 75%, and symmetric-neighbor variants.

5. Pass the stage gate before any builder or solve.
   Add or use a diagnostic exception only when needed, with:

   ```text
   diagnostic_only = true
   route1_progression_allowed = false
   final_acceptance_allowed = false
   image_export_permission = false
   cudss_permission = false
   ```

   For geometry-only builders, set `solve_permission=false` and `model_save_permission=true`.

6. Build geometry-only/no-solve candidates first.
   Save `.mph` only under the stage-local `output/_organized_by_stage/<stage>/model/` directory unless the user explicitly asks for an extra branch copy. Guard all candidates for missing endpoints, junction gaps, cavity/duct overlap, route-route overlap, forbidden AA/BB features, and removed ABdiag remnants.

7. Solve the minimum number of candidates.
   First solve one calibrated candidate to measure response. If it overshoots, choose an interpolated candidate instead of full41-solving every candidate. Use reduced-k screening only for ranking; use full41 projection tracking for the claim.

8. Decide from metrics.
   A good AB-only diagnostic success has high projection overlap, normalized gap ratios close to the theory, and a much lower gap-shape RMSE than the source. Report whether the result is diagnostic success only.

## Pattern From A Successful Run

The successful pattern was not "apply the exact coefficient ratio and stop." The exact-ratio candidate overshot. The interpolated 50% step was the useful candidate.

Example evidence shape:

```text
source tracked ratio = 0.549445:0.202436:1.000000:0.227040:0.549445
target ratio         = 0.333333:0.333333:1.000000:0.333333:0.333333
exact-ratio result   = 0.085528:0.454750:1.000000:0.436953:0.085528
50% step result      = 0.321858:0.326642:1.000000:0.327600:0.321858
```

Interpretation:

- The free-coefficient diagnosis was right: `AB_same` was effectively too weak relative to `AB_x_plus` and `AB_y_minus`.
- The exact geometry ratio was too aggressive because width-to-coupling response was nonlinear.
- A mid-step candidate can land near the target with far fewer solves than a blind sweep.

## Reporting Checklist

- Gate output: allowed diagnostic exception, with route1 progression and final acceptance disabled.
- Geometry metrics: candidate count, guard pass count, no AA/BB, no ABdiag, no overlaps.
- Solver metrics: solver exit code, k-point count, model save permission, no cuDSS, no COMSOL image export.
- Tracking metrics: min projection overlap and endpoint consistency if available.
- Fit metrics: normalized gap-shape RMSE, overlay RMSE, high-symmetry gap ratios.
- Artifacts: metrics JSON, tracked CSV, full eigenfrequency CSV, overlay PNG, complete-band PNG, and solved `.mph` manifest.
- Save evidence: if copying `.mph` to a branch folder on user request, verify file size and SHA256 against the stage-local source.

## Common Mistakes

| Mistake | Correct action |
|---|---|
| Treating a fitted map as acceptance | Label it as visualization/diagnostic; acceptance uses projection-tracked metrics |
| Jumping from AB-only success to full BCP success | Keep AB-only/HAB calibration separate from route1 full-H gates |
| Applying exact coefficient ratios once | Include interpolated candidates and expect nonlinear response |
| Full41-solving every candidate first | Build no-solve candidates, guard them, then solve the smallest informative subset |
| Trusting COMSOL stdout paths on Chinese Windows paths | Reconstruct paths from stage manifests and verify `Path.exists()` / hashes |
| Saving branch `.mph` as the only copy | Keep the stage-local `.mph` authoritative; branch copies are convenience artifacts |
