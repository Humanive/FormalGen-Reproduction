#!/usr/bin/env python3
"""Run unmodified FormalGen agentic stages LIVE with a local Ollama LLM + Lean 4 + CalculiX 2.23.

Uses LocalOllamaResponsesAdapter to execute:
  1. formalgen.composition.run(...) on a clean, text-extractable 1-page source PDF summarizing
     the Euler-Bernoulli hollow cylindrical cantilever beam equations (Gere & Timoshenko; Wegst 2011),
     exercising:
       - pdftotext -layout quotation indexing & verbatim evidence checking
       - Reference extraction (prompts.REFERENCE)
       - Independent source review (prompts.REVIEW)
       - Frozen mathematical reference generation (prompts.STATIC_REFERENCE)
       - Blind composition factorization (prompts.STATIC_COMPOSE)
       - Lean 4.12.0 + mathlib verification & kernel axiom audit (verification.verify)
       - Automatic proof repair (repair_proof_failure) if any theorem fails
       - Final composition source review
  2. formalgen.simulation.test(...) on a Lean-verified cantilever model, exercising:
       - Autonomous test planning with pre-registered tolerances (simulation.PLAN)
       - Autonomous Python + CalculiX 2.23 script generation & execution (simulation.SCRIPT)
       - Automatic solver-error repair (up to 3 attempts) and independent judging

Every LLM call, prompt, response, Lean file, compiler log, and CalculiX script/output is
archived under the output directory (default: `.work/runs/live_agentic/`).
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = Path(os.environ.get("FORMALGEN_UPSTREAM", PROJECT_ROOT / ".work/upstream"))
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from formalgen import composition, simulation
from local_responses_adapter import LocalOllamaResponsesAdapter


SOURCE_LINES = [
    "Technical Reference Note: Hollow Circular Cantilever Bending Mechanics",
    "Adapted from Gere & Timoshenko (Mechanics of Materials) and Wegst (2011, JMBBM 4:744-755).",
    "",
    "1. Geometry and Material Regime",
    "Consider a prismatic, slender, isotropic linear-elastic hollow circular cantilever beam of",
    "length ell > 0, inner radius r_i > 0, and outer radius r_o > r_i. The wall material has",
    "uniform axial Young's modulus E > 0 (in Pa). The cantilever is rigidly clamped at z = 0",
    "and carries a static transverse tip load F > 0 (in N) at z = ell.",
    "",
    "2. Annular Cross-Section Properties",
    "The cross-sectional area A (in m^2) and second moment of area I (in m^4) of the circular",
    "annulus about its neutral bending axis are:",
    "    A = pi * (r_o^2 - r_i^2)",
    "    I = (pi / 4) * (r_o^4 - r_i^4)",
    "",
    "3. Flexural Rigidity and Cantilever Bending Stiffness",
    "Under small-strain Euler-Bernoulli slender-beam bending (neglecting transverse shear",
    "deformation and warping), the flexural rigidity B (in N*m^2) is the product of the",
    "Young's modulus and the second moment of area:",
    "    B = E * I",
    "For a cantilever beam under a transverse tip load F, the end-condition coefficient is",
    "c2 = 3 (dimensionless). The linear bending stiffness S (in N/m) and static tip deflection",
    "delta (in m) are given by:",
    "    S = c2 * B / ell^3 = 3 * E * I / ell^3",
    "    delta = F / S = F * ell^3 / (3 * E * I)",
    "",
    "4. Domain of Validity and Modeling Assumptions",
    "All lengths and moduli are strictly positive: r_i > 0, r_o > r_i, ell > 0, E > 0, F > 0.",
    "The formulation assumes linear isotropic elasticity, small deflections, plane sections",
    "remaining plane and normal to the neutral axis, and slender geometry (ell / r_o >> 1).",
]


def make_source_pdf(pdf_path: Path) -> Path:
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    with PdfPages(pdf_path) as pdf:
        fig = plt.figure(figsize=(8.5, 11.0))
        y = 0.94
        for idx, line in enumerate(SOURCE_LINES):
            weight = "bold" if idx == 0 or line[:2] in ("1.", "2.", "3.", "4.") else "normal"
            size = 12 if idx == 0 else 9.5
            fig.text(0.08, y, line, fontsize=size, fontweight=weight, family="monospace")
            y -= 0.028
        pdf.savefig(fig)
        plt.close(fig)
    return pdf_path


def main() -> None:
    elan_bin = str(Path.home() / ".elan/bin")
    if elan_bin not in os.environ.get("PATH", ""):
        os.environ["PATH"] = f"{elan_bin}:{os.environ.get('PATH', '')}"

    ccx = os.environ.get("CCX") or shutil.which("ccx") or str(PROJECT_ROOT / ".work/CalculiX/ccx_2.23/src/ccx_2.23")
    out_root = Path(os.environ.get("FORMALGEN_OUT", PROJECT_ROOT / ".work/runs/live_agentic"))
    out_root.mkdir(parents=True, exist_ok=True)

    pdf_path = make_source_pdf(out_root / "hollow_cantilever_reference.pdf")
    extracted = composition.pdf_text(pdf_path)
    (out_root / "extracted_pdftotext.txt").write_text(extracted)
    print(f"Created clean source PDF ({pdf_path.stat().st_size} bytes, {len(extracted)} extracted chars)", flush=True)

    model_name = "dengcao/Qwen3-30B-A3B-Instruct-2507:latest"
    api = LocalOllamaResponsesAdapter(
        model_override=model_name,
        num_ctx=32768,
        max_tokens=10240,
        temperature=0.05,
        seed=42,
        timeout_s=600,
    )

    # --- PART 1: Live composition.run ---
    goal = (
        "Formalize the static hollow circular cantilever bending mechanism from the source PDF. "
        "Map geometric and load inputs (r_i, r_o, ell, F) with shared material parameter E (and c2 = 3) "
        "through cross-sectional area A and second moment of area I to flexural rigidity B, "
        "cantilever bending stiffness S, and static tip deflection delta."
    )
    study_dir = out_root / "compose_study_v2"
    print("\n=== LIVE PART 1: formalgen.composition.run with local Qwen3-30B-A3B ===", flush=True)
    t0 = time.perf_counter()
    try:
        comp_result = composition.run(
            api,
            pdf_path,
            goal,
            study_dir,
            max_attempts=3,
            llm_model=model_name,
            required_representation="static_maps",
        )
        comp_error = None
    except Exception as exc:
        comp_result = None
        comp_error = f"{type(exc).__name__}: {exc}"
    comp_wall = time.perf_counter() - t0
    print(f"Live composition.run finished in {comp_wall:.1f}s | error={comp_error}", flush=True)
    if comp_result:
        print(json.dumps(comp_result, indent=2), flush=True)

    # --- PART 2: Live simulation.test ---
    # Use the live-accepted candidate if composition.run succeeded; otherwise use the Lean-verified
    # Pass 1 Euler-Bernoulli candidate from closed_loop_shear so we still test simulation.test live!
    sim_candidate = None
    sim_candidate_origin = None
    if comp_result and comp_result.get("accepted"):
        sim_candidate = composition.result_records(comp_result)[0]
        sim_candidate_origin = "live_composition_run"
    else:
        eb_inputs = PROJECT_ROOT / ".work/runs/closed_loop_shear/pass1_eb_proof/inputs.json"
        if eb_inputs.exists():
            sim_candidate = json.loads(eb_inputs.read_text())["candidate"]
            sim_candidate_origin = "lean_verified_pass1_eb_fallback"

    sim_report = None
    sim_error = None
    sim_wall = 0.0
    if sim_candidate is not None:
        print(f"\n=== LIVE PART 2: formalgen.simulation.test (candidate={sim_candidate_origin}) ===", flush=True)
        sim_dir = out_root / "simulation_test_v2"
        point = {
            "parameters": {"E": 1.5e9, "nu": 0.3, "c2": 3.0},
            "inputs": {"r_i": 0.02, "r_o": 0.04, "ell": 0.8, "F": 100.0},
        }
        # Restrict point keys to those declared in sim_candidate
        point["parameters"] = {k: v for k, v in point["parameters"].items() if k in sim_candidate["params"]}
        root_fields = set(sim_candidate["objects"][0]["fields"])
        point["inputs"] = {k: v for k, v in point["inputs"].items() if k in root_fields}

        t1 = time.perf_counter()
        try:
            sim_report = simulation.test(
                api,
                sim_candidate,
                sim_dir,
                point=point,
                question="Verify the cantilever bending stiffness S_eff (or S) and tip deflection delta of the slender hollow cylinder (r_i=0.02 m, r_o=0.04 m, ell=0.8 m, E=1.5 GPa, nu=0.3) under a 100 N transverse tip load using CalculiX 3D solid elements.",
                suggestions="Use CalculiX with two C3D20R hollow-cylinder meshes (e.g., 192 elements and 768 elements), clamp z=0, apply a 100 N transverse tip load in +x at z=ell (distributed across tip nodes or via a rigid body), read mean tip displacement in x, and compute stiffness S = F / u_tip in N/m. In readouts, write prediction using ONLY the model's exact terminal output names (e.g. 'delta' and 'S_eff'), NOT another readout name. Use rtol=0.10 and mesh_rtol=0.05.",
                ccx=ccx,
                llm_model=model_name,
                max_attempts=3,
                timeout_s=180,
            )
        except Exception as exc:
            sim_error = f"{type(exc).__name__}: {exc}"
        sim_wall = time.perf_counter() - t1
        print(f"Live simulation.test finished in {sim_wall:.1f}s | error={sim_error}", flush=True)
        if sim_report:
            print(json.dumps({k: v for k, v in sim_report.items() if k != "meshes"}, indent=2), flush=True)

    summary = {
        "llm_model": model_name,
        "composition_run": {
            "wall_s": round(comp_wall, 2),
            "error": comp_error,
            "result": comp_result,
        },
        "simulation_test": {
            "candidate_origin": sim_candidate_origin,
            "wall_s": round(sim_wall, 2),
            "error": sim_error,
            "report": sim_report,
        },
    }
    (out_root / "live_agentic_summary.json").write_text(json.dumps(summary, indent=2, default=str) + "\n")
    print("\nSaved live agentic summary to", out_root / "live_agentic_summary.json", flush=True)


if __name__ == "__main__":
    main()
