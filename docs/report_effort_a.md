# FormalGen Reproduction & Critical Evaluation Report

**Paper:** *FormalGen: Agentic formalization and verification of physical mechanisms for compositional design* (Lee Marom & Markus J. Buehler, arXiv:2611.41809v1, 30 Nov 2026)  
**Upstream Repository:** `https://github.com/lamm-mit/FormalGen` (pinned commit `84c9d2a565a9c4be022d13d3ca33522b044030e4`)  
**Consolidation Scope:** Effort A independent reproduction, consolidated into `FormalGen-Reproduction`  
**Date:** 2026-12-08

---

## 1. Executive Summary

We independently reconstructed the FormalGen runtime environment on this host (Python 3.11.18, Lean 4.12.0 + mathlib4, Z3 5.5.0, JAX 0.10.2, CalculiX 2.23, and a local OpenAI-Responses-to-Ollama adapter backed by `dengcao/Qwen3-30B-A3B-Instruct-2507:latest`) and verified the framework across five distinct layers:

1. **Upstream Formal Verification & Benchmarks:** Built FormalGen's Lean 4.12.0 libraries (`Prelude`, `Dyn`, `Static`), passed `DynTest.lean`, recompiled and axiom-audited archived upstream certificates, and executed the bundled mutation fault-detection (`mutation_benchmark.py`) and Z3 interface-screening (`connection_screen.py`) benchmarks.
2. **Independent 3D Finite-Element Reproduction (`sunflower_bamboo`):** Generated fresh 3D C3D20R CalculiX 2.23 decks from first principles (full 3D orthotropic compliance inversion, cylindrical tensor rotation, radial grading, rigid-body tip rotation) across 4 mesh levels (64 → 3,456 quadratic elements) and 6 intermediate fiber angles (`0°` to `53.13°`), matching the paper's archived medium-mesh rigidities to **0.008–0.011%** and reproducing Supplementary Fig. 1.
3. **End-to-End Closed-Loop FormalGen Cycle (New Mechanism + Mutation + Revision):** Constructed, Lean-verified, simulated in CalculiX 2.23, falsified, mutated, and re-verified a hollow circular cantilever mechanism:
   - **Pass 1 (Euler–Bernoulli):** Passed Lean 4.12.0 (`33/33` theorems, clean axioms `propext`, `Classical.choice`, `Quot.sound`) and CalculiX 2.23 at `L/r_o = 20` (`-0.41%` error), but **failed CalculiX 2.23 at `L/r_o = 5` (`-11.60%` error, `numerical_mismatch`)** — empirically demonstrating that a kernel-checked Lean proof certifies mathematical consistency under idealized assumptions, *not* physical validity.
   - **Pass 2 (Timoshenko Shear-Compliance Mutation):** Applied a FormalGen `static_path_replacement` edit (structurally verified by `formalgen.discovery.check_diagram_edit`), re-verified in Lean 4.12.0 (`51/51` theorems, clean axioms), and re-tested in CalculiX 2.23, reducing stubby-beam error from `-11.60%` to **`+2.29%`** (`passed`).
4. **Section 4.3 Perturbation Sensitivity:** Perturbed each map of our 3-map Timoshenko composition by `1.01×`; Lean rejected **3/3** via `candidate_equals_reference` / `family_commutes` with **0** cross-map `preserves_map` failures, revealing a nuanced distinction between positivity-only object domains (scale-invariant) and equality-constrained object domains.
5. **Live Local-LLM Execution of Unmodified FormalGen Loops:** Executed unmodified `formalgen.composition.run` and `formalgen.simulation.test` with local `Qwen3-30B-A3B-Instruct`, uncovering **three concrete upstream software/architectural defects** and quantifying the capability gap between a 30B local instruct model and the paper's `gpt-6-astra` (`reasoning={"effort": "max"}`, multimodal PDF vision).

---

## 2. Reconstructed Architecture, Workflow, and Epistemological Scope

