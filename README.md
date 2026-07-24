# COMSOL Phononic Modeling Skill

**English** | [简体中文](README.zh-CN.md)

An evidence-gated modeling skill for COMSOL phononic crystals, acoustic
metamaterials, elastic-wave crystals, cavity–duct networks, and topological
acoustics.

It turns a plausible theoretical design into an auditable engineering chain:

```text
research question
→ target operator and falsification test
→ formal 3D physical model
→ deterministic geometry, selections, and template
→ pilot runs and convergence checks
→ finite-element eigenvector projection
→ claims bounded by the available evidence
```

The operational entry point is [`SKILL.md`](SKILL.md). For the complete Chinese
documentation, read [`README.zh-CN.md`](README.zh-CN.md).

## Scope

Use this skill for:

- 3D phononic crystals, sonic crystals, acoustic metamaterials, and cavity–duct networks;
- Pressure Acoustics, Solid Mechanics, and coupled acoustic–structure models;
- Bloch–Floquet unit cells, supercells, finite ribbons, and finite devices;
- bands, complete gaps, defect modes, edge states, TL/STL/IL, and localized modes;
- Wannier–Stark ladders and Landau–Zener studies;
- strict FE eigenvector projection, QGT, Wilson loops, and topology evidence;
- COMSOL Java builders, fixed MPH templates, MATLAB/Python drivers, and Batch jobs;
- geometry, periodic-pair, selection, mesh, solver, projection, and claim-boundary audits.

This repository is not a collection of ready-made `.mph` models and does not
include COMSOL, MATLAB, or their licenses. Invoking the skill does not itself
authorize opening, building, meshing, solving, exporting, or saving a COMSOL
model.

## Modeling Principles

### 1. Define the claim before drawing geometry

Choose the formal model from the observable that must be demonstrated.

| Research target | Primary formal model |
|---|---|
| Bulk bands or a complete gap | 3D periodic unit cell + Eigenfrequency |
| Defect mode, localization, or Q | 3D supercell or finite defect cavity |
| Waveguide and bend loss | 3D periodic/finite waveguide + ports or radiation treatment |
| TL, STL, or IL | 3D finite device + physical fluid regions + Port/PML/BEM |
| Static WSL or avoided crossing | 3D finite-gradient ribbon with retained periodic direction(s) |
| Dynamic LZT | calibrated static model + native-FE transient field and projection |
| Edge, hinge, or corner evidence | bulk cell + correctly terminated finite geometry |
| Bulk topology | eigenvector/projector workflow over the required parameter space |

Write down the observable, allowed approximations, and a falsifying test before
selecting geometry.

### 2. Keep formal deliverables genuinely 3D

Two-dimensional lattice coordinates, work planes, cross-section sketches,
tight-binding Hamiltonians, and reduced-order models may guide or diagnose a
model. They do not replace the formal 3D COMSOL deliverable.

Choose physics deliberately:

- use Pressure Acoustics for rigid-wall cavity–duct networks;
- use Solid Mechanics for volumetric elastic phononic crystals;
- use Pressure Acoustics + Solid Mechanics + Acoustic–Structure Boundary for
  bidirectionally coupled fluid–solid models;
- use PML/BEM for finite open-radiation problems, not periodic eigenfrequency cells;
- use Shell/Beam only as explicitly labeled reduced comparisons.

### 3. Map the target operator to physical modules

Decompose the target Hamiltonian or dynamical operator into:

- onsite terms;
- intracell and intercell couplings;
- longer-range terms;
- complex-phase, orbital, or pseudospin structure;
- boundary, loss, and external-field terms.

Assign each term a physical mechanism and an independent calibration test.
Cavity resonances may control onsite terms, necks/ducts/ligaments may control
coupling, and Floquet boundaries supply lattice-translation phase. A passive
scalar pressure channel cannot be assumed to implement arbitrary complex
hopping; an actual mechanism must be modeled and verified.

Keep these claims distinct:

```text
dispersion resemblance
≠ effective-operator support
≠ strict operator reproduction
≠ topological proof
```

### 4. Make geometry encode the intended graph

Cavities, ducts, struts, skins, walls, and defects must have real 3D volume.
Cross-cell features must preserve the intended physical adjacency across a
periodic cut.

After every geometry rebuild, recheck:

- fluid, solid, material, and PML domains;
- acoustic–structure interfaces;
- periodic source/destination areas, normals, translations, and pairing;
- ports, integration domains, and projection domains;
- disconnected pieces, overlaps, slivers, zero thickness, and fabrication clearances.

