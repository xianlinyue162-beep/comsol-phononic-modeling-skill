# Finite Boundaries and Devices

## Contents

1. Derive the finite graph
2. Avoid crop-stub boundaries
3. Calibrate boundary self-energy
4. Build projected-bulk comparisons
5. Validate edge and defect states
6. Validate transmission devices
7. Bound the claim

## Derive the Finite Graph

Construct a finite model from the target real-space connectivity:

1. Choose finite and retained-periodic directions.
2. Enumerate the finite cells/sites.
3. Instantiate all onsite modules.
4. Instantiate only coupling terms whose source and destination exist.
5. Omit terms that cross an open boundary.
6. Build the physical exterior termination.
7. Preserve the interior primitive-cell geometry and modules.

Record:

```text
finite size
termination type
omitted translated terms
retained periodic pairs
interior/boundary parameter differences
source periodic-template hash
```

Do not obtain the final topology solely by clipping a periodic solid.

## Avoid Crop-Stub Boundaries

Cropping a cross-cell tube, ligament, or route can leave a sealed fragment. In an acoustic network, the fragment adds compliance/inertance; in an elastic network, it adds mass/stiffness. This is not equivalent to deleting a missing-neighbor hopping.

Use a canonical missing-neighbor termination:

- generate only complete existing connections;
- omit every connection crossing the finite boundary;
- close the outer cavity/solid with the intended wall or free/fixed boundary;
- verify zero periodic faces in the finite direction;
- verify retained periodic faces only in the intended direction;
- audit for sealed stubs, floating pieces, and accidental new resonators.

Compare entity counts, boundary-face counts, and route manifests against the finite graph.

## Calibrate Boundary Self-Energy

Even a canonical termination may shift boundary onsite response because the exterior environment differs from the bulk.

Separate:

```text
bulk operator
boundary termination
boundary self-energy compensation
```

Keep interior geometry frozen. Tune only declared boundary-local parameters such as outer cavity volume, local mass, or termination impedance. Allow independent left/right compensation when the two terminations are not symmetry-equivalent.

For every compensation:

- state the physical mechanism;
- list modified boundary modules;
- prove interior modules are unchanged;
- keep a no-compensation control;
- prevent the compensation from becoming a new bulk fit.

## Build Projected-Bulk Comparisons

For a ribbon periodic in `y` and finite in `x`:

1. Solve or reuse a converged periodic bulk model over `(kx,ky)`.
2. At each retained `ky`, compute the bulk frequency envelope over `kx`.
3. Solve the finite ribbon at the same `ky`.
4. Identify modes with verified edge/defect localization.
5. Test whether each mode is strictly inside the projected bulk gap.

Use the same frequency convention, mesh family, material state, and parameter mapping. Store the projected bulk envelope as a hashed input.

## Validate Edge and Defect States

Use multiple checks:

- localization on physical boundary/defect domains;
- low remote-edge or bulk leakage;
- mode/subspace continuity versus momentum;
- position and count relative to the projected bulk gap;
- agreement with the exact finite target Hamiltonian when one exists;
- mesh convergence;
- finite-size convergence;
- termination/control comparison.

A pressure or displacement norm on outer cells is a localization proxy unless derived from a verified FE projector. A rank-connected line is a plotting aid unless overlap tracking is complete.

Compare the solved finite model against the exact finite target, not only the infinite bulk bands. Exact finite-H comparison can distinguish a geometry/termination error from a property of the target Hamiltonian.

## Validate Transmission Devices

For finite attenuators, waveguides, defects, or cavities:

- use physical input/output fluid or structural regions;
- define ports or calibrated source/receiver boundaries;
- use PML/BEM only where open radiation is modeled;
- compute power flux, not a two-point pressure amplitude ratio;
- check mode content and impedance normalization;
- compare baseline and device under the same source/termination;
- run mesh, length/size, and loss sensitivity.

Do not infer TL/STL/IL from a primitive-cell gap without a finite-device calculation.

## Bound the Claim

Keep separate:

```text
localized finite mode observed
strictly inside projected bulk gap
finite target count/dispersion reproduced
finite-size and mesh converged
bulk invariant proven
bulk-boundary correspondence proven
experimentally robust
```

An in-gap localized state can arise from termination tuning or a trivial defect. Require the bulk invariant and controls before calling it topological.
