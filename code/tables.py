#!/usr/bin/env python3
"""
tables.py
=========

Generate the manuscript tables that summarize machine-readable sources, and
the human-readable pilot protocol, so that text, tables and data cannot
drift apart.

  manuscript/tables/tab_capabilities.tex   <- code/prior_art_matrix.json
  manuscript/tables/tab_queries.tex        <- code/competency_queries_cq-v0.6.json
                                              + outputs/step06/query_results.json
  manuscript/tables/tab_reuse.tex          <- code/reuse_assessments.json
                                              + canonical records (evidence, rights)
  manuscript/tables/tab_pilot.tex          <- manuscript/pilot_statistics_plan.json
  code/PILOT_PROTOCOL.md                   <- manuscript/pilot_statistics_plan.json

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : December 2026
"""

import hashlib
import json
from pathlib import Path

from fcaprofile import records as R

ROOT = Path(__file__).resolve().parent
MAN = ROOT.parent / "manuscript"
OUT = MAN / "tables"


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def tex(s):
    s = str(s).replace("Re_tau", "@RETAU@")
    return (s.replace("&", r"\&").replace("%", r"\%").replace("_", r"\_")
            .replace("–", "--").replace("≤", r"$\le$").replace("≥", r"$\ge$")
            .replace("@RETAU@", r"$Re_\tau$"))


# ----------------------------------------------------------------------
def capabilities():
    m = load(ROOT / "prior_art_matrix.json")
    cols = m["standards"]
    head = " & ".join(rf"\rotatebox{{90}}{{\TCH{{{tex(c.get('short', c['label']))}}}}}" for c in cols) \
        + r" & \rotatebox{90}{\TCH{This profile}}"
    sym = {"N": "N", "E": "E", "D": "D", "-": "--", "RQ": "R, Q", "Q": "Q", "R": "R"}
    rows = []
    for cap in m["capabilities"]:
        cells = " & ".join(sym[cap["cells"][c["key"]]] for c in cols)
        rows.append(f"{tex(cap['label'])} & {cells} & {sym[cap['cells']['profile']]}\\\\")
    cites = ", ".join(rf"{tex(c['label'])} \citep{{{c['cite']}}}" for c in cols)
    body = (r"\begin{table}[!t]" "\n"
            r"\TBL{\caption{What related specifications provide, as established by the inspected texts. "
            r"N, native term; E, representable through the specification's extension mechanism; D, required as "
            r"documentation by a process standard; R, required by the specification proposed here; Q, exercised by an "
            r"executable search request; a dash means that the inspected text does not establish the capability, not "
            r"that it cannot be represented, for instance by combining specifications. Sources: " + cites + r"}\label{tab:capabilities}}{%" "\n"
            r"\scriptsize\setlength{\tabcolsep}{2.2pt}\renewcommand{\arraystretch}{1.08}" "\n"
            r"\begin{tabularx}{\textwidth}{@{}>{\raggedright\arraybackslash}X" + "c" * (len(cols) + 1) + "@{}}\\toprule\n"
            r"\TCH{Capability} & " + head + r"\\\midrule" "\n" + "\n".join(rows) + "\n"
            r"\botrule\end{tabularx}}" "\n" r"\end{table}" "\n")
    return body


# ----------------------------------------------------------------------
SHORT = {
    "CQ1": (r"Channel-flow simulations near $Re_\tau=1000$", r"dataset; simulation; $Re_\tau$ overlaps [900, 1100]; $n_x\ge2048$"),
    "CQ2": ("Reconstructable generated data", "dataset; simulation evidence; reconstructable or replayable"),
    "CQ3": ("Undetermined training permission", "dataset; training use undetermined"),
    "CQ4": ("Turbulence models trained near a regime", r"trained model; turbulence extension; envelope covers $Re_\tau=1000$"),
    "CQ5": ("Persistent benchmark evidence", "benchmark result; persistent run and benchmark links"),
    "CQ6": ("Legacy proxies without verified bytes", "legacy record; proxy identity; checksum missing, not recomputed or failed"),
    "CQ7": ("Surrogates trained on a regime (coverage only)", r"trained model; PDE-surrogate extension; envelope covers $30\le Re\le45$"),
    "CQ8": ("Surrogates trained on a regime and accurate there (combined request)", r"CQ7 and $\ge90\%$ of band test errors $\le2\%$ (illustrative)"),
}