FormalGen organizes scientific mechanism modeling into four stages centered around two distinct verification gates (source review + Lean 4 kernel checking):

| Stage | Upstream Module(s) | Exact Mechanism / Artifact | What It Guarantees vs. Does Not Guarantee |
|---|---|---|---|
| **Corpus & Evidence** | `composition.py` (`pdf_text`, `read_pdf`, `evidence_errors`), `corpus/*.csv` | Uploads raw PDFs (`input_file`) and builds a page-labeled `pdftotext -layout` index. Regex checks verbatim quoted spans and classifies each evidence item as `printed`, `derived`, `standard_law`, or `assumed`. | Guarantees quoted spans appear in the PDF text. Does **not** prove the extracted equation faithfully captures neglected physics or experimental reality. |
| **Compose & Source Review** | `composition.py` (`run`), `prompts.py` (`REFERENCE`, `REVIEW`, `STATIC_REFERENCE`, `STATIC_COMPOSE`, `DYNAMIC_REFERENCE`, `COMPOSE`) | Separates physical reference extraction, independent source review (`REVIEW`), freezing typed interfaces & direct terminal expressions (`STATIC_REFERENCE` / `DYNAMIC_REFERENCE`), and blind factorization (`STATIC_COMPOSE` / `COMPOSE`, with terminal expressions withheld). | Prevents trivial tautological copying of reference formulas during factorization. Source review is LLM-judged (`gpt-6-astra`), not formally verified. |
| **Formal Verification (Lean 4)** | `verification.py`, `lean_static.py`, `leangen.py`, `lean/Static.lean`, `lean/Dyn.lean` | Compiles `static_maps` into parameter-indexed families `Discrete Parameters ⥤ Type` (`StaticFamily`) and `continuous_chain` into `DynObjC` / `DynMorC` (`dynamicCategory`). Checks: (1) nonempty domains (`∃ p x`), (2) definedness (nonzero denominators before simplification), (3) rational 6-base SI dimensions (`Fin 6 → ℚ`), (4) domain preservation (`∀ p x, V(p) ∧ D_A(p,x) → D_B(p, f_p(x))`), (5) path equality to frozen reference, (6) category laws (`id`, `assoc`, `interchange`), and (7) kernel axiom audit (`⊆ {propext, Classical.choice, Quot.sound}`). | Certifies **internal mathematical consistency under the encoded equations and assumptions**. Explicitly does **not** verify unit-conversion constants, physical adequacy of assumptions (e.g., Euler–Bernoulli vs. shear, matched Poisson coupling), or existence of global ODE solutions. Note: `nonempty_O` only requires *one* `(p, x)` witness. |
| **Proof Repair** | `composition.py` (`repair_proof_failure`), `lean_static.py` (`_repair_source`) | Replaces proof bodies of `unproved_theorems` and inserts `repair_*` helpers while regex-forbidding declaration/axiom edits and asserting frozen definitions/statements are preserved. | Safe against statement tampering and `sorry` injection, because `audit_certificate` recompiles with `#print axioms` on every exported declaration. |
| **Mutation & Discovery** | `discovery.py` (`apply_edit`, `check_diagram_edit`, `compare_outputs`), `library.py` (`corpus_discovery`) | Encodes Addition (`m ∘ (f × g) ∘ Δ`), Substitution (`C[f']`), and Crossover (`C[b ∘ d ∘ a]`). `check_diagram_edit` deterministically verifies unchanged retained maps/objects/params and contiguous donor blocks. | Structural lineage check only; semantic & physical validity still require renewed Lean verification and simulation. |
| **Simulation Test & Loop** | `simulation.py` (`test`, `loop`), `testing.py` (`replay`, `run`, `workflow`), `supervisor.py` | Plans an independent numerical test (`plan.json`, `expected.json` frozen before solving), writes & runs a Python script driving CalculiX (`ccx`) or JAX, and compares finest-mesh readouts against `expected` and medium-to-fine `mesh_rtol`. A `numerical_mismatch` returns to `composition` (never repaired by the script writer). | Tests continuum/discretized physics beyond the algebraic model. **Architectural blind spot discovered in our reproduction:** `simulation.py` routes *mesh-divergent* script bugs (`mesh_change >> mesh_rtol`) to `target_stage = "composition"` as `numerical_mismatch` (Section 5.2). |

