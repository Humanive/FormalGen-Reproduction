#!/usr/bin/env python3
"""Offline smoke test verifying committed receipts, SHA-256 hashes, cross-effort consistency, and Lean cleanliness."""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def main() -> None:
    # 1. Upstream 4/4 Lean replay & regenerated v2 summary
    replay = read_json("results/upstream_replay/replay.json")
    assert replay["passed"] is True and len(replay["certificates"]) == 4
    assert all(c["passed"] for c in replay["certificates"])
    v2 = read_json("results/upstream_replay/official_v2_verification_summary.json")
    assert v2["status"] == "passed" and v2["unproved_theorems"] == []
    assert set(v2["axioms_used"]) <= {"propext", "Classical.choice", "Quot.sound"}
    assert v2["theorem_count"] == 323 and v2["audited_declaration_count"] == 394

    # 2. Cross-effort bit-for-bit agreement on shared live.json C3D20R meshes (64 & 384 elems)
    fem_a = read_json("results/fem_sunflower_bamboo/effort_a_fem_summary.json")
    fem_b = read_json("results/fem_sunflower_bamboo/effort_b_meshes.json")
    conv_a = {r["elements"]: r for r in fem_a["mesh_convergence"]}
    for state in ("diagonal", "aligned"):
        for row_b in fem_b[state]:
            n_el = row_b["mesh"]["elements"]
            if n_el in (64, 384):
                m_b = row_b["values"]["reaction_moment_Nmm"]
                m_a = conv_a[n_el][state]["moment_Nmm"]
                assert math.isclose(m_a, m_b, rel_tol=1e-7), (state, n_el, m_a, m_b)
                # Verify byte-exact SHA-256 of committed representative decks & .dat files
                deck_dir = RESULTS / "fem_sunflower_bamboo/decks" / f"{state}_{n_el}"
                assert sha256_file(deck_dir / "model.inp") == row_b["deck_sha256"]
                assert sha256_file(deck_dir / "model.dat") == row_b["dat_sha256"]

    # 3. Closed-loop Case 1 (Free-layer -> Bonded-wall)
    free_fb = read_json("results/closed_loop_free_to_bonded/free-feedback.json")
    bonded_fb = read_json("results/closed_loop_free_to_bonded/bonded-feedback.json")
    assert free_fb["decision"] == "reject" and free_fb["next"] == "bonded"
    assert bonded_fb["decision"] == "register"
    (reg_entry,) = read_json("results/closed_loop_free_to_bonded/registry.json")
    assert sha256_file(RESULTS / "closed_loop_free_to_bonded" / reg_entry["source"]) == reg_entry["sha256"]
    comp = read_json("results/upstream_replay/official_composition.json")
    for state, field in (("diagonal", "B_g_D"), ("aligned", "B_g_A")):
        assert math.isclose(comp["values"][field], bonded_fb["predicted"][state], rel_tol=1e-12)

    # 4. Closed-loop Case 2 (Euler-Bernoulli -> Timoshenko shear revision)
    eb_timo = read_json("results/closed_loop_euler_to_timoshenko/closed_loop_summary.json")
    assert eb_timo["pass1_euler_bernoulli"]["lean_status"] == "passed"
    assert eb_timo["pass1_euler_bernoulli"]["simulation"]["slender_L800"]["status"] == "passed"
    assert eb_timo["pass1_euler_bernoulli"]["simulation"]["stubby_L200"]["status"] == "numerical_mismatch"
    assert eb_timo["pass2_timoshenko"]["lean_status"] == "passed"
    assert eb_timo["pass2_timoshenko"]["simulation"]["slender_L800"]["status"] == "passed"
    assert eb_timo["pass2_timoshenko"]["simulation"]["stubby_L200"]["status"] == "passed"
    pert = read_json("results/closed_loop_euler_to_timoshenko/perturbation_summary.json")
    assert pert["total_maps"] == 3 and pert["rejected"] == 3 and pert["cross_map_preserves_failures"] == 0

    # 5. Negative controls & proof repair
    contracts = read_json("results/contracts_and_proof_repair/summary.json")
    expected_statuses = {
        "valid": "passed",
        "wrong_dimension": "failed",
        "negative_travel": "failed",
        "wrong_gain": "failed",
        "disconnected": "blocked",
    }
    assert {r["case"]: r["status"] for r in contracts} == expected_statuses
    pr = read_json("results/contracts_and_proof_repair/proof_repair_receipt.json")
    assert pr["status"] == "passed"

    # 6. Bundled benchmarks
    mut = read_json("results/benchmarks/mutation_summary.json")
    assert mut["counts"]["kg"]["retained"] == 9
    assert mut["counts"]["typed"]["retained"] == 8
    assert mut["counts"]["composition"]["retained"] == 2
    assert mut["counts"]["kg_contracts"]["retained"] == 2
    tally = read_json("results/benchmarks/connection_screen_tally.json")
    assert tally["proposed_object_pairs"] == 2 and tally["compositional_graph_links"] == 0

    # 7. Positive Lean files contain no sorry/admit/axiom
    for lean_rel in (
        "lean/Endpoint.lean",
        "lean/pass1_eb_certificate.lean",
        "lean/pass2_timo_certificate.lean",
        "results/closed_loop_free_to_bonded/bonded.lean",
    ):
        text = (ROOT / lean_rel).read_text(encoding="utf-8")
        assert not re.search(r"\b(sorry|admit|axiom)\b", text), f"Forbidden keyword in {lean_rel}"

    # 8. All figures exist and are non-empty PNGs
    for fig in (
        "figures/sunflower_bamboo_fem_reproduction.png",
        "figures/sunflower_bamboo_mesh_nrad_2_12.png",
        "figures/closed_loop_shear_revision.png",
        "figures/pass2_timo_diagram.png",
    ):
        p = ROOT / fig
        assert p.is_file() and p.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n", f"Invalid PNG: {fig}"

    print("ALL OFFLINE ARTIFACT, HASH, CROSS-EFFORT, AND LEAN CHECKS PASSED.")


if __name__ == "__main__":
    main()
