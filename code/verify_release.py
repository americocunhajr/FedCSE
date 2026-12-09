#!/usr/bin/env python3
"""
verify_release.py
=================

Run the verification pipeline of the supplement and write a machine-readable
report.  This file holds the single authoritative list of steps; run_checks.sh
calls it in full mode.

Modes
-----
  --mode reviewer   For the public supplement.  Steps whose inputs are
                    third-party files not redistributed (the W-H measurement
                    file) are skipped with that reason; their committed
                    outputs are checked against RELEASE_MANIFEST.json when it
                    is present.  Steps that need the paper source are skipped.
  --mode full       For the author workspace.  Every step must run and pass.

Exit status is nonzero if any step fails, if a required step is skipped in
full mode, or if a guarded file has changed.

Report: outputs/release_verification.json

Usage
-----
  python3 verify_release.py --mode reviewer
  python3 verify_release.py --mode full

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : December 2026
"""

import argparse
import hashlib
import importlib.metadata as md
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable

# Files that must not change between revisions (stated in the release notes).
GUARDED = {"step01_wh_trained_model.py": "34f60c6909e4f64af4fa73cc9d2fe5b3471b6504dbd6affac0a7671346e7debf"}

WH_DATA = "data/loader_cache"

# What each step does: regenerates numerical results from inputs, or verifies
# archived artifacts or the text against them.
KIND = {"wh-model-replay": "regenerate", "wh-lineage-graph": "verify-archived", "burgers-lineage": "regenerate",
        "evidence-axes": "regenerate", "governance-and-migration": "regenerate", "canonical-relations": "regenerate",
        "frozen-queries": "regenerate", "three-valued-queries": "regenerate", "optimade-backend": "verify-translation",
        "federation-two-providers": "regenerate", "federation-three-providers-http": "regenerate",
        "rocrate-export": "regenerate-and-verify", "retau-partial-overlap": "regenerate",
        "top-simp-replay": "regenerate-and-compare", "readiness-from-records": "regenerate", "figures": "regenerate",
        "tables-and-protocol": "regenerate", "schema-conformance-tests": "verify-records-and-tests",
        "supplement-listings": "regenerate", "manuscript-numbers": "verify-text-or-published-numbers"}

# (name, command, inputs that may be withheld or absent, outputs checked when skipped)
STEPS = [
    ("wh-model-replay", ["verify_step01.py"], [WH_DATA],
     ["outputs/step01/metrics.json", "outputs/step01/replay_checks.json"]),
    ("wh-lineage-graph", ["check_wh_graph.py"], [WH_DATA], ["outputs/step01/graph_checks.json"]),
    ("burgers-lineage", ["surrogate_lineage.py"], [], []),
    ("evidence-axes", ["step04_evidence_axes.py", "--plot", "--out", "outputs/step04"], [], []),
    ("governance-and-migration", ["prepare_revision_evidence.py"], [], []),
    ("canonical-relations", ["step05_canonical_relations.py", "--records", "outputs/step04/migrated_records",
                             "--export-prov", "--out", "outputs/step05"], [], []),
    ("frozen-queries", ["prepare_frozen_queries.py"], [], []),
    ("three-valued-queries", ["step06_three_valued_query.py", "--records", "outputs/step06/candidate_records",
                              "--queries", "outputs/step06/frozen_queries.json", "--out", "outputs/step06"], [], []),
    ("optimade-backend", ["check_optimade_backend.py"], [], []),
    ("federation-two-providers", ["federation_check.py"], [], []),
    ("federation-three-providers-http", ["federation_lineage.py"], [], []),
    ("rocrate-export", ["export_rocrate.py"], [], []),
    ("retau-partial-overlap", ["step07_retau_partial_overlap.py", "--retau-file",
                               "../manuscript/audit/sources/jhtdb_re_tau.txt", "--out", "outputs/step07"], [], []),
    ("top-simp-replay", ["check_simp_replay.py"], [], []),
    ("readiness-from-records", ["readiness_from_records.py"], [], []),
    ("figures", ["figures.py"], [], []),
    ("tables-and-protocol", ["tables.py"], [], []),
    ("schema-conformance-tests", ["validate_records.py"], [], []),
    ("supplement-listings", ["appendix_listings.py"], [], []),
    ("manuscript-numbers", ["check_manuscript.py"], [], []),
]


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def present(rel):
    p = ROOT / rel
    return p.is_file() or (p.is_dir() and any(p.iterdir()))