---

## 3. Environment & Resource Provenance

All environments were constructed in isolated local directories while keeping the pinned upstream FormalGen clone clean and untouched:

| Component | Version / Configuration | Notes |
|---|---|---|
| Python | `3.11.18` (isolated `.venv`) | Matches paper's Python 3.11 |
| Python packages | `formalgen==0.1.0.dev0`, `sympy==1.14.0`, `numpy==2.4.6`, `matplotlib==3.11.2`, `networkx==3.6.1`, `z3-solver==5.5.0.0`, `jax==0.10.2`, `openai==3.66.0` | Upstream `pyproject.toml` pinned `z3-solver==5.1.0.0`, `openai==3.13.0` |
| Lean 4 & Mathlib | `Lean 4.12.0` (`leanprover/lean4:v4.12.0`, `Lake 5.0.0`) | Installed via `elan` with upstream `lake-manifest.json` (`mathlib` `809c3fb`) |
| CalculiX | `Version 2.23` (`ccx`) | Exact solver version reported in the paper (`conda-forge` `calculix=2.23`) |
| Local LLM | `dengcao/Qwen3-30B-A3B-Instruct-2507:latest` via Ollama (`127.0.0.1:11434`) | Accessed via [`scripts/shear_and_llm/local_responses_adapter.py`](../scripts/shear_and_llm/local_responses_adapter.py) (`num_ctx=32768`, `temperature=0.05`, `seed=42`) |

---

## 4. Executed Verification Evidence & Results

### 4.1 Upstream Lean 4.12.0 Libraries & Certificate Replay

1. **Lean Core Build & Dynamical Tests:**
   - `lake exe cache get && lake build` compiled `Prelude`, `Dyn`, and `Static` with 0 errors.
   - `lake env lean DynTest.lean` **PASSED** (verifying `scale_identity`, `scale_composition`, `scale_tensor`, `tensor_interchange`, `singleton_nonempty`, and the negative theorem `reject_constant_map`).
2. **Archived Certificate Replay & Kernel Axiom Audit (`scripts/replay_certificates.py`):**
   - `examples/compositions/bamboo_radial_gradient/static_supplement/radial_certificate.lean`: **PASSED** (58 declarations, 32 theorems, 0 unproved, axioms ⊆ `{propext, Classical.choice, Quot.sound}`).
   - `examples/compositions/bamboo_radial_gradient/certificate.lean`: **PASSED** (145 declarations, 123 theorems, 0 unproved, axioms ⊆ `{propext, Classical.choice, Quot.sound}`).
   - `examples/compositions/plant_phototropism/certificate.lean`: **PASSED** (212 declarations, 112 theorems, 0 unproved, axioms ⊆ `{propext, Classical.choice, Quot.sound}`).
   - `examples/sunflower_bamboo/certificate.lean` (2,276 lines, 246 theorems, `maxHeartbeats 4000000`) & `scripts/run_example.py`: **Timed out our interactive wait (>28m53s wall / 26m25s CPU, 4.59 GB RSS at 91% CPU)** while actively elaborating — demonstrating a real computational bottleneck of monolithic single-file Lean 4 + mathlib certificates compared to the 1–5 minute compile times of the 32–123 theorem parent certificates (`radial_certificate`, `bamboo_radial_gradient`, `plant_phototropism`, `pass1_eb`, `pass2_timo`). All non-Lean checks of `sunflower_bamboo` (55/55 outputs vs `reference.json`, `discovery.compare_outputs`, archived CalculiX `.dat` regression replay, and fresh CalculiX 2.23 3D FEM) were independently executed and verified below.
