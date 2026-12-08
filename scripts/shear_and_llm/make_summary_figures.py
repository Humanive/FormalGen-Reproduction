#!/usr/bin/env python3
"""Generate summary plots from verified experimental JSON artifacts."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    fig_dir = root / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    fem = json.loads((root / "results/fem_sunflower_bamboo/effort_a_fem_summary.json").read_text())
    closed = json.loads((root / "results/closed_loop_euler_to_timoshenko/closed_loop_summary.json").read_text())

    # --- Figure 1: Sunflower-Bamboo 3D FEM Convergence & Angle Sweep ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.8), dpi=160)

    # Panel A: Mesh convergence (relative error vs analytical composition)
    conv = fem["mesh_convergence"]
    elems = [r["elements"] for r in conv]
    err_D = [r["diagonal"]["rel_error"] * 100 for r in conv]
    err_A = [r["aligned"]["rel_error"] * 100 for r in conv]
    ax1.plot(elems, err_D, "o-", lw=2, ms=7, color="#1f77b4", label="Diagonal 53.13° (B_g_D)")
    ax1.plot(elems, err_A, "s-", lw=2, ms=7, color="#d62728", label="Aligned 0° (B_g_A)")
    ax1.axhline(0.0, color="black", lw=0.8, ls="--", alpha=0.6)
    ax1.axhline(0.68, color="#1f77b4", lw=1.0, ls=":", alpha=0.7, label="Archived paper fine (+0.68%)")
    ax1.axhline(0.14, color="#d62728", lw=1.0, ls=":", alpha=0.7, label="Archived paper fine (+0.14%)")
    ax1.annotate(
        "live.json coarse (n_rad=2)\n-4.35% -> fails 1% mesh_rtol",
        xy=(elems[0], err_D[0]),
        xytext=(150, -3.6),
        arrowprops=dict(arrowstyle="->", color="#444"),
        fontsize=8.5,
        bbox=dict(boxstyle="round,pad=0.3", fc="#fff3cd", ec="#d39e00"),
    )
    ax1.set_xscale("log")
    ax1.set_xlabel("C3D20R Elements (log scale)")
    ax1.set_ylabel("Relative Error vs Analytical Composition (%)")
    ax1.set_title("A. Fresh CalculiX 2.23 Mesh Convergence")
    ax1.grid(True, which="both", ls=":", alpha=0.4)
    ax1.legend(fontsize=8, loc="lower right")

    # Panel B: Angle sweep + Matched Coupling Residual (Supplementary Fig. 1)
    sweep = fem["angle_sweep"]
    angs = [r["angle_deg"] for r in sweep]
    b_fem = [r["B_fem_Nm2"] / 1e3 for r in sweep]
    b_law = [r["B_law_Nm2"] / 1e3 for r in sweep]
    mc_res = [r["matched_coupling_mismatch"] * 100 for r in sweep]

    l1 = ax2.plot(angs, b_law, "-", lw=2, color="#2ca02c", label="Bonded laminate wall law")
    l2 = ax2.plot(angs, b_fem, "o", ms=7, color="#1f77b4", label="Fresh CalculiX 2.23 (1536 C3D20R)")
    ax2.set_xlabel("Prescribed Fiber Angle θ (degrees)")
    ax2.set_ylabel("Flexural Rigidity B (kN·m²)", color="#1f77b4")
    ax2.tick_params(axis="y", labelcolor="#1f77b4")
    ax2.set_title("B. Angle Sweep & Matched-Coupling Violation")
    ax2.grid(True, ls=":", alpha=0.4)

    ax2b = ax2.twinx()
    l3 = ax2b.plot(angs, mc_res, "^--", lw=1.6, ms=6, color="#ff7f0e", label="Matched-coupling mismatch (%)")
    ax2b.set_ylabel("(Q̄12 − ν_m Q̄22) / Q̄22 (%)", color="#ff7f0e")
    ax2b.tick_params(axis="y", labelcolor="#ff7f0e")
    ax2b.set_ylim(-2, 26)
    lines = l1 + l2 + l3
    ax2.legend(lines, [l.get_label() for l in lines], fontsize=8, loc="upper right")

    fig.tight_layout()
    fig.savefig(fig_dir / "sunflower_bamboo_fem_reproduction.png", dpi=160)
    plt.close(fig)

    # --- Figure 2: Closed-Loop Revision (Euler-Bernoulli vs Timoshenko vs CalculiX 2.23) ---
    fig, ax = plt.subplots(figsize=(7.6, 4.6), dpi=160)
    regimes = ["Slender Cantilever\n(L/r_o = 20, L = 800 mm)", "Stubby Cantilever\n(L/r_o = 5, L = 200 mm)"]
    eb_errs = [
        closed["pass1_euler_bernoulli"]["simulation"]["slender_L800"]["rel_error"] * 100,
        closed["pass1_euler_bernoulli"]["simulation"]["stubby_L200"]["rel_error"] * 100,
    ]
    timo_errs = [
        closed["pass2_timoshenko"]["simulation"]["slender_L800"]["rel_error"] * 100,
        closed["pass2_timoshenko"]["simulation"]["stubby_L200"]["rel_error"] * 100,
    ]
    x = np.arange(len(regimes))
    w = 0.34
    b1 = ax.bar(x - w / 2, eb_errs, w, color="#d62728", alpha=0.85, label="Pass 1: Euler-Bernoulli (Lean 33/33 passed)")
    b2 = ax.bar(x + w / 2, timo_errs, w, color="#2ca02c", alpha=0.85, label="Pass 2: Timoshenko Mutation (Lean 51/51 passed)")
    ax.axhspan(-5, 5, color="#e6f4ea", alpha=0.55, zorder=0, label="Pre-registered ±5% tolerance band")
    ax.axhline(0, color="black", lw=0.8)
    ax.axhline(5, color="#2ca02c", lw=0.8, ls="--")
    ax.axhline(-5, color="#2ca02c", lw=0.8, ls="--")

    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            va = "bottom" if h >= 0 else "top"
            offset = 0.35 if h >= 0 else -0.45
            ax.text(bar.get_x() + bar.get_width() / 2, h + offset, f"{h:+.2f}%", ha="center", va=va, fontsize=9, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(regimes)
    ax.set_ylabel("CalculiX 2.23 vs Model Relative Error (S_FEM / S_pred − 1, %)")
    ax.set_title("Closed-Loop Revision: Lean-Verified Model Falsified by 3D FEM & Repaired")
    ax.set_ylim(-14.5, 6.8)
    ax.grid(True, axis="y", ls=":", alpha=0.4)
    ax.legend(fontsize=8.2, loc="lower left")
    fig.tight_layout()
    fig.savefig(fig_dir / "closed_loop_shear_revision.png", dpi=160)
    plt.close(fig)
    print("Generated figures in", fig_dir)


if __name__ == "__main__":
    main()
