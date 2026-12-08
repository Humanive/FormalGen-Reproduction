#!/usr/bin/env python3
"""Reproduce Supplementary Methods Section 4.3 ("Effect of changing one law") on sunflower_bamboo.

For each of the 11 maps in examples/sunflower_bamboo/candidate.json:
  - Multiply every non-identity (computed) assignment in that map by (101/100),
  - Regenerate the Lean certificate and compile it with the original proofs.json,
  - Record which theorems fail (specifically whether preserves_map_<i> fails while
    other preserves_map_<j> (j != i) continue to pass, and whether candidate_equals_reference fails).
"""
from __future__ import annotations

from copy import deepcopy
import json
import os
from pathlib import Path
import sys
import time

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = Path(os.environ.get("FORMALGEN_UPSTREAM", PROJECT_ROOT / ".work/upstream"))
sys.path.insert(0, str(REPO_ROOT))
from formalgen import library, verification


def main() -> None:
    out_root = Path(os.environ.get("FORMALGEN_OUT", PROJECT_ROOT / ".work/runs/section43_perturbation"))
    out_root.mkdir(parents=True, exist_ok=True)
    case = library.read_case(REPO_ROOT / "examples/sunflower_bamboo")
    base_candidate = case["candidate"]
    reference = case["reference"]
    proofs = case["proofs"]

    rows = []
    t0 = time.perf_counter()
    for idx, m in enumerate(base_candidate["maps"]):
        cand = deepcopy(base_candidate)
        target_map = cand["maps"][idx]
        changed_fields = []
        for field, expr in list(target_map["assignments"].items()):
            if str(expr).strip() != field:
                target_map["assignments"][field] = f"(101/100)*({expr})"
                changed_fields.append(field)

        run_dir = out_root / f"map_{idx:02d}_{m['name']}"
        t_start = time.perf_counter()
        res = verification.verify(
            cand, reference, {}, "static_maps", run_dir, proofs=proofs
        )
        elapsed = time.perf_counter() - t_start
        cert = res.get("certificate", {})
        unproved = cert.get("unproved_theorems", [])
        expected_preserves = f"LeanStaticComposition.preserves_map_{idx}"
        other_preserves_failed = [
            th
            for th in unproved
            if th.startswith("LeanStaticComposition.preserves_map_")
            and th != expected_preserves
        ]
        row = {
            "map_index": idx,
            "map_name": m["name"],
            "changed_fields_count": len(changed_fields),
            "status": res["status"],
            "target_preserves_failed": expected_preserves in unproved,
            "other_preserves_failed": other_preserves_failed,
            "candidate_equals_reference_failed": "LeanStaticComposition.candidate_equals_reference" in unproved,
            "unproved_theorems_count": len(unproved),
            "unproved_theorems": unproved,
            "wall_s": round(elapsed, 2),
        }
        rows.append(row)
        print(
            f"[map {idx:2d}] {m['name']:28s} | status={res['status']:6s} | "
            f"target_preserves_failed={row['target_preserves_failed']} | "
            f"other_preserves_failed={len(other_preserves_failed)} | "
            f"unproved={len(unproved)} ({elapsed:.1f}s)",
            flush=True,
        )

    summary = {
        "total_maps": len(rows),
        "rejected_by_lean": sum(r["status"] != "passed" for r in rows),
        "target_preserves_failed_count": sum(r["target_preserves_failed"] for r in rows),
        "cross_map_preserves_failures": sum(len(r["other_preserves_failed"]) for r in rows),
        "total_wall_s": round(time.perf_counter() - t0, 2),
        "rows": rows,
    }
    (out_root / "perturbation_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
