#!/usr/bin/env python3
"""
step04_evidence_axes.py
=======================

Purpose
-------
#5  The v0.6 execution-evidence scale is presented as ordinal, but it mixes
    two independent questions:

        (a) RUN IDENTITY     -- can the specific run be identified?
        (b) REPRODUCIBILITY  -- can the result be produced again?

    A run can be identified yet impossible to reproduce (JHTDB), or
    reproducible in method while the deposited run is unidentified (TOP).
    No single ladder orders these two cases.  Profile v0.7 records the two
    axes separately.

What the script does
--------------------
1. CLASSIFY from facts.  The curator answers yes/no questions (does a run
   PID resolve? is the code public? ...).  Explicit rules turn the answers
   into the two axes, so two curators with the same facts get the same
   grades.  The rules are printed, so they can go into the manuscript.
2. MIGRATE v0.6 records.  Old labels map to the new axes; where the old
   label does not determine an axis, the value is "not-assessed" and the
   record is flagged for review (no information is invented).
3. SHOW the counterexample with the four demonstrators on a 3x3 grid
   (optional figure for the manuscript or supplement).

Usage
-----
  python step04_evidence_axes.py                       # demonstrators, built-in facts
  python step04_evidence_axes.py --facts my_facts.json # your own audited facts
  python step04_evidence_axes.py --migrate old_records/ --out outputs/step04
  python step04_evidence_axes.py --plot

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : October 2026
"""

import argparse
import json
from pathlib import Path

from fcaprofile import records as R
from fcaprofile import vocabulary as V

# ======================================================================
# 1. Classification rules (facts -> two axes)
# ======================================================================
RULES_TEXT = """\
Run identity
  resolvable  if a persistent identifier of the run resolves
  asserted    else if a publication or file names the run
  none        otherwise
Reproducibility (simulation)
  replayable       if inputs, code, environment and seeds (or determinism) are available
  reconstructable  else if public code or a sufficient method description exists
  none             otherwise
Reproducibility (experiment)
  repeatable  if setup, calibration, excitation and per-trial configuration are documented
  described   else if setup or excitation is documented
  none        otherwise"""


def classify(facts):
    """Apply the rules above to one dict of yes/no facts."""
    if facts.get("run_pid_resolves"):
        identity = "resolvable"
    elif facts.get("run_named_in_source"):
        identity = "asserted"
    else:
        identity = "none"

    if facts["kind"] == "simulation":
        if all(facts.get(k) for k in ("inputs_available", "code_available",
                                      "environment_available")) and \
                (facts.get("seeds_available") or facts.get("deterministic")):
            repro = "replayable"
        elif facts.get("code_available") or facts.get("method_sufficient"):
            repro = "reconstructable"
        else:
            repro = "none"
    else:
        if all(facts.get(k) for k in ("setup_documented", "calibration_available",
                                      "excitation_documented", "trial_config_available")):
            repro = "repeatable"
        elif facts.get("setup_documented") or facts.get("excitation_documented"):
            repro = "described"
        else:
            repro = "none"
    return identity, repro


# Facts for the demonstrators, taken from the audit reported in the
# manuscript (Section 4.1).  Edit them if your audit says otherwise.
DEMONSTRATOR_FACTS = {
    "JHTDB channel DNS": {
        "kind": "simulation", "origin": "simulation",
        "run_pid_resolves": False, "run_named_in_source": True,     # Graham et al. (2016)
        "inputs_available": False, "code_available": False,
        "environment_available": False, "method_sufficient": False,
        "source": "Source audit: run identity unresolved; no public code/environment"},
    "TOP generation": {
        "kind": "simulation", "origin": "simulation",
        "run_pid_resolves": False, "run_named_in_source": False,
        "inputs_available": False, "code_available": True,
        "environment_available": False, "seeds_available": False,
        "source": "Source audit: generation code public; seeds and dependencies missing"},
    "BistableX trial": {
        "kind": "experiment", "origin": "experiment",
        "run_pid_resolves": False, "run_named_in_source": True,     # trial folder path
        "setup_documented": True, "calibration_available": False,
        "excitation_documented": True, "trial_config_available": True,
        "source": "Source audit: setup described; trial-specific calibration unresolved"},
    "W-H published LTI baseline": {
        "kind": "simulation", "origin": "experiment",
        "run_pid_resolves": False, "run_named_in_source": True,     # Table 6 of the paper
        "inputs_available": True, "code_available": True,
        "environment_available": False, "deterministic": True,      # proprietary toolbox
        "source": "Source audit: public MATLAB code; toolbox unavailable"},
    "W-H open LTI run (step01)": {
        "kind": "simulation", "origin": "experiment",
        "run_pid_resolves": False, "run_named_in_source": True,     # resolvable once DOI minted
        "inputs_available": True, "code_available": True,
        "environment_available": True, "deterministic": True,
        "source": "step01: script, environment snapshot and data checksum"},
}

