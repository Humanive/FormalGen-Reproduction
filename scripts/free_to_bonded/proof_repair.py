"""Inject a bad proof of a true tendon claim; repair through the upstream interface."""

import json
from pathlib import Path
import sys
from formalgen import verification


def run(folder):
    inputs = json.loads((folder / "valid/inputs.json").read_text())
    model, reference = inputs["candidate"], inputs["reference"]
    claim = "LeanStaticComposition.family_commutes"
    bad = verification.verify(
        model,
        reference,
        {},
        "static_maps",
        folder / "proof_error",
        proofs={"helpers": [], "proofs": {claim: "exact False.elim"}},
    )
    assert bad["status"] == "failed" and bad["certificate"]["unproved_theorems"] == [claim]
    body = """apply NatTrans.ext
funext p x
apply Subtype.ext
change (candidate_family.app ⟨p.as⟩ x).val = FrozenReference p.as.val x.val
rw [← candidate_equals_reference p.as.val x.val p.as.property x.property]
exact candidate_family_value p.as x"""
    (folder / "proof_repaired").mkdir(exist_ok=True)
    good = verification.repair_proof(
        model,
        reference,
        {},
        bad,
        {"helpers": [], "proofs": {claim: body}},
        folder / "proof_repaired",
    )
    verification.accepted(good, model, reference, {})
    result = {
        k: good[k] for k in ["status", "candidate_sha256", "reference_sha256", "proof_repair"]
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