def queries():
    res = load(ROOT / "outputs/step06/query_results.json")["results"]
    counts = {q["query"]: q["counts"] for q in res if q["world"] == "open"}
    rows = []
    for k, (q, clauses) in SHORT.items():
        c = counts[k]
        rows.append(f"{k} & {q} & {clauses} & {c['match']} & {c['indeterminate']}\\\\")
    n = sum(load(ROOT / "outputs/step06/query_results.json")["results"][0]["counts"].values())
    return (r"\begin{table}[!t]" "\n"
            r"\TBL{\caption{Representative search requests (competency queries, set cq-v0.6) and their outcomes over the " + str(n) +
            r" reference records. Match: the recorded information establishes every condition; Indet.: it is "
            r"insufficient to decide; all other records are non-matches. CQ1--CQ6 descend from requests frozen before "
            r"the audited records were evaluated; CQ7 and CQ8 were added with the Burgers example. CQ8 combines the "
            r"coverage condition of CQ7 with an accuracy condition}\label{tab:queries}}{%" "\n"
            r"\scriptsize\begin{tabularx}{\textwidth}{@{}>{\raggedright\arraybackslash}p{.05\textwidth}"
            r">{\raggedright\arraybackslash}p{.27\textwidth}>{\raggedright\arraybackslash}X rr@{}}\toprule" "\n"
            r"\TCH{ID} & \TCH{Request} & \TCH{Clauses} & \TCH{Match} & \TCH{Indet.}\\\midrule" "\n"
            + "\n".join(rows) + "\n" r"\botrule\end{tabularx}}" "\n" r"\end{table}" "\n")


# ----------------------------------------------------------------------
USE = {"explicit-permission": "permitted", "conditional-permission": "conditional",
       "undetermined": "undetermined", "prohibition": "prohibited", "not-applicable": "n/a"}


def reuse():
    a = load(ROOT / "reuse_assessments.json")
    recs = {r["@id"]: r for r in R.load_records(ROOT / "outputs/step05/canonical_records")}
    rows = []
    for c in a["cases"]:
        r = recs[c["record"]]
        ev = r["eng:evidence"]
        use = {u["eng:activity"]: u["eng:status"] for u in r["eng:accessAndTerms"]["eng:useAssessments"]}
        rows.append(f"{tex(c['label'])} & {tex(c['task'])} & {tex(c['statement'])} "
                    f"& {tex(ev['eng:runIdentity'])}; {tex(ev['eng:reproducibility'])} "
                    f"& {USE[use['model-training']]}; {USE[use['redistribution']]}\\\\[3pt]")
    return (r"\begin{table}[!t]" "\n"
            r"\TBL{\caption{One reuse task per audited case. Scientific suitability is the author's judgment, with four "
            r"outcomes; run identity and reproducibility, and the training and redistribution status, are read from the "
            r"reference records and do not decide suitability}\label{tab:reuse}}{%" "\n"
            r"\scriptsize\begin{tabularx}{\textwidth}{@{}>{\raggedright\arraybackslash}p{.10\textwidth}"
            r">{\raggedright\arraybackslash}p{.22\textwidth}>{\raggedright\arraybackslash}X"
            r">{\raggedright\arraybackslash}p{.17\textwidth}>{\raggedright\arraybackslash}p{.15\textwidth}@{}}\toprule" "\n"
            r"\TCH{Case} & \TCH{Reuse task} & \TCH{Scientific suitability} & \TCH{Run identity;\newline reproducibility} & "
            r"\TCH{Training;\newline redistribution}\\\midrule" "\n" + "\n".join(rows) + "\n"
            r"\botrule\end{tabularx}}" "\n" r"\end{table}" "\n")


# ----------------------------------------------------------------------
def pilot_table():
    p = load(MAN / "pilot_statistics_plan.json")
    rows = []
    for e in p["primaryEndpoints"]:
        thr = f"{e['threshold']:.2f}" if e["threshold"] < 1 else str(e["threshold"])
        if e["id"] in ("E1", "E3", "E4"):
            thr = f"{100 * e['threshold']:.0f}\\%"
        op = r"$\ge$" if e["direction"] == ">=" else r"$\le$"
        rows.append(f"{e['id']} & {tex(e['name'])} & {tex(e['statistic'])} {op} {thr} & {tex(e['denominator'])}\\\\")
    d = p["design"]
    return (r"\begin{table}[!t]" "\n"
            r"\TBL{\caption{Primary agreement endpoints of the draft pilot protocol (version " + p["version"] +
            r", not registered). At least " + {3: "three", 4: "four", 5: "five"}[d["annotatorsPerAsset"]] +
            r" independent annotators per asset; every asset annotated when a domain exposes fewer than " + str(d["censusBelow"]) +
            r" assets, otherwise random samples of at least " + str(d["stratifiedMinimum"]) +
            r" within strata of repository maturity and data origin; confidence intervals from a bootstrap of "
            r"complete assets}\label{tab:pilot}}{%" "\n"
            r"\scriptsize\begin{tabularx}{\textwidth}{@{}>{\raggedright\arraybackslash}p{.04\textwidth}"
            r">{\raggedright\arraybackslash}p{.20\textwidth}>{\raggedright\arraybackslash}p{.27\textwidth}"
            r">{\raggedright\arraybackslash}X@{}}\toprule" "\n"
            r"\TCH{ID} & \TCH{Endpoint} & \TCH{Statistic and criterion} & \TCH{Denominator}\\\midrule" "\n"
            + "\n".join(rows) + "\n" r"\botrule\end{tabularx}}" "\n" r"\end{table}" "\n")