# ======================================================================
# 2. Migration of v0.6 single-scale labels
# ======================================================================
V06_TO_V07 = {
    # old label                   (run identity,  reproducibility,   needs review?)
    "execution-replayable":      ("not-assessed", "replayable",      True),
    "execution-identified":      ("asserted",     "not-assessed",    True),
    "procedure-reconstructable": ("not-assessed", "reconstructable", True),
    "acquisition-identified":    ("asserted",     "not-assessed",    True),
    "protocol-repeatable":       ("not-assessed", "repeatable",      True),
    "protocol-described":        ("not-assessed", "described",       True),
    "no-evidence":               ("none",         "none",            False),
    "neither":                   ("none",         "none",            False),
}
EXPERIMENT_LABELS = {"acquisition-identified", "protocol-repeatable", "protocol-described"}


def migrate_record(rec):
    """Replace 'eng:executionEvidence' (v0.6) by the two-axis 'eng:evidence'."""
    old = rec.pop("eng:executionEvidence", None)
    if old is None:
        return rec, None
    if isinstance(old, dict):
        old = old.get("eng:status")
    identity, repro, review = V06_TO_V07.get(old, ("not-assessed", "not-assessed", True))
    kind = "experiment" if old in EXPERIMENT_LABELS else "simulation"
    rec["eng:evidence"] = {"eng:kind": kind, "eng:runIdentity": identity,
                           "eng:reproducibility": repro, "eng:migratedFrom": old}
    if review:
        rec["eng:needsReview"] = (f"v0.6 label '{old}' does not determine both axes; "
                                  "assess the 'not-assessed' axis from the source")
    rec["eng:profileVersion"] = V.PROFILE_VERSION
    return rec, review


# ======================================================================
# 3. Optional figure: the 3 x 3 evidence grid
# ======================================================================
def plot_grid(results, out_stem):
    from fcaprofile import style
    fig = style.figure_mm(style.WIDTH_SINGLE_MM, 62)
    ax = fig.add_axes([0.30, 0.20, 0.66, 0.70])
    xs = {"none": 0, "asserted": 1, "resolvable": 2}
    ys = {"none": 0, "reconstructable": 1, "described": 1, "replayable": 2, "repeatable": 2}
    for v in (0.5, 1.5):
        ax.axvline(v, color=style.GRID, lw=0.5)
        ax.axhline(v, color=style.GRID, lw=0.5)
    occupied = {}
    for name, r in results.items():
        x, y = xs[r["run_identity"]], ys[r["reproducibility"]]
        k = occupied.get((x, y), 0)
        occupied[(x, y)] = k + 1
        yy = y + 0.28 - 0.22 * k
        ax.plot(x - 0.38, yy, "s", ms=4, mfc=style.ORIGIN_COLOR[r["origin"]],
                mec=style.INK, mew=0.4)
        short={'JHTDB channel DNS':'JHTDB','TOP generation':'TOP','BistableX trial':'BistableX','W-H published LTI baseline':'W–H published','W-H open LTI run (step01)':'W–H open'}
        ax.text(x - 0.30, yy, short.get(name,name), va="center", fontsize=5.2)
    ax.set_xlim(-0.5, 2.5)
    ax.set_ylim(-0.5, 2.5)
    ax.set_xticks([0, 1, 2], ["none", "asserted", "resolvable"])
    ax.set_yticks([0, 1, 2], ["none", "reconstructable /\ndescribed", "replayable /\nrepeatable"])
    ax.set_xlabel("Run identity")
    ax.set_ylabel("Reproducibility")
    ax.spines[["top", "right"]].set_visible(True)
    # Legend: origin of the DATA behind each case (colour never stands alone:
    # every marker also carries a text label)
    from matplotlib.lines import Line2D
    used = sorted({r["origin"] for r in results.values()})
    handles = [Line2D([], [], marker="s", ls="", ms=4, mfc=style.ORIGIN_COLOR[o],
                      mec=style.INK, mew=0.4, label=f"{o} data") for o in used]
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.0, 1.0),
              ncol=len(handles), handletextpad=0.3, columnspacing=1.0)
    return style.save(fig, out_stem)