Use stable named selections for physical meaning. Do not bind long-lived physics
to final entity IDs.

### 5. Build finite boundaries from the finite graph

Blindly cropping a periodic cavity–duct geometry can leave sealed intercell
stubs. Those stubs add acoustic compliance/inertance or elastic mass/stiffness;
they are not equivalent to deleting a missing-neighbor coupling.

For ribbons and finite devices:

1. generate only connections present in the finite graph;
2. omit every connection crossing an open boundary;
3. close the exterior with the intended physical termination;
4. freeze interior cells and bulk coupling modules;
5. calibrate boundary onsite/self-energy corrections separately from bulk parameters;
6. compare with the exact finite target operator at the same sampled momenta;
7. require localization, projected-gap, mode-identity, mesh, and size-convergence evidence.

### 6. Separate static WSL, dynamic LZT, and topology

Use an explicit evidence ladder:

```text
zero-field calibration
→ static WSL ladder
→ static avoided crossing and identity exchange
→ reduced-model dynamic candidate
→ solved native-FE transient field
→ verified transient solution-vector extraction
→ time-dependent native-FE band projection
→ remote-band leakage and dynamic P_LZ
```

A static avoided crossing is not dynamic LZT. A reduced-model probability is not
a native-FE probability. A completed transient solve is not a completed
projection. Localized fields, band gaps, highlighted points, or participation
proxies do not independently prove topology.

## Four-Layer Production Architecture

```mermaid
flowchart LR
    A["Deterministic Java builder"] --> B["Read-only MPH template<br/>manifest + readback"]
    B --> C["MATLAB/Python scientific driver<br/>parameters, tracking, projection"]
    C --> D["Java / COMSOL Batch<br/>job blocks + checkpoints"]
    D --> E["Lightweight results, logs,<br/>and evidence contract"]
```

| Layer | Responsibility |
|---|---|
| Java builder | Parameters, 3D geometry, named selections, materials, physics, mesh sequence, Study/Solver, and stable result nodes |
| MPH template | Stable model tree, fixed tags, version, hash, and parameter-update boundaries |
| Scientific driver | Job-local template copies, parameter sweeps, mode tracking, FE projection, and postprocessing |
| Batch jobs | Isolated job directories, parameter blocks, logs, checkpoints, solver gates, and recoverable execution |

Geometry or route changes require Geometry, selection, and Mesh rebuilds. Adding,
deleting, or renaming model-tree nodes requires a new builder/template version.

## Strict Finite-Element Validation

Raw frequency order is not a reliable band identity near degeneracies or avoided
crossings. Use overlap, symmetry, energy participation, and subspace tracking.

A strict FE projection workflow should:

1. extract complete complex eigenvectors with `mphgetu`;
2. obtain DOF mapping and coordinates with `mphxmeshinfo`;
3. cross-check against `mphinterp` or equivalent field samples;
4. construct and verify the FE mass/energy inner product;
5. orthonormalize the physical reference basis;
6. check Gram conditioning and projector Hermiticity/idempotency;
7. enforce projection weights within numerical tolerance of `[0,1]`;
8. establish mode-count, mesh, and parameter-grid convergence;
9. only then calculate Wilson loops, QGT, or topological invariants.

## Solver and Evidence Gates

Do not enable cuDSS from DOF count or total VRAM alone:

```text
accepted mesh and quality
→ frozen model/mesh signature
→ same-mesh cuDSS minimum-memory probe
→ live free VRAM immediately before launch
→ required <= 0.85 × free and signatures match
```

Missing estimates, signature mismatches, or GPU-query failures trigger a
conservative CPU MUMPS fallback, followed by host RAM and temporary-disk checks.

Record these states separately:

```text
backend configured
backend actually used
matrix assembled
solve completed
results extracted
physics accepted
```

## Installation

Clone the repository into the Codex skills directory using the skill folder name
`comsol-phononic-modeling`.

### Windows PowerShell

```powershell
$phononicSkillDir = Join-Path $env:USERPROFILE ".codex\skills\comsol-phononic-modeling"
git clone https://github.com/tsukimori-dev/comsol-phononic-modeling-skill.git $phononicSkillDir
```

### macOS / Linux

```bash
git clone https://github.com/tsukimori-dev/comsol-phononic-modeling-skill.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/comsol-phononic-modeling"
```