3. **Worked Example Numerical & Archived Regression Verification (`examples/sunflower_bamboo`):**
   - All **55 outputs** of the 11-map composition match `reference.json` at `point.json` to `max_rel_diff = 6.01 × 10⁻¹⁶`.
   - Endpoint comparisons (`discovery.compare_outputs`):
     - Outer modulus `E_o_D → E_o_A`: `3.972 GPa → 10.750 GPa` (`2.706×`)
     - Flexural rigidity `B_g_D → B_g_A`: `6,049.03 N·m² → 14,882.38 N·m²` (**`2.4603×`**)
     - Beam stiffness `S_g_D → S_g_A` (`ℓ = 0.8 m`): `35,443.54 N/m → 87,201.44 N/m` (`2.4603×`)
   - Archived CalculiX `.dat` regression (`testing.replay`): **PASSED** — fine mesh `B_g_D = 6,090.25 N·m²` (`+0.681%`), `B_g_A = 14,903.38 N·m²` (`+0.141%`), ratio `2.4471` (`-0.537%` vs `2.4603`), medium-to-fine mesh changes `0.187%` (diagonal) and `0.108%` (aligned) (both `< 1%`).

### 4.2 Bundled Benchmarks (`mutation_benchmark.py` & `connection_screen.py`)

- **Fault-Detection Benchmark (`benchmark/mutation_benchmark.py benchmark/example ...`):**
  - Executed cleanly on the single bundled case (`sunflower_bamboo`, 9 control variants: `original`, `equivalent_rewrite`, 6 single-fault mutations, and `feature_off`).
  - Baseline independent residuals: `1.60e-16` to `8.90e-16` (`target = True`, 0 contract/unit failures).
  - Discrimination results:
    - `kg` (connectivity only): retained `9/9` (`22.2%` valid-target yield; missed all 7 faulty/disabled variants).
    - `typed` (connectivity + SI dimensions): retained `8/9` (`25.0%` yield; caught only `unit_error`).
    - `composition` and `kg_contracts` (lossless graph round-trip): retained `2/9` (`100%` valid-target yield; accepted `original` and `equivalent_rewrite`, caught all 6 faults + `feature_off`; `4.5×` enrichment over `kg`).
- **Z3 Connection Screen (`benchmark/connection_screen.py`):**
  - Executed cleanly with Z3 `5.5.0` on the bundled 2-parent dataset (`benchmark/interfaces/interfaces.json`: 2 mechanisms, 23 objects, 14 maps, 86 ports, 16 canonical concepts, 465 KG facts).
  - Found **2** proposed object pairs (6 field queries), **3** typed port queries on 1 interface pair, and **0** compositional graph links (1 rejected for `no_matching_field_signature`, 1 rejected for `unbound_recipient_inputs`), confirming that sunflower phototropism and bamboo mechanics have no direct typed transfer and require an intervening coupling law.

### 4.3 Independent 3D CalculiX 2.23 FEM Verification of Sunflower–Bamboo

Script: [`scripts/shear_and_llm/run_independent_fem.py`](../scripts/shear_and_llm/run_independent_fem.py) | Output: [`results/fem_sunflower_bamboo/effort_a_fem_summary.json`](../results/fem_sunflower_bamboo/effort_a_fem_summary.json)

We built an independent C3D20R 20-node quadratic hexahedral mesh generator and 4th-order anisotropic stiffness-tensor rotator (`(1 - V)*C_matrix + V*Q^4(C_layer)`) for CalculiX 2.23, executing **16 fresh 3D FEM solves**:

