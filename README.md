# FormalGen-Reproduction

Independent reconstruction, formal verification, 3D finite-element reproduction, closed-loop model-repair experiments, and critical audit of **FormalGen: Agentic formalization and verification of physical mechanisms for compositional design** (Lee Marom & Markus J. Buehler, [arXiv:2611.41809](https://arxiv.org/abs/2611.41809); upstream repository [`lamm-mit/FormalGen`](https://github.com/lamm-mit/FormalGen), pinned commit `84c9d2a565a9c4be022d13d3ca33522b044030e4`).

This standalone repository integrates and reconciles two independent reproduction efforts (detailed in [docs/RECONCILIATION.md](docs/RECONCILIATION.md)) while keeping upstream code and restricted literature cleanly unvendored.

---

## Key Findings at a Glance

| Verification Layer | Status | Reconciled Evidence |
|---|---|---|
| **Lean 4.12.0 + Mathlib core & archived certificates** | **Reproduced (4/4)** | Built `Prelude`, `Dyn`, `Static`, passed `DynTest.lean`, recompiled and axiom-audited all **4/4 archived certificates** (`bamboo_radial_gradient`, `radial_certificate`, `plant_phototropism`, and the 246-theorem `sunflower_bamboo` child; `replay.json`, `2904 s` total) plus regenerated **v2** `sunflower_bamboo` (`323` theorems, `394` audited declarations, clean axioms ⊆ `{propext, Classical.choice, Quot.sound}`). |
| **Worked example (`sunflower_bamboo`) analytical & archived replay** | **Reproduced** | All **55 outputs** match `reference.json` to `6.01 × 10⁻¹⁶` (`B_g_D = 6,049.03 N·m²`, `B_g_A = 14,882.38 N·m²`, ratio **`2.46029×`**). Archived CalculiX `.dat` replay passes (`6,090.25` / `14,903.38`, ratio **`2.44709×`**). |
| **Fresh 3D CalculiX 2.23 FEM (`sunflower_bamboo`)** | **Reproduced independently** | Two independent C3D20R deck generators produce bit-for-bit identical moments on the `live.json` meshes (`64` & `384` elems), reproduce all three archived radial resolutions (`n_rad = 4, 6, 8`) to **`< 0.01%`**, reach **`2.44596×`** at `4,608` elements (`n_rad = 12`), and reproduce Supplementary Fig. 1 across 6 fiber angles (`0°–53.13°`) within `0.01%`. |
| **Closed-loop Case 1: Free-layer → Bonded-wall repair** | **Reproduced** | Both wall laws pass Lean (`lean/Endpoint.lean`); CalculiX 2.23 falsifies free-layer diagonal rigidity (`+12.19%` miss > `10%` tolerance) while aligned agrees (`+0.22%`), selecting the bonded-laminate revision (`+0.80%` error) and registering/recompiling it. |
| **Closed-loop Case 2: Euler–Bernoulli → Timoshenko shear repair** | **Reproduced (new mechanism)** | Euler–Bernoulli hollow cantilever passes Lean 4.12.0 (`33/33` theorems) and CalculiX at `L/r_o = 20` (`-0.41%`), but **fails CalculiX at `L/r_o = 5` (`-11.60%`)**. Applying FormalGen `static_path_replacement` (checked by `discovery.check_diagram_edit`) adds Cowper (1966) shear compliance, passes Lean 4.12.0 (`51/51` theorems), and cuts `L/r_o = 5` error to **`+2.29%`**. |
| **Negative controls, proof repair & bundled benchmarks** | **Reproduced** | 8 Lean/emitter negative controls + upstream `repair_proof` verified; Section 4.3 `1.01×` perturbation rejected 3/3 Timoshenko maps; `mutation_benchmark.py` (1 family, 9 controls: `kg 9/9`, `typed 8/9`, `composition` & `kg_contracts` `2/9`); `connection_screen.py` (2 parents: 2 proposed pairs, 0 complete links). |
| **Live local-LLM agentic runs (`Qwen3-30B-A3B-Instruct`)** | **Executed (diagnostic)** | Unmodified `composition.run` and `simulation.test` executed via `local_responses_adapter.py`; succeeded on planning & partial extraction, failed full autonomous completion without `gpt-6-astra`, and uncovered **3 upstream bugs**. |
| **Paper-scale claims (32 mechanisms, 97% rank reduction, 59,653 chains, 27× reuse, 2,225-paper novelty, `gpt-6-astra` yield)** | **Not reproducible from public release** | Public repo releases only **2 of 32** parent mechanisms, **1** mutation, and metadata CSVs without full-text PDFs, witness sets, or model-call receipts. |
| **Physical / experimental validation** | **Not established** | All stiffness tests prescribe fiber angles using synthetic elastic constants; the paper's own JAX bonded-strip test failed (`107.9 MPa` stress vs `7.9 MPa` limit). No fabricated specimen or switching hardware is tested. |

---

## Visual Summary

| Fresh CalculiX 2.23 Convergence (`n_rad = 2, 4, 6`) & Angle Sweep (Effort A) | Fresh CalculiX 2.23 Free vs. Bonded Repair (`n_rad = 2, 4, 8, 12`, Effort B) |
|---|---|
| ![Sunflower-Bamboo FEM & Angle Sweep](figures/sunflower_bamboo_fem_reproduction.png) | ![Free vs Bonded Mesh Convergence](figures/sunflower_bamboo_mesh_nrad_2_12.png) |

| Closed-Loop Revision: Euler–Bernoulli → Timoshenko (Effort A) | FormalGen String Diagram for Pass 2 Timoshenko Mutation |
|---|---|
| ![Closed-Loop Shear Revision](figures/closed_loop_shear_revision.png) | ![Pass 2 Timoshenko String Diagram](figures/pass2_timo_diagram.png) |

---

## Reconstructed Architecture & Epistemological Boundaries

FormalGen couples four stages — **Corpus**, **Compose**, **Discover**, and **Test** — around two distinct gates: LLM **Source Review** and **Lean 4** kernel checking (see [docs/architecture.md](docs/architecture.md) and interactive diagram [docs/architecture.html](docs/architecture.html)).

Critically, four distinct levels of validity must stay separated:
1. **Archived replay vs. fresh execution:** Replaying the 6 released `.dat` files checks arithmetic and hashes (`2.44709×`), whereas fresh C3D20R mesh generation & CalculiX 2.23 execution independently tests discretization and 3D continuum mechanics (`2.4490×` at `n_rad = 6`, `2.44596×` at `n_rad = 12`).
2. **Mathematical validity under encoded assumptions (Lean 4):** Lean certifies domain preservation, nonzero denominators, 6-base SI dimensions, categorical identity/associativity, and agreement with a frozen algebraic/dynamical reference. **A Lean proof is NOT evidence that the encoded model describes physical reality** — both our free-layer wall (`+12.19%` miss) and Euler–Bernoulli stubby beam (`-11.60%` miss) passed Lean with zero `sorry` yet failed 3D FEM.
3. **Numerical simulation validity:** CalculiX tests continuum elasticity under prescribed orientations/BCs, but only for idealized bonded geometry with synthetic constants.
4. **Physical / experimental validity:** Unestablished. Matched Poisson coupling (`Q̄12 = ν_m Q̄22`) holds only at `0°` and `53.13°` (violated by `+21.39%` at `30°`), and switching fibers in a bonded matrix exceeds matrix strength by `>13×` in the paper's own JAX strip test.

---

## Upstream Bugs & Protocol Flaws Identified

1. **`examples/sunflower_bamboo/live.json` mesh-tolerance defect:** Pairs `n_rad = 2` (`64` elems) with `n_rad = 4` (`384` elems) under `mesh_rtol = 0.01`, causing an unavoidable `4.54%` diagonal / `1.89%` aligned discretization jump (`numerical_mismatch`) for any faithful C3D20R solver (whereas the paper's archived study used `n_rad = 4, 6, 8`).
2. **`formalgen/simulation.py:115–119` conflates solver-script divergence with physical falsification:** When a local LLM wrote a JAX Timoshenko script omitting `1/L` and `w`–`φ` coupling (`+300%` mesh change from `N = 16 → 64`, see [results/live_local_llm/jax_v3_divergent_test.py](results/live_local_llm/jax_v3_divergent_test.py)), `simulation.py` broke out of script repair and routed `target_stage = "composition"` (`numerical_mismatch`), falsely blaming a Lean-verified, CalculiX-validated physical model.
3. **`formalgen/composition.py:420` & `443` uncaught crashes on imperfect LLM schemas:** Direct indexing `sources[row['source_id']]` (before `evidence_errors()`) and a raw `assert` on `REFERENCE_LINKS` crash runs instead of returning repair diagnostics.

---

## Repository Map

- **Documentation & Reports**
  - [docs/RECONCILIATION.md](docs/RECONCILIATION.md) — Artifact-by-artifact reconciliation of Effort A and Effort B
  - [docs/architecture.md](docs/architecture.md) · [docs/architecture.html](docs/architecture.html) — FormalGen pipeline, category theory, and trust boundary
  - [docs/claims.md](docs/claims.md) — Claim-by-claim reproduction matrix with denominators, confidence, and next experiments
  - [docs/case_free_to_bonded.md](docs/case_free_to_bonded.md) — Source-to-result trace of sunflower–bamboo and free-layer → bonded-wall repair
  - [docs/report_effort_a.md](docs/report_effort_a.md) — Effort A technical report (independent FEM, angle sweep, Euler–Bernoulli → Timoshenko loop, live local-LLM audit)
  - [docs/report_effort_b_log.md](docs/report_effort_b_log.md) — Effort B decision-by-decision experiment log
- **Lean Proofs (`lean/`)**
  - [lean/Endpoint.lean](lean/Endpoint.lean) — Executable exact-rational free vs. bonded endpoint model and theorems
  - [lean/pass1_eb_certificate.lean](lean/pass1_eb_certificate.lean) — Euler–Bernoulli cantilever certificate (33 theorems, verified)
  - [lean/pass2_timo_certificate.lean](lean/pass2_timo_certificate.lean) — Timoshenko shear-mutation certificate (51 theorems, verified)
- **Runnable Scripts (`scripts/`)**
  - [scripts/setup.sh](scripts/setup.sh), [scripts/env.sh](scripts/env.sh), [scripts/fetch_sources.sh](scripts/fetch_sources.sh) — Environment setup & optional SHA-256 verified source fetcher
  - [scripts/verify_artifacts.py](scripts/verify_artifacts.py), [scripts/check_links.py](scripts/check_links.py) — Fast offline verification & link/hygiene checks
  - `scripts/free_to_bonded/` — Effort B loop (`loop.py`, `bending.py`, `solve.py`, `snapshot.py`, `contracts.py`, `proof_repair.py`, `figure.py`)
  - `scripts/shear_and_llm/` — Effort A scripts (`run_independent_fem.py`, `run_closed_loop_shear_revision.py`, `run_perturbation_test.py` [upstream 11-map Section 4.3 driver], `local_responses_adapter.py`, `run_live_agentic_pipeline.py`, `make_summary_figures.py`)
- **Verified Results (`results/`)**
  - [results/provenance.json](results/provenance.json) — Upstream commit, tool versions, and external source hashes
  - [results/upstream_replay/](results/upstream_replay/replay.json) — 4/4 archived Lean replay & regenerated v2 summary
  - [results/benchmarks/](results/benchmarks/mutation_summary.json) — Bundled mutation & Z3 connection screen outputs
  - [results/fem_sunflower_bamboo/](results/fem_sunflower_bamboo/effort_a_fem_summary.json) — Fresh CalculiX summaries + representative 64/384 C3D20R decks & `.dat` files
  - [results/closed_loop_free_to_bonded/](results/closed_loop_free_to_bonded/bonded-feedback.json) — Free→bonded feedback, snapshot, negative controls, registry
  - [results/closed_loop_euler_to_timoshenko/](results/closed_loop_euler_to_timoshenko/closed_loop_summary.json) — EB→Timoshenko summary, Lean summaries, Section 4.3 perturbation
  - [results/contracts_and_proof_repair/](results/contracts_and_proof_repair/summary.json) — Upstream contract negative controls & `repair_proof` receipt
  - [results/live_local_llm/](results/live_local_llm/live_agentic_summary.json) — Sanitized local-LLM trial summary & divergent JAX script

---

## Quick Start & Reproduction Commands

### 1. Offline Artifact, Hash & Hygiene Verification (No Lean/CalculiX Needed)

```bash
python3 scripts/verify_artifacts.py
python3 scripts/check_links.py
```

*(Verifies committed receipts, SHA-256 digests of representative CalculiX decks/outputs and registered Lean proof, cross-effort numerical agreement, absence of `sorry`/`admit`/`axiom` in positive proofs, Markdown link integrity across the repository, and absence of secrets or host-specific paths.)*

### 2. Full Environment Setup (Linux x86-64, ~10 GB free disk)

```bash
bash scripts/setup.sh      # clones pinned upstream 84c9d2a, Lean 4.12.0 + mathlib4, CalculiX 2.23, Python 3.11 venv
source scripts/env.sh
```

*(If you already have an existing local clone of `lamm-mit/FormalGen`, pass `FORMALGEN_SOURCE=/path/to/FormalGen` before `setup.sh`, or export `FORMALGEN_UPSTREAM` and `CCX` directly.)*

### 3. Re-Run Core Experiments

```bash
source scripts/env.sh

# Closed-loop Case 1: Free-layer -> Bonded-wall (Lean + 8 fresh CalculiX 2.23 solves + negative controls)
python scripts/free_to_bonded/loop.py .work/runs/free_to_bonded

# Upstream contract negative controls & proof repair
python scripts/free_to_bonded/contracts.py .work/runs/contracts
python scripts/free_to_bonded/proof_repair.py .work/runs/contracts

# Independent CalculiX 2.23 convergence (n_rad=2,4,6) & Supplementary Fig. 1 angle sweep
python scripts/shear_and_llm/run_independent_fem.py

# Closed-loop Case 2: Euler-Bernoulli -> Timoshenko shear revision (Lean 4 + CalculiX 2.23)
python scripts/shear_and_llm/run_closed_loop_shear_revision.py

# Upstream bundled benchmarks
python "$FORMALGEN_UPSTREAM/benchmark/mutation_benchmark.py" \
  "$FORMALGEN_UPSTREAM/benchmark/example" .work/runs/mutation_benchmark
python "$FORMALGEN_UPSTREAM/benchmark/connection_screen.py"

# Optional: full upstream certificate replay (~48 min single-core) & saved-case workflow (~47 min)
python "$FORMALGEN_UPSTREAM/scripts/replay_certificates.py"
python "$FORMALGEN_UPSTREAM/scripts/run_example.py"

# Optional: live local-LLM trials (requires local Ollama serving Qwen3-30B-A3B-Instruct)
python scripts/shear_and_llm/run_live_agentic_pipeline.py
```

---

## Licensing, Excluded Materials & Citation

This repository is released under the **Apache License 2.0** ([LICENSE](LICENSE)). No copyrighted or `CC BY-NC-ND 4.0` paper PDFs/HTMLs, proprietary model receipts, or upstream repository copies are vendored; see [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md), [results/provenance.json](results/provenance.json), and [scripts/fetch_sources.sh](scripts/fetch_sources.sh) for provenance, license boundaries, and SHA-256-verified retrieval instructions.

If you reference the original FormalGen framework, cite:

> Lee Marom and Markus J. Buehler (2026). *FormalGen: Agentic formalization and verification of physical mechanisms for compositional design*. arXiv:2611.41809. Code: `https://github.com/lamm-mit/FormalGen` (reproduced against commit `84c9d2a565a9c4be022d13d3ca33522b044030e4`).
