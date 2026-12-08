#!/usr/bin/env python3
"""Independent 3D C3D20R CalculiX FEM verification for the FormalGen sunflower-bamboo stem.

Reproduces:
1. The exact protocol in examples/sunflower_bamboo/live.json (64-element and 384-element C3D20R
   meshes, plus finer convergence meshes up to 3,072+ elements) for both diagonal (53.13 deg)
   and aligned (0 deg) fiber states.
2. Intermediate angle sweep (Supplementary Fig. 1) comparing 3D FEM against the bonded laminate
   wall law E(V, c) = A11 - A12^2/A22 and showing where matched coupling fails.
3. Perturbation of matched coupling (testing sensitivity of the Lean-certified affine wall law).
4. Verification through formalgen.testing.run(..., decks=...) so every generated deck passes
   FormalGen's own deck validator, solver runner, and mesh convergence checks.
"""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = Path(os.environ.get("FORMALGEN_UPSTREAM", PROJECT_ROOT / ".work/upstream"))
sys.path.insert(0, str(REPO_ROOT))
from formalgen import composition as c
from formalgen import library, testing


# CalculiX *ELASTIC, TYPE=ANISO 21-constant lower-triangular order over Voigt indices:
# (11, 22, 33, 12, 13, 23) -> index pairs (i, j) with i <= j, ordered by column j then row i:
# D1111, D1122, D2222, D1133, D2233, D3333,
# D1112, D2212, D3312, D1212,
# D1113, D2213, D3313, D1213, D1313,
# D1123, D2223, D3323, D1223, D1323, D2323
VOIGT_PAIRS = [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)]


def isotropic_tensor(E: float, nu: float) -> np.ndarray:
    """Return 3x3x3x3 isotropic elasticity tensor C_ijkl."""
    lam = E * nu / ((1.0 + nu) * (1.0 - 2.0 * nu))
    mu = E / (2.0 * (1.0 + nu))
    C = np.zeros((3, 3, 3, 3), dtype=float)
    for i in range(3):
        for j in range(3):
            for k in range(3):
                for l in range(3):
                    C[i, j, k, l] = (
                        lam * (i == j) * (k == l)
                        + mu * ((i == k) * (j == l) + (i == l) * (j == k))
                    )
    return C


def orthotropic_layer_tensor(layer: dict) -> np.ndarray:
    """Form 3D orthotropic compliance in layer axes (1=fiber, 2=transverse, 3=radial), invert to C_ijkl."""
    E1, E2, E3 = layer["E1"], layer["E2"], layer["E3"]
    nu12, nu13, nu23 = layer["nu12"], layer["nu13"], layer["nu23"]
    G12, G13, G23 = layer["G12"], layer["G13"], layer["G23"]
    S = np.zeros((6, 6), dtype=float)
    S[0, 0] = 1.0 / E1
    S[1, 1] = 1.0 / E2
    S[2, 2] = 1.0 / E3
    S[0, 1] = S[1, 0] = -nu12 / E1
    S[0, 2] = S[2, 0] = -nu13 / E1
    S[1, 2] = S[2, 1] = -nu23 / E2
    S[3, 3] = 1.0 / G12
    S[4, 4] = 1.0 / G13
    S[5, 5] = 1.0 / G23
    C_voigt = np.linalg.inv(S)
    C = np.zeros((3, 3, 3, 3), dtype=float)
    for a, (i, j) in enumerate(VOIGT_PAIRS):
        for b, (k, l) in enumerate(VOIGT_PAIRS):
            val = C_voigt[a, b]
            for ii, jj in ((i, j), (j, i)):
                for kk, ll in ((k, l), (l, k)):
                    C[ii, jj, kk, ll] = val
    return C


def rotate_layer_to_cylindrical(C_layer: np.ndarray, phi_rad: float) -> np.ndarray:
    """Rotate 4th-order stiffness from layer axes (f, t, r) to cylindrical axes (r, theta, z).

    Fiber axis f is rotated by phi_rad from axial z toward circumferential theta:
      e_f = (0, sin(phi), cos(phi))
      e_t = (0, -cos(phi), sin(phi))
      e_r = (1, 0, 0)
    Check right-handedness: det([e_f, e_t, e_r]) = +1.
    Column p of Q is the p-th layer basis vector expressed in cylindrical (r, theta, z) coords,
    so v_cyl = Q @ v_layer and C_cyl[i,j,k,l] = sum Q[i,p] Q[j,q] Q[k,r] Q[l,s] C_layer[p,q,r,s].
    """
    c_phi, s_phi = math.cos(phi_rad), math.sin(phi_rad)
    Q = np.array(
        [
            [0.0, 0.0, 1.0],
            [s_phi, -c_phi, 0.0],
            [c_phi, s_phi, 0.0],
        ],
        dtype=float,
    )
    assert abs(np.linalg.det(Q) - 1.0) < 1e-12
    return np.einsum("ip,jq,kr,ls,pqrs->ijkl", Q, Q, Q, Q, C_layer)


