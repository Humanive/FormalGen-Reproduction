"""Two prespecified constitutive hypotheses, fixed solver, and proof-gated reuse."""

import argparse
from fractions import Fraction
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess

from formalgen import composition, library, testing
from solve import CASE, ROOT, UPSTREAM, run as solve
from snapshot import study as snapshot_study

STATES = ("diagonal", "aligned")
MODULE = ROOT / "lean/Endpoint.lean"


def save(file, data):
    file.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def check(folder, name, code, expected_error=None):
    file = folder / (name + ".lean")
    file.write_text(MODULE.read_text() + "\nopen Endpoint\n" + code + "\n")
    cmd = ["lake", "env", "lean", str(file.resolve())]
    proc = subprocess.run(cmd, cwd=UPSTREAM / "lean", capture_output=True, text=True)
    text = proc.stdout + proc.stderr
    (folder / (name + ".log")).write_text(text)
    if expected_error:
        assert proc.returncode != 0 and expected_error in text, text
    else:
        assert proc.returncode == 0 and "sorry" not in text, text
    return text


def predict(folder, law):
    assert law in ("free", "bonded")
    proofs = ["matched", "preserves", "reference", "ordering"]
    queries = [f"#print axioms Endpoint.{p}" for p in proofs]
    queries += [f"#eval toString (chain .{law} .{s}).value" for s in STATES]
    log = check(folder, law, "\n".join(queries))
    for p in proofs:
        ax = re.search(rf"'Endpoint\.{p}' depends on axioms: \[([^\]]*)\]", log)
        assert ax and set(ax[1].split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}
    values = re.findall(r'^"([\d/]+)"$', log, re.M)
    assert len(values) == 2
    return {s: math.pi * float(Fraction(x)) for s, x in zip(STATES, values)}


def negative_controls(folder):
    cases = {
        "wrong_interface": ("#check wall .free (fun (_ : ℚ) => State.aligned)", "type mismatch"),
        "wrong_unit": ("example (q : Quantity .rad) : Quantity .gpa := q", "type mismatch"),
        "outside_domain": ("example : OuterWall := ⟨⟨0⟩, by norm_num⟩", "unsolved goals"),
        "false_reference": (
            "example : (chain .free .diagonal).value = (chain .bonded .diagonal).value := by norm_num [chain, sectionOverPi, wall, layer, cosine, sine, q11, q12, q22, nu, shear]",
            "unsolved goals",
        ),
    }
    for name, (code, diagnostic) in cases.items():
        check(folder, name, code, diagnostic)


def run(output, ccx):
    output.mkdir(parents=True, exist_ok=False)
    case = library.read_case(CASE)
    model, point, protocol = (case[k] for k in ("candidate", "point", "test"))
    # Predictions and deformations use the same two prescribed orientations in every round.
    plan = {
        "rtol": protocol["rtol"],
        "mesh_rtol": protocol["mesh_rtol"],
        "states": STATES,
        "meshes": [64, 384, 1536, 4608],
        "scale_to_N_m2": protocol["scale"],
        "models_in_order": ["free", "bonded"],
        "seed": None,
        "accepted_candidate": composition.digest(model),
        "sha256_live_protocol": composition.digest(case["live"]),
        "solver_sha256": sha256(Path(ccx).read_bytes()).hexdigest(),
    }
    save(output / "plan.json", plan)
    save(output / "snapshot.json", snapshot_study(case))
    trace = []
    for n, name in enumerate(model["path"], 1):
        y = composition.evaluate_path(
            model | {"path": model["path"][:n]}, point["parameters"], point["inputs"]
        )
        trace.append({"map": name, "outputs": y})
    save(output / "upstream-path.json", trace)
    reference = composition.evaluate_reference(
        case["reference"], point["parameters"], point["inputs"]
    )
    assert y.keys() == reference.keys() and all(
        math.isclose(y[k], v, abs_tol=1e-10, rel_tol=1e-10) for k, v in reference.items()
    )
    save(output / "archive.json", testing.replay(model, point, protocol, CASE))
    negative_controls(output)
    law = "free"
    while True:
        predicted = predict(output, law)
        save(output / (law + "-expected.json"), predicted)
        if law == "free":
            solve(output / "fea", ccx)
        results = json.loads((output / "fea/meshes.json").read_text())
        actual, changes = {}, {}
        for s, runs in results.items():
            assert [r["mesh"]["elements"] for r in runs] == plan["meshes"]
            B = [r["values"]["reaction_moment_Nmm"] * plan["scale_to_N_m2"] for r in runs]
            assert all(r["checks"]["applied_rotation_rad"] for r in runs)
            actual[s], changes[s] = B[-1], [b / a - 1 for a, b in zip(B, B[1:])]
        assert all(
            abs(v[-1]) < plan["mesh_rtol"] for v in changes.values()
        ), "mesh refinement unresolved"
        pred = dict(predicted, ratio=predicted["aligned"] / predicted["diagonal"])
        obs = dict(actual, ratio=actual["aligned"] / actual["diagonal"])
        errors = {k: obs[k] / p - 1 for k, p in pred.items()}
        passed = all(abs(e) < plan["rtol"] for e in errors.values())
        feedback = dict(
            law=law,
            predicted=pred,
            observed=obs,
            errors=errors,
            mesh_changes=changes,
            decision="register" if passed else "reject",
            physical_validation=False,
        )
        if (
            not passed
            and law == "free"
            and abs(errors["diagonal"]) >= plan["rtol"]
            and abs(errors["aligned"]) < plan["rtol"]
        ):
            feedback.update(
                next="bonded",
                reason="Aligned control agrees. Diagonal free-ply compliance neglects the compatible strains of alternating bonded layers in the solver.",
            )
        save(output / (law + "-feedback.json"), feedback)
        print(law, feedback["decision"], errors, flush=True)
        if passed:
            # Keep the accepted executable definition and re-evaluate from the recorded law.
            source = output / (law + ".lean")
            entry = dict(
                law=law,
                source=source.name,
                sha256=sha256(source.read_bytes()).hexdigest(),
                input_type="Endpoint.State",
                output_unit="N m² after multiplication by π",
                scope="Fixed geometry/material point, pure bending, prescribed orientations",
                comparison=law + "-feedback.json",
                parent_model_sha256=composition.digest(model),
            )
            save(output / "registry.json", [entry])
            break
        if "next" not in feedback:
            raise RuntimeError(feedback)
        law = feedback["next"]
    (reused,) = json.loads((output / "registry.json").read_text())
    source = output / reused["source"]
    assert sha256(source.read_bytes()).hexdigest() == reused["sha256"]
    proc = subprocess.run(
        ["lake", "env", "lean", str(source.resolve())],
        cwd=UPSTREAM / "lean",
        check=True,
        capture_output=True,
        text=True,
    )
    assert proc.stdout == (output / (reused["law"] + ".log")).read_text()
    assert reused["law"] == "bonded" and all(
        math.isclose(predicted[s], y[k], rel_tol=1e-10) for s, k in zip(STATES, ["B_g_D", "B_g_A"])
    )
    (output / "reuse.log").write_text(proc.stdout)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    default_ccx = (
        os.environ.get("CCX")
        or shutil.which("ccx")
        or str(ROOT / ".work/CalculiX/ccx_2.23/src/ccx_2.23")
    )
    parser.add_argument("--ccx", default=default_ccx)
    args = parser.parse_args()
    run(args.output.resolve(), args.ccx)