| Mesh (C3D20R grid `n_c × n_r × n_a`) | Elements | Fresh `B_g_D` (53.13°, N·m²) | Err vs. Law | Fresh `B_g_A` (0°, N·m²) | Err vs. Law | Ratio `B_A / B_D` |
|---|---:|---:|---:|---:|---:|---:|
| `m1_64` (`8 × 2 × 4`, `live.json` coarse) | 64 | 5,786.08 | **-4.347%** | 14,559.99 | **-2.166%** | 2.5164 |
| `m2_384` (`12 × 4 × 8`, `live.json` fine) | 384 | 6,048.83 | -0.003% | 14,835.84 | -0.313% | 2.4527 |
| `m3_1536` (`16 × 6 × 16`) | 1,536 | 6,078.42 | +0.486% | 14,885.75 | +0.023% | 2.4490 |
| `m4_3456` (`24 × 6 × 24`) | 3,456 | 6,078.96 | +0.495% | 14,887.27 | +0.033% | 2.4490 |
| *Paper archived medium (`n_r = 6`)* | *12,960* | *6,078.90* | *+0.494%* | *14,887.36* | *+0.033%* | *2.4490* |
| *Paper archived fine (`n_r = 8`)* | *30,720* | *6,090.25* | *+0.681%* | *14,903.38* | *+0.141%* | *2.4471* |
| *Analytical composition* | — | *6,049.03* | *0%* | *14,882.38* | *0%* | *2.4603* |

**Intermediate Fiber-Angle Sweep (Reproducing Supplementary Fig. 1, 1,536 C3D20R elements):**

| Angle `θ` (deg) | Fresh CalculiX `B_fem` (N·m²) | Paper `evidence.json` (12,960 elem) | Bonded Wall Law `B_law` (N·m²) | `B_fem` vs `B_law` | Matched-Coupling Mismatch `(Q̄12 − ν_m Q̄22)/Q̄22` |
|---:|---:|---:|---:|---:|---:|
| 0.00° | 14,885.75 | 14,887.36 | 14,882.38 | +0.023% | 0.00% |
| 16.20° | 13,260.65 | 13,262.02 | 13,271.85 | -0.084% | +12.94% |
| 18.10° | 12,891.64 | 12,892.96 | 12,900.49 | -0.069% | +15.04% |
| 30.00° | 10,205.14 | 10,206.10 | 10,177.98 | +0.267% | **+21.39%** |
| 45.00° | 7,164.65 | 7,165.24 | 7,127.60 | +0.520% | +9.89% |
| 53.13° | 6,078.42 | 6,078.90 | 6,049.03 | +0.486% | 0.00% |

![Sunflower-Bamboo 3D FEM Verification](../figures/sunflower_bamboo_fem_reproduction.png)

**Key Finding — Protocol Flaw in `examples/sunflower_bamboo/live.json`:**  
When we ran our exact C3D20R decks through `formalgen.testing.run(..., protocol=live.json)`, **both `diagonal` and `aligned` returned `status = "numerical_mismatch"`** solely on `mesh_checks['reaction_moment_Nmm'] = False`. Why? Because `live.json` pairs a `2`-radial-layer coarse mesh (`64` elements) with a `4`-radial-layer mesh (`384` elements) under `mesh_rtol = 0.01` (`1%`). With only 2 radial layers, midpoint discretization of the quadratic grading `V(r)` + unbalanced `±53°` shear coupling produces a **4.35%** jump (diagonal) and **1.86%** jump (aligned) from 2 to 4 radial layers — whereas the paper's actual archived convergence study used **4, 6, and 8 radial layers** (`0.19%` change). Thus `live.json` cannot be passed by any physically faithful C3D20R solver without violating either the radial discretization or the `1%` mesh tolerance.

### 4.4 Closed-Loop End-to-End FormalGen Cycle: Euler–Bernoulli → CalculiX Falsification → Timoshenko Shear Mutation

Script: [`scripts/shear_and_llm/run_closed_loop_shear_revision.py`](../scripts/shear_and_llm/run_closed_loop_shear_revision.py) | Output: [`results/closed_loop_euler_to_timoshenko/closed_loop_summary.json`](../results/closed_loop_euler_to_timoshenko/closed_loop_summary.json)

