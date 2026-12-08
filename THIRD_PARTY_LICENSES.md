# Third-Party Licenses, Provenance, and Redistribution Boundaries

This repository contains original reproduction scripts, independent Lean 4 proofs, independently generated CalculiX finite-element meshes/results, benchmark summaries, plots, and technical audit documentation. It is licensed under the **Apache License 2.0** (see [LICENSE](LICENSE)), matching the upstream FormalGen codebase.

## Upstream Codebase

- **FormalGen** (`https://github.com/lamm-mit/FormalGen`, pinned commit `84c9d2a565a9c4be022d13d3ca33522b044030e4`)
  - **License:** Apache License 2.0 (see [LICENSE](LICENSE)).
  - **Usage:** Cloned cleanly at setup time into `.work/upstream/` (not vendored inside this repository). All upstream Lean libraries (`Prelude`, `Dyn`, `Static`), verification modules (`formalgen/verification.py`, `formalgen/lean_static.py`, `formalgen/discovery.py`, `formalgen/testing.py`, `formalgen/simulation.py`), and bundled examples remain untouched at the pinned upstream commit.

## External Toolchains (Fetched at Setup, Not Vendored)

- **Lean 4 (`v4.12.0`) and Mathlib 4 (`809c3fb3b5c8f5d7dace56e200b426187516535a`):** Apache License 2.0. Installed via `elan` or release tarball by `scripts/setup.sh`.
- **CalculiX (`ccx` `2.23`):** GNU General Public License (GPL). Installed via official upstream Linux tarball (`dhondt.de`) or `conda-forge` (`calculix=2.23`). Only our own self-generated input decks (`.inp`) and reaction summaries (`.dat`) are committed.
- **Python Scientific Stack (`sympy`, `numpy`, `scipy`, `matplotlib`, `networkx`, `z3-solver`, `jax`, `openai`):** MIT / BSD / Apache-2.0 licenses; installed into `.venv/`.
- **Local Open-Weights LLM (optional live-agent experiment):** `Qwen3-30B-A3B-Instruct-2507` (Apache-2.0) served locally via Ollama; weights are not included.

## Publications and Restricted Data (Explicitly Excluded — Not Vendored)

No third-party paper PDFs, HTML copies, publisher XML files, or corpus full texts are vendored in this repository:

| Source | Identifier / URL | License / Access | How to Obtain |
|---|---|---|---|
| Marom & Buehler (2026), *FormalGen* | `https://arxiv.org/abs/2611.41809` | **CC BY-NC-ND 4.0** (no derivatives / non-commercial; excluded) | Download directly from arXiv (`scripts/fetch_sources.sh` verifies SHA-256) |
| Moulton, Oliveri & Goriely (2020), *PNAS* 117(51):32226–32237 | `https://doi.org/10.1073/pnas.2016025117` (Oxford ORA copy) | Repository / publisher terms (excluded) | Fetch via `scripts/fetch_sources.sh` (matches upstream `plant_phototropism` SHA-256 `19faeeffa...`) |
| Her & Lin (2010), *Sensors* 10:719–733 | `https://doi.org/10.3390/s100100719` | CC BY 3.0 (excluded to keep repo lean) | Fetch via `scripts/fetch_sources.sh` |
| Wegst (2011), *JMBBM* 4(5):744–755 | `https://doi.org/10.1016/j.jmbbm.2011.02.013` | Elsevier paywalled (excluded) | Obtain via institutional subscription; equations traced via FormalGen Supplementary Eq. 2 |
| Sato, Inoue & Shima (2017), *PLOS ONE* 12(5):e0175029 | `https://doi.org/10.1371/journal.pone.0175029` | CC BY 4.0 (excluded) | Download from PLOS ONE (`scripts/fetch_sources.sh`) |
| 2,225-paper corpora full texts | `lamm-mit/FormalGen/corpus/{bioinspired,physics}.csv` | Metadata lists only in upstream; copyrighted publisher full texts | Retrieve individually from Web of Science / publishers using upstream search queries |