def manifest_hashes():
    for cand in (ROOT.parent / "RELEASE_MANIFEST.json", ROOT / "RELEASE_MANIFEST.json"):
        if cand.is_file():
            data = json.loads(cand.read_text())
            return {f["path"]: f["sha256"] for f in data["files"]}, cand.name
    return None, None


def environment(lock):
    pins = {}
    if lock.is_file():
        for line in lock.read_text().splitlines():
            line = line.split("#")[0].strip()
            if "==" in line:
                name, ver = line.split("==", 1)
                pins[name.strip().lower()] = ver.strip()
    mismatches = []
    for name, ver in pins.items():
        try:
            got = md.version(name)
        except md.PackageNotFoundError:
            got = None
        if got != ver:
            mismatches.append({"package": name, "locked": ver, "installed": got})
    return {"python": platform.python_version(), "platform": platform.platform(),
            "lockfile": lock.name if lock.is_file() else None, "pinned": len(pins),
            "mismatches": mismatches}


def run(mode, only=None):
    hashes, manifest_name = manifest_hashes()
    report = {"mode": mode, "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "steps": []}
    failed = False
    for name, cmd, needs, outputs in STEPS:
        if only and name not in only:
            continue
        missing = [n for n in needs if not present(n)]
        entry = {"step": name, "kind": KIND.get(name, "regenerate"), "command": " ".join(["python3"] + cmd)}
        if missing:
            entry["status"] = "skipped"
            entry["reason"] = ("input not redistributed or not present: " + ", ".join(missing))
            checked = []
            for o in outputs:
                rel = f"code/{o}"
                ok = (ROOT / o).is_file() and (hashes is None or hashes.get(rel) in (None, sha256(ROOT / o)))
                checked.append({"output": o, "present": (ROOT / o).is_file(),
                                "matchesManifest": None if hashes is None else hashes.get(rel) == sha256(ROOT / o)
                                if (ROOT / o).is_file() else False})
                failed |= not ok
            entry["committedOutputs"] = checked
            if mode == "full":
                entry["status"] = "fail"
                failed = True
            report["steps"].append(entry)
            print(f"[{entry['status']:7s}] {name}: {entry['reason']}")
            continue
        t0 = time.time()
        proc = subprocess.run([PY, *cmd], cwd=ROOT, capture_output=True, text=True)
        entry.update({"status": "pass" if proc.returncode == 0 else "fail", "returncode": proc.returncode,
                      "seconds": round(time.time() - t0, 1),
                      "stdoutTail": proc.stdout.strip().splitlines()[-3:],
                      "stderrTail": proc.stderr.strip().splitlines()[-5:] if proc.returncode else []})
        failed |= proc.returncode != 0
        report["steps"].append(entry)
        print(f"[{entry['status']:7s}] {name} ({entry['seconds']} s)")
    guarded = [{"file": f, "expected": h, "actual": sha256(ROOT / f), "ok": sha256(ROOT / f) == h}
               for f, h in GUARDED.items()]
    failed |= not all(g["ok"] for g in guarded)
    env = environment(ROOT / "requirements.lock")
    if mode == "full" and env["mismatches"]:
        failed = True
    report.update({"guardedFiles": guarded, "environment": env, "manifest": manifest_name,
                   "finished": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                   "counts": {s: sum(e["status"] == s for e in report["steps"]) for s in ("pass", "fail", "skipped")},
                   "passed": not failed})
    (ROOT / "outputs").mkdir(exist_ok=True)
    (ROOT / "outputs/release_verification.json").write_text(json.dumps(report, indent=1))
    print(f"{mode} verification: {report['counts']}; guarded files unchanged: "
          f"{all(g['ok'] for g in guarded)}; lockfile mismatches: {len(env['mismatches'])}; passed: {not failed}")
    return 0 if not failed else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mode", choices=("reviewer", "full"), required=True)
    ap.add_argument("--only", nargs="*", help="run only the named steps")
    args = ap.parse_args()
    sys.exit(run(args.mode, args.only))


if __name__ == "__main__":
    main()