To demonstrate the full FormalGen verification-and-revision loop on an independently constructed mechanism, we formalized a hollow circular cantilever (`r_i = 20 mm, r_o = 40 mm, E = 1.5 GPa, ν = 0.3, F = 100 N`) and tested it against fresh 3D CalculiX 2.23 C3D20R simulations (192 → 1,024 elements, pre-registered tolerances `rtol = 5%`, `mesh_rtol = 1%`):

| Pass | Composition & Structural Lineage | Lean 4.12.0 Result | Slender `L/r_o = 20` (800 mm) | Stubby `L/r_o = 5` (200 mm) | Verdict |
|---|---|---|---|---|---|
| **Pass 1** (Euler–Bernoulli) | 2 maps: `f_section → f_bending` | **PASSED** (`33/33` theorems, `78.6 s`, clean axioms) | `S_pred = 16,567.0 N/m`, `S_FEM = 16,498.8 N/m` (**`-0.41%`**, `mesh_chg = 0.071%`) → `passed` | `S_pred = 1,060,287.5 N/m`, `S_FEM = 937,252.8 N/m` (**`-11.60%`**, `mesh_chg = 0.140%`) → **`numerical_mismatch`** | Falsified at `L/r_o = 5` despite valid Lean proof |
| **Pass 2** (Timoshenko Mutation) | 3 maps: `f_section` retained; `f_bending` replaced by `f_shear_and_bending → f_timoshenko_assembly` (Cowper 1966 `κ`); **`discovery.check_diagram_edit` PASSED** (`static_path_replacement`) | **PASSED** (`51/51` theorems, `130.0 s`, clean axioms) | `S_pred = 16,405.8 N/m`, `S_FEM = 16,498.8 N/m` (**`+0.57%`**) → `passed` | `S_pred = 916,252.6 N/m`, `S_FEM = 937,252.8 N/m` (**`+2.29%`**) → **`passed`** | Both regimes pass Lean + 3D CalculiX |

![Closed-Loop Shear Revision](../figures/closed_loop_shear_revision.png)
![Pass 2 FormalGen String Diagram](../figures/pass2_timo_diagram.png)

**Section 4.3 Perturbation Test on Pass 2 Timoshenko ([`results/closed_loop_euler_to_timoshenko/perturbation_summary.json`](../results/closed_loop_euler_to_timoshenko/perturbation_summary.json)):**  
Multiplying each map's computed outputs by `101/100` (`1.01×`) and recompiling in Lean rejected **3/3** perturbed models (`candidate_equals_reference` and `family_commutes` failed on all 3) with **0** cross-map `preserves_map` failures. Notably, because our Timoshenko object domains declare positivity inequalities (`> 0`) rather than algebraic equality invariants, `preserves_map_i` remained valid under positive `1.01×` scaling — showing that local domain-preservation proofs catch scale-breaking perturbations *only* when intermediate objects encode equality/bound invariants, whereas global frozen-reference equality (`candidate_equals_reference`) catches all output corruptions.

### 4.5 Live Execution of Unmodified Agentic Loops with Local `Qwen3-30B-A3B-Instruct`

Scripts: [`scripts/shear_and_llm/local_responses_adapter.py`](../scripts/shear_and_llm/local_responses_adapter.py), [`scripts/shear_and_llm/run_live_agentic_pipeline.py`](../scripts/shear_and_llm/run_live_agentic_pipeline.py) | Summary: [`results/live_local_llm/live_agentic_summary.json`](../results/live_local_llm/live_agentic_summary.json)

