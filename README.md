# COMSOL Phononic Modeling Skill

A Codex skill for guarded COMSOL workflows in phononic crystals, sonic crystals, acoustic metamaterials, elastic-wave systems, and periodic wave-physics projects.

The skill emphasizes evidence-first modeling:

- explicit solve/save/image/cuDSS permissions,
- staged contracts and decision gates,
- manufacturable geometry rules,
- Bloch/Floquet boundary verification,
- projection or mode tracking instead of fixed mode indices,
- route-level coupling sign checks kept separate from full-network acceptance,
- compact machine-readable reports for every meaningful stage.

## Contents

```text
SKILL.md
agents/openai.yaml
references/
```

`SKILL.md` is the entry point. The `references/` directory contains focused guidance for staged project protocol, geometry guards, band validation, coupling-sign diagnostics, AB-only ratio correction, and COMSOL troubleshooting.

## Installation

Copy this directory into your Codex skills directory:

```bash
~/.codex/skills/comsol-phononic-modeling
```

Then invoke it in Codex when working on COMSOL phononic or periodic wave-modeling tasks:

```text
$comsol-phononic-modeling
```

## Scope

This repository contains process guidance only. It does not include COMSOL model files, solver outputs, private project reports, or generated artifacts.

## License

MIT License. See `LICENSE`.