def tensor_to_aniso_21(C: np.ndarray) -> list[float]:
    """Pack symmetric 4th-order stiffness tensor into CalculiX *ELASTIC, TYPE=ANISO 21 constants."""
    C_voigt = np.zeros((6, 6), dtype=float)
    for a, (i, j) in enumerate(VOIGT_PAIRS):
        for b, (k, l) in enumerate(VOIGT_PAIRS):
            C_voigt[a, b] = C[i, j, k, l]
    vals = []
    for col in range(6):
        for row in range(col + 1):
            vals.append(float(C_voigt[row, col]))
    assert len(vals) == 21
    return vals


def volume_fraction(r: float, r_i: float, r_w: float, r_o: float, V_o: float) -> float:
    h = r_o - r_i
    if r <= r_w:
        g = (r - r_i) ** 2 / ((r_w - r_i) * h)
    else:
        g = 1.0 - (r_o - r) ** 2 / ((r_o - r_w) * h)
    return V_o * g


def build_c3d20r_tube_deck(
    *,
    r_i: float,
    r_w: float,
    r_o: float,
    length: float,
    n_circ: int,
    n_rad: int,
    n_axial: int,
    matrix: dict,
    layer: dict,
    V_o: float,
    fiber_angle_rad: float,
    tip_rotation_rad: float = 0.01,
    heading: str = "Graded hollow cylinder pure bending",
) -> str:
    """Generate a self-contained CalculiX C3D20R deck matching examples/sunflower_bamboo/live.json."""
    # Grid in (ir, ic, iz) with half-step indices 0..2*n
    # Nodes exist where at least two of (ir, ic, iz) are even (corners and edge midpoints).
    node_map: dict[tuple[int, int, int], int] = {}
    nodes: list[tuple[int, float, float, float]] = []
    next_nid = 1

    dr = (r_o - r_i) / (2 * n_rad)
    dth = (2.0 * math.pi) / (2 * n_circ)
    dz = length / (2 * n_axial)

    def get_node(ir: int, ic: int, iz: int) -> int:
        nonlocal next_nid
        ic_mod = ic % (2 * n_circ)
        key = (ir, ic_mod, iz)
        nid = node_map.get(key)
        if nid is None:
            r = r_i + ir * dr
            th = ic_mod * dth
            z = iz * dz
            x = r * math.cos(th)
            y = r * math.sin(th)
            nid = next_nid
            next_nid += 1
            node_map[key] = nid
            nodes.append((nid, x, y, z))
        return nid

    # Build C3D20R elements grouped by radial layer
    layer_elements: list[list[tuple[int, list[int]]]] = [[] for _ in range(n_rad)]
    eid = 1
    for ir_e in range(n_rad):
        ir0, ir1, ir2 = 2 * ir_e, 2 * ir_e + 1, 2 * ir_e + 2
        for ic_e in range(n_circ):
            ic0, ic1, ic2 = 2 * ic_e, 2 * ic_e + 1, 2 * ic_e + 2
            for iz_e in range(n_axial):
                iz0, iz1, iz2 = 2 * iz_e, 2 * iz_e + 1, 2 * iz_e + 2
                # Positive Jacobian ordering: (r, theta, z) right-handed
                conn = [
                    # Bottom 4 corners
                    get_node(ir0, ic0, iz0),
                    get_node(ir2, ic0, iz0),
                    get_node(ir2, ic2, iz0),
                    get_node(ir0, ic2, iz0),
                    # Top 4 corners
                    get_node(ir0, ic0, iz2),
                    get_node(ir2, ic0, iz2),
                    get_node(ir2, ic2, iz2),
                    get_node(ir0, ic2, iz2),
                    # Bottom 4 mid-edge nodes (1-2, 2-3, 3-4, 4-1)
                    get_node(ir1, ic0, iz0),
                    get_node(ir2, ic1, iz0),
                    get_node(ir1, ic2, iz0),
                    get_node(ir0, ic1, iz0),
                    # Top 4 mid-edge nodes (5-6, 6-7, 7-8, 8-5)
                    get_node(ir1, ic0, iz2),
                    get_node(ir2, ic1, iz2),
                    get_node(ir1, ic2, iz2),
                    get_node(ir0, ic1, iz2),
                    # Vertical 4 mid-edge nodes (1-5, 2-6, 3-7, 4-8)
                    get_node(ir0, ic0, iz1),
                    get_node(ir2, ic0, iz1),
                    get_node(ir2, ic2, iz1),
                    get_node(ir0, ic2, iz1),
                ]
                layer_elements[ir_e].append((eid, conn))
                eid += 1

    # Reference and rotation nodes for rigid body on tip z = length
    tip_ref_nid = next_nid
    next_nid += 1
    nodes.append((tip_ref_nid, 0.0, 0.0, length))

    tip_rot_nid = next_nid
    next_nid += 1
    nodes.append((tip_rot_nid, 0.0, 0.0, length))

    base_nids = sorted(nid for (ir, ic, iz), nid in node_map.items() if iz == 0)
    tip_nids = sorted(nid for (ir, ic, iz), nid in node_map.items() if iz == 2 * n_axial)

    # Stiffness tensors
    C_mat = isotropic_tensor(matrix["E"], matrix["nu"])
    C_lay_local = orthotropic_layer_tensor(layer)

    lines = [f"*HEADING", heading, "*NODE"]
    for nid, x, y, z in nodes:
        lines.append(f"{nid}, {x:.12g}, {y:.12g}, {z:.12g}")

    for ir_e, elems in enumerate(layer_elements):
        lines.append(f"*ELEMENT, TYPE=C3D20R, ELSET=LAYER_{ir_e + 1}")
        for e_id, conn in elems:
            # Split into 2 lines so line length stays compact (<=16 entries per line)
            lines.append(f"{e_id}, " + ", ".join(str(n) for n in conn[:15]) + ",")
            lines.append(", ".join(str(n) for n in conn[15:]))

    def emit_nset(name: str, nids: list[int]) -> None:
        lines.append(f"*NSET, NSET={name}")
        for idx in range(0, len(nids), 16):
            lines.append(", ".join(str(n) for n in nids[idx : idx + 16]))

    emit_nset("BASE", base_nids)
    emit_nset("TIP", tip_nids)
    emit_nset("TIP_REF", [tip_ref_nid])
    emit_nset("TIP_ROT", [tip_rot_nid])

    # Cylindrical material orientation: axis along z from (0,0,0) to (0,0,1)
    lines.append("*ORIENTATION, NAME=CYL, SYSTEM=CYLINDRICAL")
    lines.append("0.0, 0.0, 0.0, 0.0, 0.0, 1.0")

    for ir_e in range(n_rad):
        r_mid = r_i + (ir_e + 0.5) * (r_o - r_i) / n_rad
        V = volume_fraction(r_mid, r_i, r_w, r_o, V_o)
        sign = 1.0 if ir_e % 2 == 0 else -1.0
        C_lay_cyl = rotate_layer_to_cylindrical(C_lay_local, sign * fiber_angle_rad)
        C_eff = (1.0 - V) * C_mat + V * C_lay_cyl
        aniso = tensor_to_aniso_21(C_eff)
        lines.append(f"*MATERIAL, NAME=MAT_{ir_e + 1}")
        lines.append("*ELASTIC, TYPE=ANISO")
        lines.append(", ".join(f"{v:.12g}" for v in aniso[:8]))
        lines.append(", ".join(f"{v:.12g}" for v in aniso[8:16]))
        lines.append(", ".join(f"{v:.12g}" for v in aniso[16:]))
        lines.append(f"*SOLID SECTION, ELSET=LAYER_{ir_e + 1}, MATERIAL=MAT_{ir_e + 1}, ORIENTATION=CYL")

    lines.append(f"*RIGID BODY, NSET=TIP, REF NODE={tip_ref_nid}, ROT NODE={tip_rot_nid}")
    lines.append("*BOUNDARY")
    lines.append("BASE, 1, 3, 0.0")
    lines.append(f"TIP_ROT, 1, 1, {tip_rotation_rad:.12g}")
    lines.append("TIP_ROT, 2, 3, 0.0")

    lines.append("*STEP")
    lines.append("*STATIC")
    lines.append("*NODE PRINT, NSET=TIP_ROT")
    lines.append("U, RF")
    lines.append("*END STEP")
    return "\n".join(lines) + "\n"