| Live Experiment | FormalGen Entry Point | Observed Execution Outcome & Diagnostic |
|---|---|---|
| `compose_study` (trial 1) | `formalgen.composition.run` | `REFERENCE` succeeded (`39.8 s`), then crashed with uncaught `KeyError` at `composition.py:420` (`sources[row['source_id']]`) before `evidence_errors()` could run. |
| `compose_study_v2` (trial 2) | `formalgen.composition.run` | `REFERENCE` + `REFERENCE_LINKS` completed (`29.1 s`), then crashed with hard `AssertionError` at `composition.py:443` because the 30B model put `"PDF PAGE 1"` instead of evidence dictionary keys. |
| `simulation_test_v2` (CalculiX) | `formalgen.simulation.test` | `PLAN` succeeded (`expected.json` computed exactly); Attempt 1 hit `SyntaxError`; Attempt 2 self-repaired syntax and invoked `ccx`, but omitted C3D20R mid-edge nodes and swallowed `ccx` stdout (`*ERROR`), exhausting 3 attempts (`test_failed`). |
| `simulation_jax_timo_v2` (JAX) | `formalgen.simulation.test` | `PLAN` succeeded; Attempt 1 `IndentationError` self-repaired; Attempts 2–3 failed on JAX `JitTracer` dynamic shape `N` (`test_failed`). |
| `simulation_jax_timo_v3` (JAX eager) | `formalgen.simulation.test` | Attempt 1 executed with exit code 0 (`51.3 s`), omitting `1/L` and `w`–`φ` coupling in `K_e`, yielding `mesh_change = +300%` (`N = 16 → 64`). **Upstream `simulation.py:115` misclassified this non-convergent script bug as `status = "numerical_mismatch"`, `target_stage = "composition"`!** |
| `simulation_jax_ad_v5` (JAX AD) | `formalgen.simulation.test` | `PLAN` succeeded; Attempt 1 hit `JitTracer` (because `simulation.py:90` omits `suggestions` from the `SCRIPT` payload); Attempts 2–3 hit `NaN` from singular matrix assembly (`test_failed`). |

---

## 5. Critical Comparison Against Paper Claims, Discrepancies, and Limitations

### 5.1 What Was Reproduced vs. Inspected vs. Unreproduced

| Paper Claim | Status | Concrete Evidence / Discrepancy |
|---|---|---|
| Lean 4.12.0 categorical formalization (`StaticFamily`, `DynMorC`, axiom audit) | **Reproduced** | Compiled `Static`, `Dyn`, `DynTest`, all bundled parent certificates (100% pass, clean axioms), and two new mechanisms (33 + 51 theorems). |
| Sunflower–bamboo 11-map composition predicting `2.460×` rigidity increase (`6,049 → 14,882 N·m²`) | **Reproduced** | 55/55 outputs match `reference.json` to `6.0e-16`; ratio `2.4603×`. |
| CalculiX 2.23 pure-bending wall rigidity `2.45×` ratio & Supplementary Fig. 1 angle sweep | **Reproduced independently** | Fresh CalculiX 2.23 C3D20R runs reproduce archived medium-mesh rigidities to `0.008–0.011%` (`2.449×` ratio) and all 6 angles within `0.01%`. |
| Closed-loop `numerical_mismatch` → model revision → Lean re-verification → simulation pass | **Reproduced on new mechanism** | Demonstrated end-to-end on Euler–Bernoulli (`-11.60%` fail at `L/r_o=5`) → Timoshenko shear mutation (`+2.29%` pass). |
| 32 mechanisms / 295 objects compositional KG benchmark (Fig. 5: 33,631 pairs, 97% fewer candidates, 59,653 proof-reused chains, 27× growth) | **Not reproducible from public repo** | **Major provenance gap:** Only **2 of 32** mechanisms (`bamboo_radial_gradient`, `plant_phototropism`) and **1** mutation (`sunflower_bamboo`) are released in `examples/` and `benchmark/interfaces/`. The other 30 mechanisms and 5 mutation benchmark cases (Section 4.2) are absent from `lamm-mit/FormalGen`. |
| Autonomous multi-pass PDF-to-composition discovery with `gpt-6-astra` (21 runs, 8 needing zero supervisor edits) | **Not reproducible without proprietary `gpt-6-astra` & copyrighted PDFs** | Repo hardcodes OpenAI Responses API + `gpt-6-astra` (`128k` output tokens, `reasoning=max`, raw PDF vision). Corpus CSVs list metadata only (`bioinspired.csv`: 1,360 rows; `physics.csv`: 863 rows), not full-text PDFs. Local 30B non-reasoning model (`Qwen3-30B-A3B`) succeeded on planning & partial extraction but failed strict schema/FE-code execution without reasoning capacity. |
| Whole-member light-bending + fiber-bundle (`T8b`, `T9`) & JAX finite-strain bonded-strip (`202,400` quads) simulations | **Inspected only (archived metadata)** | `evidence.json` records summary metrics and confirms `T8b` fine-mesh and `T9` `53°` bundle-refinement remained incomplete/crashed, and the bonded strip **failed** (`16.2°–18.1°`, matrix stress `107.9 MPa > 7.9 MPa` limit). No fabricated specimen or physical test exists. |

