"""Challenge upstream's actual generator on a two-map sliding-tendon reduction."""

from copy import deepcopy
import json
from pathlib import Path
import sys
from formalgen import discovery, verification


def run(output):
    # Positive one-sided bend, unit transmission. Angle is dimensionless; offset/stroke are m.
    objects = [
        {"name": "snapshot", "fields": {"theta": "1"}, "conditions": ["theta >= 0"]},
        {"name": "differential", "fields": {"dq": "m"}, "conditions": ["dq >= 0"]},
        {"name": "travel", "fields": {"x": "m"}, "conditions": ["x >= 0"]},
    ]
    params = {"a": {"unit": "m", "sign": "positive"}}
    maps = [
        {
            "name": "slide",
            "src": "snapshot",
            "dst": "differential",
            "assignments": {"dq": "2*a*theta"},
        },
        {"name": "transmit", "src": "differential", "dst": "travel", "assignments": {"x": "dq"}},
    ]
    original = dict(
        objects=objects, maps=maps, params=params, conditions=[], path=["slide", "transmit"]
    )
    frozen = dict(
        objects=objects,
        params=params,
        conditions=[],
        src="snapshot",
        dst="travel",
        outputs={"x": "2*a*theta"},
    )
    rows = []
    for label in ["valid", "wrong_dimension", "negative_travel", "wrong_gain", "disconnected"]:
        model = deepcopy(original)
        if label == "wrong_dimension":
            model["maps"][0]["assignments"]["dq"] = "2*theta"
        if label == "negative_travel":
            model["maps"][1]["assignments"]["x"] = "-dq"
        if label == "wrong_gain":
            # Ask the official edit checker which laws this replacement retained.
            parent = {
                "manifest": {"id": "tendon", "representation": "static_maps"},
                "records": {"candidate": original},
            }
            edit = {
                "parent": "tendon",
                "substitute": ["transmit"],
                "changes": {k: [] for k in ("objects", "maps", "params", "conditions")},
            }
            arrow = model["maps"][1] | {"assignments": {"x": "2*dq"}}
            model = discovery.apply_edit(parent, edit, [arrow], [], {}, [])
            receipt = discovery.check_diagram_edit(parent, model, edit)
            assert receipt["retained_maps"] == ["slide"]
            (output / "substitution.json").write_text(json.dumps(receipt, indent=2) + "\n")
        if label == "disconnected":
            model["path"] = ["transmit", "slide"]
        proof = verification.verify(
            model, frozen | {"path": model["path"]}, {}, "static_maps", output / label
        )
        if label == "valid":
            verification.accepted(proof, model, frozen | {"path": model["path"]}, {})
        cert = proof.get("certificate", {})
        # A type-level path failure is an emitter error. Other defects actually reach Lean.
        expected = {"valid": "passed", "disconnected": "blocked"}.get(label, "failed")
        assert proof["status"] == expected, (label, proof["errors"])
        if expected == "failed":
            assert cert["returncode"] != 0
        if label == "disconnected":
            assert "Disconnected path" in str(proof["errors"])
        rows.append(
            dict(
                case=label,
                status=expected,
                kernel_returncode=cert.get("returncode"),
                unproved=cert.get("unproved_theorems", []),
            )
        )
    (output / "summary.json").write_text(json.dumps(rows, indent=2) + "\n")
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
