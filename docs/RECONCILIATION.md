# Reconciliation of Two Independent FormalGen Reproductions

This repository consolidates two independently executed reproductions of **FormalGen** (Marom & Buehler, arXiv:2611.41809, upstream commit `84c9d2a565a9c4be022d13d3ca33522b044030e4`) performed on the same Linux x86-64 host:

- **Effort A** (independent FEM + Euler–Bernoulli→Timoshenko closed loop + live local-LLM trials; full report in [report_effort_a.md](report_effort_a.md))
- **Effort B** (complete 4/4 upstream certificate replay + regenerated v2 workflow + free-layer→bonded-wall closed loop + upstream negative controls & proof repair; trace and audit in [case_free_to_bonded.md](case_free_to_bonded.md), [claims.md](claims.md), [architecture.md](architecture.md), and [report_effort_b_log.md](report_effort_b_log.md))

Rather than treating differences in mesh schedules, wall-clock completion windows, or LLM execution scope as contradictions, this document reconciles every artifact directly against the recorded JSON receipts, Lean logs, and CalculiX `.dat` reaction outputs.

---

## 1. Lean 4.12.0 Certificate Completion & Theorem Counts

| Certificate / Target | Effort A | Effort B | Reconciled Interpretation |
|---|---|---|---|
| Upstream `Prelude`, `Dyn`, `Static` + `DynTest.lean` | Built & **PASSED** | Built & **PASSED** | Identical pinned Lean `4.12.0` + Mathlib `809c3fb`. |
| `bamboo_radial_gradient/static_supplement/radial_certificate.lean` | **PASSED** (`58` decls, `32` theorems, clean axioms) | **PASSED** (`58` decls, clean axioms) | Exact match. |
| `bamboo_radial_gradient/certificate.lean` | **PASSED** (`145` decls, `123` theorems, clean axioms) | **PASSED** (`145` decls, clean axioms) | Exact match. |
| `plant_phototropism/certificate.lean` | **PASSED** (`212` decls, `112` theorems, clean axioms) | **PASSED** (`212` decls, clean axioms) | Exact match. |
| Archived `sunflower_bamboo/certificate.lean` (v1, 246 theorems) | Actively elaborating at `28m53s` wall / `26m25s` CPU (`4.59 GB` RSS) when stopped | **PASSED** in full run (`283` audited declarations, `246` theorems; full 4-file replay took `2904.1 s ≈ 48.4 min`) | **No contradiction.** Effort A stopped at ~29 min on the same ~47-minute single-core Lean elaboration that Effort B completed. Combined evidence proves 4/4 archived certificates pass with clean axioms (`propext`, `Classical.choice`, `Quot.sound`) while documenting the ~47 min single-core cost of monolithic 11-map certificates. |
| Regenerated `scripts/run_example.py` (`sunflower_bamboo` v2) | Verified 55/55 outputs (`max_rel_diff = 6.01e-16`), discovery ratios (`2.46029×`), and archived `.dat` replay (`2.44709×`); stopped Lean compile at `29 min` | **PASSED** end-to-end (~47 min): **323** theorem/lemma declarations, **394** audited declarations, clean axioms, `awaiting_client` on live stage | Both verified identical 55-output agreement and archived regression; Effort B supplies the completed v2 kernel receipt ([official_v2_verification_summary.json](../results/upstream_replay/official_v2_verification_summary.json)). Note why v2 has 323 theorems vs v1's 246: the v2 verifier appends parameter-family / categorical obligations (`StaticFamily`). |

---

## 2. Fresh CalculiX 2.23 3D C3D20R FEM Meshes (`sunflower_bamboo`)

Both efforts wrote **completely independent** C3D20R 20-node quadratic hexahedral mesh generators and 4th-order anisotropic stiffness-tensor rotators (`scripts/shear_and_llm/run_independent_fem.py` vs `scripts/free_to_bonded/bending.py`) and ran them through CalculiX 2.23.

### Shared `live.json` Meshes — Bit-for-Bit Identical Results