# ======================================================================
# 4. Main
# ======================================================================
def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--facts", help="JSON {name: facts} replacing the built-in demonstrators")
    ap.add_argument("--migrate", help="folder of v0.6 *.jsonld records to migrate")
    ap.add_argument("--plot", action="store_true")
    ap.add_argument("--out", default="outputs/step04")
    args = ap.parse_args()
    out = Path(args.out)

    facts = (json.loads(Path(args.facts).read_text()) if args.facts else DEMONSTRATOR_FACTS)
    print(RULES_TEXT, "\n")
    results = {}
    for name, f in facts.items():
        identity, repro = classify(f)
        results[name] = {"run_identity": identity, "reproducibility": repro,
                         "kind": f["kind"], "origin": f.get("origin", f["kind"]),
                         "source": f.get("source", "")}
        print(f"{name:28s} identity = {identity:10s}  reproducibility = {repro}")

    # The counterexample that breaks the single ladder
    # Two cases are incomparable when one is better on identity and the
    # other is better on reproducibility: the product of differences is < 0.
    pairs = [(a, b) for a in results for b in results if a < b]
    incomparable = [
        (a, b) for a, b in pairs
        if (_id_rank(results[a]["run_identity"]) - _id_rank(results[b]["run_identity"]))
        * (_rank(results[a]["reproducibility"]) - _rank(results[b]["reproducibility"])) < 0]
    if incomparable:
        print("\nPairs that no single ordinal scale can order "
              "(one is better on identity, the other on reproducibility):")
        for a, b in incomparable:
            print(f"  {a}  <->  {b}")

    table = ["| Case | Run identity | Reproducibility | Basis |", "|---|---|---|---|"]
    table += [f"| {n} | {r['run_identity']} | {r['reproducibility']} | {r['source']} |"
              for n, r in results.items()]
    R.write_json(out / "evidence_axes.json", {"rules": RULES_TEXT, "cases": results,
                                              "incomparable_pairs": incomparable})
    (out / "evidence_axes_table.md").parent.mkdir(parents=True, exist_ok=True)
    (out / "evidence_axes_table.md").write_text("\n".join(table) + "\n", encoding="utf-8")

    if args.migrate:
        recs = R.load_records(args.migrate)
        n_review = 0
        for rec in recs:
            _, review = migrate_record(rec)
            n_review += bool(review)
        R.save_records(recs, out / "migrated_records")
        print(f"\nmigrated {len(recs)} records; {n_review} flagged for review")

    if args.plot:
        print("figure:", ", ".join(map(str, plot_grid(results, out / "fig_evidence_grid"))))
    print(f"wrote {out}/evidence_axes.json and evidence_axes_table.md")


def _id_rank(identity):
    return {"none": 0, "asserted": 1, "resolvable": 2, "not-assessed": 0}[identity]


def _rank(reproducibility):
    """none=0, middle level=1, strongest level=2 (same for both scales)."""
    return {"none": 0, "reconstructable": 1, "described": 1,
            "replayable": 2, "repeatable": 2, "not-assessed": 0}[reproducibility]


if __name__ == "__main__":
    main()