def pilot_markdown():
    p = load(MAN / "pilot_statistics_plan.json")
    f = p["freeze"]["artifacts"]
    qhash = hashlib.sha256((ROOT.parent / f["queryFile"]).read_bytes()).hexdigest()
    L = [f"# Pilot protocol, version {p['version']}", "",
         f"Status: {p['status']}. Draft date: {p['draftDate']}. Generated from "
         "`manuscript/pilot_statistics_plan.json` by `code/tables.py`; edit the JSON, not this file.", "",
         "## Frozen artifacts", "",
         f"Profile {f['profile']}, Level 1 interface {f['interface']}, query set {f['querySet']} "
         f"(`{f['queryFile']}`, SHA-256 `{qhash}`). {p['freeze']['rule']} Freeze date: set at registration.", "",
         "## Registration", "",
         f"Target: {p['registration']['targetRegistry']}. Status: {p['registration']['status']}. "
         "No registration date or persistent URL exists.", "",
         "## Questions kept separate", ""]
    L += [f"- **{k}**: {v}" for k, v in p["questions"].items()]
    d = p["design"]
    L += ["", "## Design", "",
          f"- At least {d['annotatorsPerAsset']} independent annotators per asset. Eligibility: {d['annotatorEligibility']} "
          f"Exclusion: {d['annotatorExclusion']}",
          f"- Independence: {d['independence']}",
          f"- Sampling unit: {d['samplingUnit']}. Frame: {d['frame']}",
          f"- Frames with fewer than {d['censusBelow']} assets are annotated in full (census). Larger frames: stratified "
          f"random sample of at least {d['stratifiedMinimum']} assets, strata {', '.join(d['strata'])}.",
          f"- Sample size: {d['sampleSizeRule']}",
          f"- Replacement: {d['replacement']}", "",
          "## Primary endpoints (agreement before adjudication)", "",
          "| ID | Endpoint | Statistic | Criterion | Denominator |", "|---|---|---|---|---|"]
    for e in p["primaryEndpoints"]:
        L.append(f"| {e['id']} | {e['name']} | {e['statistic']} | {e['direction']} {e['threshold']} | {e['denominator']} |")
    for e in p["primaryEndpoints"]:
        extra = [f"{k}: {v}" for k, v in e.items() if k in ("complementary", "rareActivation", "tolerances",
                                                            "emptyEmpty", "outcomeClasses")]
        if extra:
            L += ["", f"{e['id']} details: " + "; ".join(str(x) for x in extra)]
    L += ["", "## Inference", ""] + [f"- {k}: {v}" for k, v in p["inference"].items()]
    L += ["", "## Correctness (after the primary analysis)", ""] + [f"- {k}: {v}" for k, v in p["correctness"].items()]
    i = p["interoperability"]
    L += ["", f"## Interoperability ({i['status']})", ""] + [f"- {k}: {v}" for k, v in i.items() if k != "status"]
    u = p["utility"]
    L += ["", f"## Practical utility ({u['status']})", "", f"- {u['design']}", f"- {u['correctDecisions']}",
          f"- Outcomes: {', '.join(u['outcomes'])}"]
    c = p["curationCost"]
    L += ["", f"## Curation cost ({c['status']})", "", f"- Recorded per asset: {', '.join(c['recordedFields'])}.",
          f"- {c['note']}", "", "## Changes", "", p["changes"], ""]
    L += ["## Revisions", ""] + [f"- {r['version']} ({r['date']}): {r['change']}" for r in p.get("revisions", [])] + [""]
    return "\n".join(L), qhash


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / "tab_capabilities.tex").write_text(capabilities(), encoding="utf-8")
    (OUT / "tab_queries.tex").write_text(queries(), encoding="utf-8")
    (OUT / "tab_reuse.tex").write_text(reuse(), encoding="utf-8")
    (OUT / "tab_pilot.tex").write_text(pilot_table(), encoding="utf-8")
    md, qhash = pilot_markdown()
    (ROOT / "PILOT_PROTOCOL.md").write_text(md, encoding="utf-8")
    plan = load(MAN / "pilot_statistics_plan.json")
    ok = plan["freeze"]["artifacts"]["queryFileSha256"] == qhash
    print(f"Tables written to {OUT.relative_to(ROOT.parent)}; pilot protocol regenerated; "
          f"query file hash matches the plan: {ok}")
    if not ok:
        raise SystemExit("competency query file changed: update pilot_statistics_plan.json and the protocol version")


if __name__ == "__main__":
    main()