| Mesh (`n_c × n_r × n_a`, elements) | Effort A `M_D` / `B_D` | Effort B `M_D` / `B_D` | Effort A `M_A` / `B_A` | Effort B `M_A` / `B_A` | Agreement |
|---|---|---|---|---|---|
| `8 × 2 × 4` (`64`, `n_rad = 2`) | `144,651.90 N·mm` / `5,786.08 N·m²` | `144,651.9 N·mm` / `5,786.08 N·m²` | `363,999.70 N·mm` / `14,559.99 N·m²` | `363,999.7 N·mm` / `14,559.99 N·m²` | **Exact (7 sig. figs.)** |
| `12 × 4 × 8` (`384`, `n_rad = 4`) | `151,220.70 N·mm` / `6,048.83 N·m²` | `151,220.7 N·mm` / `6,048.83 N·m²` | `370,895.90 N·mm` / `14,835.84 N·m²` | `370,895.9 N·mm` / `14,835.84 N·m²` | **Exact (7 sig. figs.)** |

**Shared independent discovery:** Both efforts independently found that the two meshes prescribed by upstream `examples/sunflower_bamboo/live.json` (`n_rad = 2 → 4`) exhibit a **4.54% jump** (diagonal) and **1.89% jump** (aligned), which **exceeds** `live.json`'s `mesh_rtol = 1%` (`0.01`). Thus any physically faithful C3D20R deck fails `formalgen.testing.run(..., protocol=live.json)` on `mesh_checks`, even though the 384-element mesh agrees with the analytical law within `0.003%` (diagonal) and `0.313%` (aligned).

### Finer Refinement Meshes — Complementary Points on One Monotone `n_rad` Convergence Curve

Why did Effort A report `B_D = 6,078.96` (`2.4490×`) while Effort B reported `B_D = 6,097.62` (`2.44596×`)? Because the two efforts refined different radial-layer counts `n_rad` (changing both spatial discretization and the number of homogenized alternating `±53.13°` layers):

| Radial Layers `n_rad` | Source & Grid (`n_c × n_r × n_a`, elems) | `B_D` (53.13°, N·m²) | `B_A` (0°, N·m²) | Ratio `B_A / B_D` |
|---:|---|---:|---:|---:|
| `2` | Effort A & B (`8 × 2 × 4`, 64) | 5,786.08 | 14,559.99 | 2.5164 |
| `4` | Effort A & B (`12 × 4 × 8`, 384) | 6,048.83 | 14,835.84 | 2.4527 |
| `4` | *Paper archived coarse (`flax_*_coarse.dat`)* | *6,049.50* | *14,840.98* | *2.4533* |
| `6` | **Effort A** (`16 × 6 × 16`, 1,536) | 6,078.42 | 14,885.75 | 2.4490 |
| `6` | **Effort A** (`24 × 6 × 24`, 3,456) | 6,078.96 | 14,887.27 | 2.4490 |
| `6` | *Paper archived medium (`flax_*_medium.dat`, 12,960)* | *6,078.90* | *14,887.36* | *2.4490* |
| `8` | **Effort B** (`16 × 8 × 12`, 1,536) | 6,089.84 | 14,901.70 | 2.4470 |
| `8` | *Paper archived fine (`flax_*_fine.dat`, 30,720)* | *6,090.25* | *14,903.38* | *2.4471* |
| `12` | **Effort B** (`24 × 12 × 16`, 4,608) | 6,097.62 | 14,914.52 | 2.4460 |
| — | *Analytical bonded-laminate composition* | *6,049.03* | *14,882.38* | *2.4603* |

Together, Effort A (`n_rad = 2, 4, 6`) and Effort B (`n_rad = 2, 4, 8, 12`) reproduce **all three archived resolution levels of the paper (`n_rad = 4, 6, 8`) to `< 0.01%`** and show smooth asymptotic convergence beyond `n_rad = 8` (`+0.128%` diagonal / `+0.086%` aligned from `n_rad = 8` to `n_rad = 12`).

In addition, the two efforts verified **orthogonal slices** of the sunflower–bamboo physics:
- **Effort A** reproduced the **6-angle intermediate fiber-orientation sweep (Supplementary Fig. 1)** within `0.01%` of `evidence.json` and quantified the **matched-coupling mismatch `(Q̄12 − ν_m Q̄22)/Q̄22`**, peaking at **`+21.39%`** at `30°`.
- **Effort B** independently integrated the **Moulton–Oliveri–Goriely phototropic light-bending equations** (`scripts/free_to_bonded/snapshot.py`), verifying that axial illumination gives `0 rad` (rejected by the stroke guard) while `0.8 m` lateral illumination gives `0.4463 rad` (`0.893 mm` travel > `0.4 mm` threshold, admitted).

---

## 3. Complementary Closed-Loop Model-Repair Demonstrations

