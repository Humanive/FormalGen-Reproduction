"""Draw the mesh check from the saved solver reactions and both model predictions."""

import json
from pathlib import Path
import sys
import matplotlib.pyplot as plt


def draw(folder, target):
    mesh = json.loads((folder / "fea/meshes.json").read_text())
    expected = {
        law: json.loads((folder / (law + "-expected.json")).read_text())
        for law in ("free", "bonded")
    }
    scale = json.loads((folder / "plan.json").read_text())["scale_to_N_m2"]
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.5), layout="constrained", sharex=True)
    for ax, state, label in zip(
        axes, ["diagonal", "aligned"], ["Diagonal · 53.13°", "Aligned · 0°"]
    ):
        rows = mesh[state]
        n = [r["mesh"]["elements"] for r in rows]
        b = [scale * r["values"]["reaction_moment_Nmm"] for r in rows]
        ax.plot(n, b, "o-", c="#12585e", label="Fresh FE")
        ax.axhline(expected["bonded"][state], color="#325a9a", lw=2, label="Bonded law")
        ax.axhline(expected["free"][state], color="#ba6334", ls="--", label="Free-layer law")
        ax.set_xscale("log")
        ax.set_xticks(n, labels=[str(x) for x in n])
        ax.minorticks_off()
        ax.set_title(label, loc="left")
        ax.set_xlabel("C3D20R elements")
        ax.grid(axis="y", alpha=0.2)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Flexural rigidity (N m²)")
    axes[0].legend(frameon=False, fontsize=9)
    fig.savefig(target, dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    draw(Path(sys.argv[1]), Path(sys.argv[2]))