### 5.2 Concrete Upstream Code & Protocol Bugs Identified During Execution

1. **`examples/sunflower_bamboo/live.json` Mesh-Tolerance Incompatibility:** Pairs `n_rad = 2` (`64` elements) and `n_rad = 4` (`384` elements) under `mesh_rtol = 0.01`, causing an unavoidable `-4.35%` discretization jump (`numerical_mismatch`) even when the 384-element mesh agrees with the analytical law to `-0.003%`.
2. **`formalgen/simulation.py:115–119` Conflates Script Non-Convergence with Model Falsification:** When an LLM-generated solver script exits 0 with a divergent mesh (`mesh_change = +300%`), `simulation.py` exits the script-repair loop and returns `target_stage = "composition"` (`numerical_mismatch`), blaming a verified physics model for a buggy FEM script.
3. **`formalgen/composition.py:420` & `443` Uncaught Exceptions on Imperfect LLM JSON:** Line 420 indexes `sources[row['source_id']]` without `.get()` (crashing before `evidence_errors()`), and line 443 uses a raw `assert` on `REFERENCE_LINKS` output instead of feeding back format errors.
4. **Physical & Epistemological Limits of the Sunflower–Bamboo Design:** Even within the paper's own evidence, the Lean proof certifies only two discrete prescribed orientations (`53.13°` and `0°`) under exact **matched Poisson coupling** (`Q̄12 = ν_m Q̄22`), which we verified is violated by up to **`+21.4%`** at intermediate angles (`30°`); the target flax-layer elastic constants are synthetic (not measured); and the JAX finite-strain strip test failed (`107.9 MPa` matrix stress vs `7.9 MPa` limit), showing the bonded wall cannot physically rotate fibers to `0°` without a release/locking mechanism that is neither formalized nor simulated.

---

## 6. Next Research Question Suggested by This Reproduction

> **How should an agentic verification-and-simulation loop decouple *discretization/solver-implementation verification* from *physical-model falsification*, and can formal property-based or variational-AD invariants eliminate false `numerical_mismatch` attribution?**

Our live local-LLM experiments and `live.json` audit revealed an asymmetry at the heart of FormalGen: the symbolic stage has a **hard, zero-false-positive formal kernel (Lean 4)**, whereas the numerical testing stage trusts an **unverified LLM-generated solver script** as an oracle that can reject a Lean-verified model (`target_stage = "composition"`). Designing a two-tier numerical verification gate — (1) **model-blind solver verification** (automatic mesh-convergence gate, dimensional/scaling invariance, patch tests / energy-balance checks, and AD-derived variational residuals that trigger *script repair* without ever seeing `expected`), followed strictly after convergence by (2) **model-vs-solver comparison** against pre-registered predictions — would prevent buggy solver scripts or under-resolved protocols (like `live.json`'s `n_rad=2`) from corrupting valid physical models, and would likely enable smaller open-weights reasoning models to close the full FormalGen loop reliably.