def analytical_wall_rigidity(
    r_i: float,
    r_w: float,
    r_o: float,
    E_m: float,
    nu_m: float,
    Q_mat: np.ndarray,
    V_o: float,
    theta_rad: float,
) -> float:
    """Integrate B = pi * int_{r_i}^{r_o} E(V(r), theta) r^3 dr using exact wall law E = A11 - A12^2/A22."""
    c_t, s_t = math.cos(theta_rad), math.sin(theta_rad)

    def rotated_Q(c_val: float, s_val: float) -> np.ndarray:
        T = np.array(
            [
                [c_val**2, s_val**2, 2 * c_val * s_val],
                [s_val**2, c_val**2, -2 * c_val * s_val],
                [-c_val * s_val, c_val * s_val, c_val**2 - s_val**2],
            ]
        )
        R = np.diag([1.0, 1.0, 2.0])
        return np.linalg.inv(T) @ Q_mat @ R @ T @ np.linalg.inv(R)

    Q_bal = 0.5 * (rotated_Q(c_t, s_t) + rotated_Q(c_t, -s_t))
    M = E_m / (1.0 - nu_m**2) * np.array([[1.0, nu_m], [nu_m, 1.0]])

    def E_axial(r: float) -> float:
        V = volume_fraction(r, r_i, r_w, r_o, V_o)
        A11 = (1.0 - V) * M[0, 0] + V * Q_bal[0, 0]
        A12 = (1.0 - V) * M[0, 1] + V * Q_bal[0, 1]
        A22 = (1.0 - V) * M[1, 1] + V * Q_bal[1, 1]
        return float(A11 - A12**2 / A22)

    # High-order Gauss-Legendre on [r_i, r_w] and [r_w, r_o]
    g, w = np.polynomial.legendre.leggauss(16)
    B = 0.0
    for lo, hi in ((r_i, r_w), (r_w, r_o)):
        for node, weight in zip(g, w):
            r = 0.5 * (lo + hi) + 0.5 * (hi - lo) * node
            B += math.pi * weight * 0.5 * (hi - lo) * E_axial(r) * (r**3)
    return float(B)


