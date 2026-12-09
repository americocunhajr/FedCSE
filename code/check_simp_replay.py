#!/usr/bin/env python3
"""
check_simp_replay.py
====================

Replay the illustrative 40 x 40 SIMP cantilever of Figure 3a (TOP panel) and
compare it with the stored density states (manuscript/figure_scripts/
simp40x40_states.npz) and the recorded compliance history
(manuscript/results/simp_reproduction.json).  The run is deterministic; small
differences can come from other numpy/scipy versions, so the comparison uses
tolerances and reports the actual differences.  Nothing stored is overwritten.

This replays an illustrative computation; it is not the TOP generator or a
deposited TOP run.

Output: outputs/simp_replay.json

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : December 2026
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
MAN = ROOT.parent / "manuscript"
TOL_DENSITY, TOL_COMPLIANCE = 1e-6, 1e-8


def main():
    spec = importlib.util.spec_from_file_location("simp", MAN / "figure_scripts/simp.py")
    simp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(simp)
    rec = json.loads((MAN / "results/simp_reproduction.json").read_text())
    p = rec["parameters"]
    states, log = simp.optimize(nelx=p["nelx"], nely=p["nely"], iters=p["iterations"], return_log=True)
    stored = np.load(MAN / "figure_scripts/simp40x40_states.npz")
    dens = {k: float(np.max(np.abs(states[int(k[4:])] - stored[k]))) for k in stored.files}
    comp = [abs(a["complianceBeforeUpdate"] - b["complianceBeforeUpdate"]) / abs(b["complianceBeforeUpdate"])
            for a, b in zip(log, rec["history"])]
    ok = max(dens.values()) <= TOL_DENSITY and max(comp) <= TOL_COMPLIANCE and len(log) == len(rec["history"])
    out = {"scope": rec["scope"], "maxAbsDensityDifference": dens, "maxRelativeComplianceDifference": max(comp),
           "finalCompliance": log[-1]["complianceBeforeUpdate"], "tolerances": {"density": TOL_DENSITY,
                                                                                 "compliance": TOL_COMPLIANCE},
           "passed": ok}
    (ROOT / "outputs").mkdir(exist_ok=True)
    (ROOT / "outputs/simp_replay.json").write_text(json.dumps(out, indent=1))
    print(f"SIMP replay: max density difference {max(dens.values()):.1e}, max relative compliance difference "
          f"{max(comp):.1e}; passed: {ok}")
    if not ok:
        sys.exit("SIMP replay differs from the stored run beyond tolerance")


if __name__ == "__main__":
    main()