For an existing clone, run `git pull --ff-only` inside the skill directory.

## Example Prompts

Invoke the skill explicitly as `$comsol-phononic-modeling`.

```text
Use $comsol-phononic-modeling to design the model tree, parameter table,
selection contract, and build-only acceptance gates for a formal 3D Kagome
cavity–duct Bloch unit cell. Do not run COMSOL.
```

```text
Use $comsol-phononic-modeling to audit whether this finite ribbon retained
sealed intercell stubs and propose a canonical missing-neighbor reconstruction.
```

```text
Use $comsol-phononic-modeling to assess the current WSL/LZT evidence. Report
the static ladder, avoided crossing, ROM dynamics, native transient field, and
FE projection as separate states. Do not upgrade an unpassed claim.
```

```text
Use $comsol-phononic-modeling to plan a five-point, two-mode-count strict FE
projector pilot, including fail-fast stopping conditions.
```

## Stage Contracts

[`assets/stage-contract.template.json`](assets/stage-contract.template.json)
starts fail-closed with `PREPARED_NOT_RUN`.

Create a contract:

```bash
python scripts/create_stage_contract.py KAGOME_UC_BUILD contracts/kagome_uc_build.json --model-family "3D periodic Kagome unit cell" --mode build --target "deterministic geometry and readback"
```

Validate it:

```bash
python scripts/validate_stage_contract.py contracts/kagome_uc_build.json --json
```

Verify artifact paths, sizes, and SHA-256 values when those fields are recorded:

```bash
python scripts/validate_stage_contract.py contracts/kagome_uc_build.json --check-files --json
```

The validator rejects common claim escalation, including:

- build/save/solve claims without permission;
- execution flags inside a `PREPARED_NOT_RUN` stage;
- operator-reproduction claims without a strict FE projector;
- dynamic-LZT claims without transient FE projection and leakage gates;
- bulk–boundary claims without bulk invariants, boundary evidence, and size convergence;
- invalid, stale, or superseded artifacts used as evidence;
- final acceptance without a frozen hash and independent reopen verification.

## Repository Layout

```text
.
├── SKILL.md                         # operational skill entry point
├── README.md                        # English project overview
├── README.zh-CN.md                  # complete Simplified Chinese overview
├── agents/openai.yaml               # Codex UI metadata
├── references/                      # task-specific modeling standards
├── assets/stage-contract.template.json
├── scripts/create_stage_contract.py
├── scripts/validate_stage_contract.py
└── tests/test_stage_contract_tools.py
```

Reference map:

- [`model-design-method.md`](references/model-design-method.md): research question to model family;
- [`3d-model-architecture.md`](references/3d-model-architecture.md): layered architecture, templates, and provenance;
- [`geometry-selections-and-mesh.md`](references/geometry-selections-and-mesh.md): geometry, selections, periodic pairs, and mesh;
- [`theory-to-physical-operator.md`](references/theory-to-physical-operator.md): operator-to-physics mapping;
- [`bloch-bands-and-fe-projection.md`](references/bloch-bands-and-fe-projection.md): band tracking and strict FE projectors;
- [`wsl-lzt-and-topology.md`](references/wsl-lzt-and-topology.md): WSL, LZT, and topology evidence;
- [`finite-boundaries-and-devices.md`](references/finite-boundaries-and-devices.md): finite terminations and devices;
- [`solver-production.md`](references/solver-production.md): production solving and GPU/CPU gates;
- [`evidence-contract.md`](references/evidence-contract.md): state, permission, and evidence contracts;
- [`failure-recovery.md`](references/failure-recovery.md): minimal discriminating tests and recovery.

## Local Validation

The stage-contract tools depend only on the Python standard library:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
python -m compileall -q scripts tests
```

The current tests cover the fail-closed template, permission consistency, model
save gates, same-mesh cuDSS gating, strict projection and dynamic-LZT claims,
invalid artifacts, final acceptance, and geometry-only delivery.

## Claim Language

Prefer explicit states over a generic “success”:

```text
PLANNED
PREPARED_NOT_RUN
BUILT_NOT_MESHED
MESHED_NOT_SOLVED
SOLVED_NOT_EXTRACTED
EXTRACTED_NOT_VALIDATED
VALIDATED_WITH_SCOPE
PHYSICS_FAIL
FINALLY_ACCEPTED
```

Report model generation, mesh completion, solve completion, result extraction,
physics validation, and final acceptance independently.

## License

[MIT License](LICENSE)