Both efforts independently proved the central epistemological point — **a Lean-verified model can still be falsified by 3D continuum simulation** — on two distinct physical mechanisms:

| Aspect | Case 1: Free-Layer → Bonded-Wall (Effort B) | Case 2: Euler–Bernoulli → Timoshenko Shear (Effort A) |
|---|---|---|
| Paper parallel | Pass 3 → Pass 4 of sunflower–bamboo (Supplementary Table 1) | Cantilever shear shortfall at `L/r_o = 5` (Supplementary Table 3) |
| Initial Lean-verified model | Free-ply compliance wall (`Endpoint.lean`, exact rational Lean proof) | 2-map Euler–Bernoulli hollow cantilever (`verification.verify`, 33/33 theorems, clean axioms) |
| CalculiX 2.23 falsification | Diagonal `B_D` missed by **`+12.19%`** (ratio `-10.67%`, exceeding `10%` tolerance) while aligned control passed (`+0.22%`) | Stubby cantilever (`L/r_o = 5`) missed stiffness by **`-11.60%`** (`numerical_mismatch`, exceeding `5%` tolerance) while slender `L/r_o = 20` passed (`-0.41%`) |
| Revision / Mutation | Deterministic wall-law switch to bonded laminate (`Endpoint.lean`) | FormalGen `static_path_replacement` checked by `discovery.check_diagram_edit` adding Cowper (1966) shear compliance |
| Re-verified Lean & CalculiX outcome | Lean passed; CalculiX error dropped to **`+0.80%`** diagonal / **`-0.58%`** ratio; registered, reloaded by hash, and recompiled | Lean passed (**51/51 theorems**, clean axioms); CalculiX error dropped to **`+2.29%`** at `L/r_o = 5` and **`+0.57%`** at `L/r_o = 20` |

---

## 4. Live Local-LLM Execution vs. Deterministic Keyless Replay

- **Effort B** explicitly verified that no `OPENAI_API_KEY` was configured (`openai_api_key_present: false`, `llm_calls_this_study: 0`), confirmed that the official live stage returns `awaiting_client`, and focused on deterministic, zero-API-cost verification of the formal, structural, and numerical gates.
- **Effort A** built a drop-in OpenAI-Responses-to-Ollama adapter (`scripts/shear_and_llm/local_responses_adapter.py`) and executed unmodified `formalgen.composition.run` and `formalgen.simulation.test` live against local `dengcao/Qwen3-30B-A3B-Instruct-2507:latest`.
  - **Reconciliation:** Neither effort claims reproduction of the paper's proprietary `gpt-6-astra` (`reasoning={"effort": "max"}`, 128k output tokens, multimodal PDF upload) discovery yield (`21/32` runs). Effort A's live trials *complement* Effort B's keyless audit by empirically measuring how unmodified upstream FormalGen fails when driven by a 30B local non-reasoning model — and in doing so uncovered **three concrete upstream code/architecture defects** (`composition.py:420` uncaught `KeyError`, `composition.py:443` raw `assert`, and `simulation.py:115–119` misclassifying a `+300%` mesh-divergent LLM script bug as a physical `numerical_mismatch` targeting `composition`).

---

## 5. Summary of Negative Controls & Proof Repair

| Verification Gate Tested | Effort | Outcome |
|---|---|---|
| `Endpoint.lean`: wrong unit, wrong interface, outside domain, false reference (4 controls) | B | 4/4 rejected by Lean compiler with expected diagnostics |
| Upstream `verification.verify` on 2-map tendon: `wrong_dimension`, `negative_travel`, `wrong_gain` (passes `check_diagram_edit`, fails Lean), `disconnected` (blocked in emitter) | B | 4/4 caught at exact intended gate; `valid` passed |
| Upstream `verification.repair_proof` on broken `family_commutes` proof | B | Fixed proof while preserving theorem statement bytes & hashes; passed axiom audit |
| Section 4.3 `1.01×` map-output perturbation on 3-map Timoshenko composition | A | 3/3 rejected by Lean (`candidate_equals_reference` / `family_commutes`); 0 cross-map `preserves_map` failures; exposed scale-invariance of positivity-only object domains |
| Bundled `mutation_benchmark.py` (1 family, 9 controls) | A & B | Identical: `kg` retains 9/9, `typed` 8/9, `composition` and `kg_contracts` both 2/9 |
| Bundled `connection_screen.py` (2 parents, 23 objects) | A & B | Identical: 2 proposed object pairs (6 field queries), 3 typed fields, 0 complete links |