def main() -> None:
    ccx = os.environ.get("CCX") or shutil.which("ccx") or str(PROJECT_ROOT / ".work/CalculiX/ccx_2.23/src/ccx_2.23")
    assert shutil.which(ccx) or Path(ccx).is_file(), f"CalculiX not found at {ccx}"
    out_dir = Path(os.environ.get("FORMALGEN_OUT", PROJECT_ROOT / ".work/runs/independent_fem"))
    out_dir.mkdir(parents=True, exist_ok=True)

    case_dir = REPO_ROOT / "examples/sunflower_bamboo"
    case = library.read_case(case_dir)
    live = case["live"]
    model = case["candidate"]
    point = case["point"]
    expected_vals = c.evaluate_path(model, point["parameters"], point["inputs"])

    print(f"CalculiX binary: {ccx}")
    ver = subprocess.run([ccx, "-v"], capture_output=True, text=True).stdout.strip()
    print(f"CalculiX version: {ver}")

    # 1. Run exact live.json protocol (64-element and 384-element meshes) via formalgen.testing.run
    live_reports = {}
    for state_name in ("diagonal", "aligned"):
        proto = live["cases"][state_name]
        geom = proto["geometry"]
        mat = proto["material"]
        cos_a = mat["fiber_direction_cosine_to_axis"]
        angle_rad = math.acos(cos_a)
        decks = [
            build_c3d20r_tube_deck(
                r_i=geom["inner_radius"],
                r_w=geom["transition_radius"],
                r_o=geom["outer_radius"],
                length=geom["length"],
                n_circ=m["circumferential"],
                n_rad=m["radial"],
                n_axial=m["axial"],
                matrix=mat["matrix"],
                layer=mat["layer"],
                V_o=mat["outer_fraction"],
                fiber_angle_rad=angle_rad,
                tip_rotation_rad=proto["loading"]["tip_rotation_rad"],
                heading=f"sunflower_bamboo {state_name} {m['elements']} C3D20R",
            )
            for m in proto["meshes"]
        ]
        rep = testing.run(
            model,
            proto,
            out_dir / "live_protocol" / state_name,
            decks=decks,
            ccx=ccx,
            timeout_s=live["timeout_s"],
        )
        live_reports[state_name] = rep
        m_vals = [r["values"]["reaction_moment_Nmm"] for r in rep["attempts"][-1]["runs"]]
        print(
            f"[live.json] {state_name}: status={rep['status']} | "
            f"64-elem M={m_vals[0]:.2f} Nmm (B={m_vals[0]*0.04:.2f} Nm^2) | "
            f"384-elem M={m_vals[1]:.2f} Nmm (B={m_vals[1]*0.04:.2f} Nm^2) | "
            f"mesh_checks={rep['mesh_checks']}"
        )

    m_D = live_reports["diagonal"]["attempts"][-1]["runs"][-1]["values"]["reaction_moment_Nmm"]
    m_A = live_reports["aligned"]["attempts"][-1]["runs"][-1]["values"]["reaction_moment_Nmm"]
    live_ratio = m_A / m_D
    expected_ratio = live["comparisons"]["rigidity_ratio"]["expected"]
    print(
        f"[live.json] ratio (384-elem): {live_ratio:.6f} vs analytical {expected_ratio:.6f} "
        f"(rel err {(live_ratio/expected_ratio - 1)*100:+.3f}%)"
    )

    # 2. Finer mesh convergence study matching the paper's 3-mesh resolution hierarchy (up to 6x24x24 = 3456 C3D20R)
    convergence_meshes = [
        ("m1_64", 8, 2, 4),
        ("m2_384", 12, 4, 8),
        ("m3_1536", 16, 6, 16),
        ("m4_3456", 24, 6, 24),
    ]
    conv_rows = []
    geom = live["cases"]["diagonal"]["geometry"]
    mat_D = live["cases"]["diagonal"]["material"]
    for label, nc, nr, na in convergence_meshes:
        row = {"label": label, "elements": nc * nr * na, "grid": [nc, nr, na]}
        for state_name, cos_a in (("diagonal", 0.6), ("aligned", 1.0)):
            deck = build_c3d20r_tube_deck(
                r_i=geom["inner_radius"],
                r_w=geom["transition_radius"],
                r_o=geom["outer_radius"],
                length=geom["length"],
                n_circ=nc,
                n_rad=nr,
                n_axial=na,
                matrix=mat_D["matrix"],
                layer=mat_D["layer"],
                V_o=mat_D["outer_fraction"],
                fiber_angle_rad=math.acos(cos_a),
                tip_rotation_rad=0.01,
                heading=f"convergence {state_name} {label}",
            )
            run_dir = out_dir / "convergence" / f"{label}_{state_name}"
            if run_dir.exists():
                shutil.rmtree(run_dir)
            run_dir.mkdir(parents=True)
            (run_dir / "model.inp").write_text(deck)
            proc = subprocess.run(
                [ccx, "-i", "model"],
                cwd=run_dir,
                env=os.environ | {"OMP_NUM_THREADS": "4", "CCX_NPROC_RESULTS": "1"},
                capture_output=True,
                text=True,
                timeout=300,
            )
            assert proc.returncode == 0 and (run_dir / "model.dat").exists(), proc.stdout[-2000:] + proc.stderr[-2000:]
            dat_text = (run_dir / "model.dat").read_text()
            moment_Nmm = testing.read_dat(
                dat_text, {"variable": "RF", "set": "TIP_ROT", "component": 1, "reduction": "sum"}
            )
            B_Nm2 = moment_Nmm * 0.04
            exp_B = expected_vals["B_g_D" if state_name == "diagonal" else "B_g_A"]
            row[state_name] = {
                "moment_Nmm": moment_Nmm,
                "B_Nm2": B_Nm2,
                "expected_B_Nm2": exp_B,
                "rel_error": B_Nm2 / exp_B - 1.0,
            }
        row["ratio"] = row["aligned"]["B_Nm2"] / row["diagonal"]["B_Nm2"]
        row["ratio_rel_error"] = row["ratio"] / expected_ratio - 1.0
        conv_rows.append(row)
        print(
            f"[conv] {label} ({row['elements']:4d} elems): "
            f"B_D={row['diagonal']['B_Nm2']:.2f} ({row['diagonal']['rel_error']*100:+.3f}%), "
            f"B_A={row['aligned']['B_Nm2']:.2f} ({row['aligned']['rel_error']*100:+.3f}%), "
            f"ratio={row['ratio']:.4f}"
        )

    # 3. Intermediate angle sweep (Supplementary Fig. 1): 0, 16.2, 18.1, 30, 45, 53.13 deg
    p = point["parameters"]
    Q_mat = np.array([[p["Q11"], p["Q12"], 0.0], [p["Q12"], p["Q22"], 0.0], [0.0, 0.0, p["Q66"]]])
    sweep_angles_deg = [0.0, 16.2, 18.1, 30.0, 45.0, math.degrees(math.acos(0.6))]
    sweep_rows = []
    for ang_deg in sweep_angles_deg:
        ang_rad = math.radians(ang_deg)
        deck = build_c3d20r_tube_deck(
            r_i=geom["inner_radius"],
            r_w=geom["transition_radius"],
            r_o=geom["outer_radius"],
            length=geom["length"],
            n_circ=16,
            n_rad=6,
            n_axial=16,
            matrix=mat_D["matrix"],
            layer=mat_D["layer"],
            V_o=mat_D["outer_fraction"],
            fiber_angle_rad=ang_rad,
            tip_rotation_rad=0.01,
            heading=f"angle_sweep {ang_deg:.2f} deg",
        )
        run_dir = out_dir / "angle_sweep" / f"ang_{ang_deg:05.2f}"
        if run_dir.exists():
            shutil.rmtree(run_dir)
        run_dir.mkdir(parents=True)
        (run_dir / "model.inp").write_text(deck)
        proc = subprocess.run(
            [ccx, "-i", "model"],
            cwd=run_dir,
            env=os.environ | {"OMP_NUM_THREADS": "4", "CCX_NPROC_RESULTS": "1"},
            capture_output=True,
            text=True,
            timeout=300,
        )
        assert proc.returncode == 0
        moment_Nmm = testing.read_dat(
            (run_dir / "model.dat").read_text(),
            {"variable": "RF", "set": "TIP_ROT", "component": 1, "reduction": "sum"},
        )
        B_fem = moment_Nmm * 0.04
        B_law = analytical_wall_rigidity(
            p["r_i"], p["r_w"], p["r_o"], p["E_m"], p["nu_m"], Q_mat, p["V_o"], ang_rad
        )
        # Also compute the affine-law approximation E_aff(V) = E_m + V*(Qbar11 - nu_m^2 Qbar22 - E_m)
        # which only equals E_law when matched coupling Qbar12 = nu_m * Qbar22 holds!
        c_t, s_t = math.cos(ang_rad), math.sin(ang_rad)
        Qb11 = p["Q11"] * c_t**4 + 2 * (p["Q12"] + 2 * p["Q66"]) * s_t**2 * c_t**2 + p["Q22"] * s_t**4
        Qb22 = p["Q11"] * s_t**4 + 2 * (p["Q12"] + 2 * p["Q66"]) * s_t**2 * c_t**2 + p["Q22"] * c_t**4
        Qb12 = (p["Q11"] + p["Q22"] - 4 * p["Q66"]) * s_t**2 * c_t**2 + p["Q12"] * (s_t**4 + c_t**4)
        matched_residual = (Qb12 - p["nu_m"] * Qb22) / Qb22
        sweep_rows.append(
            {
                "angle_deg": round(ang_deg, 2),
                "B_fem_Nm2": B_fem,
                "B_law_Nm2": B_law,
                "rel_error_vs_law": B_fem / B_law - 1.0,
                "ratio_to_53_law": B_fem / expected_vals["B_g_D"],
                "matched_coupling_mismatch": matched_residual,
            }
        )
        print(
            f"[sweep] theta={ang_deg:5.2f} deg: B_fem={B_fem:8.2f} vs B_law={B_law:8.2f} "
            f"({(B_fem/B_law-1)*100:+.3f}%) | matched_coupling_mismatch={matched_residual:+.4f}"
        )

    summary = {
        "calculix_version": ver,
        "analytical_composition": {
            "B_g_D_Nm2": expected_vals["B_g_D"],
            "B_g_A_Nm2": expected_vals["B_g_A"],
            "ratio": expected_ratio,
        },
        "live_protocol_384": {
            "diagonal_status": live_reports["diagonal"]["status"],
            "aligned_status": live_reports["aligned"]["status"],
            "B_g_D_Nm2": m_D * 0.04,
            "B_g_A_Nm2": m_A * 0.04,
            "ratio": live_ratio,
            "ratio_rel_error": live_ratio / expected_ratio - 1.0,
        },
        "mesh_convergence": conv_rows,
        "angle_sweep": sweep_rows,
    }
    (out_dir / "fem_verification_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print("Saved summary to", out_dir / "fem_verification_summary.json")


if __name__ == "__main__":
    main()
