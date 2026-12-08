"""Fresh independent decks through upstream's deck checker, solver and readout parser."""

from pathlib import Path
import argparse
import json
import os
import shutil
import tempfile
from formalgen import testing, library
from bending import deck

ROOT = Path(__file__).resolve().parents[2]
UPSTREAM = Path(os.environ.get("FORMALGEN_UPSTREAM", ROOT / ".work/upstream"))
CASE = UPSTREAM / "examples/sunflower_bamboo"


def run(output, executable):
    case = library.read_case(CASE)
    observed = {}
    for state, protocol in case["live"]["cases"].items():
        meshes = protocol["meshes"]
        # The first two levels are exactly live.json. The next two test discretization error
        # at fixed material and BCs, regardless of agreement with the analytical candidate.
        meshes = meshes + [
            dict(element="C3D20R", elements=t * r * z, circumferential=t, radial=r, axial=z)
            for t, r, z in [(16, 8, 12), (24, 12, 16)]
        ]
        rows = []
        for mesh in meshes:
            (ROOT / ".work").mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=ROOT / ".work") as work:
                path = Path(work) / "solve"
                row = testing.solve(deck(protocol, mesh), protocol, mesh, path, executable, 240)
                folder = output / state / str(mesh["elements"])
                folder.mkdir(parents=True, exist_ok=True)
                for name in ("model.inp", "model.dat", "solver.log"):
                    if (path / name).exists():
                        shutil.copyfile(path / name, folder / name)
                (folder / "result.json").write_text(json.dumps(row, indent=2) + "\n")
                print(
                    state,
                    mesh["elements"],
                    row["status"],
                    row.get("values", row["errors"]),
                    flush=True,
                )
                if "values" not in row:
                    raise RuntimeError(row)
                rows.append(row)
        observed[state] = rows
    (output / "meshes.json").write_text(json.dumps(observed, indent=2) + "\n")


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
    run(args.output, args.ccx)
