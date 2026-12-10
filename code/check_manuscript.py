#!/usr/bin/env python3
"""
check_manuscript.py
===================

Tie every number and finding in manuscript/manuscript.tex to the recomputed
outputs.

1. Build outputs/manuscript_numbers.json: one entry per quoted number, with
   the text as printed and the output it comes from.
2. Require every registered text to appear in the manuscript.
3. Scan the prose (abstract, impact statement, main text and captions) and
   fail on any number that is neither registered, nor a source fact present
   in its canonical record, nor an allowed identifier (years, versions).
4. Check the qualitative findings (e.g. "two state no reuse terms") against
   the records.

Submission gates that only the author can close (supplement commit or DOI) are
reported separately and fail the run only with --submission.

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : December 2026
"""

import argparse
import glob
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEX = ROOT.parent / "manuscript" / "manuscript.tex"
RECS = ROOT / "outputs/step05/canonical_records"


def load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def pct(x, k):
    return f"{100 * x:.{k}f}"


def sci(x):
    m, e = f"{x:.1e}".split("e")
    return f"${m}\\times10^{{{int(e)}}}$"


WORDS = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 8: "eight", 9: "nine", 13: "Thirteen",
         14: "Fourteen", 20: "Twenty"}


# ----------------------------------------------------------------------
def build_registry():
    reg = {}

    def add(key, text, value, source):
        reg[key] = {"text": text, "value": value, "source": source}

    met, graph = load("outputs/step01/metrics.json"), load("outputs/step01/graph_checks.json")
    variants = {(v["variant"], v["method"]): v["rmse_mV"] for v in met["variants"]}
    vd = met["validity_domain"]
    add("wh.open_rmse", f"is {graph['rmse_mV']:.1f}~mV", graph["rmse_mV"], "outputs/step01/graph_checks.json#rmse_mV")
    add("wh.published", f"reports {met['published_rmse_mV']:.1f}~mV", met["published_rmse_mV"],
        "outputs/step01/metrics.json#published_rmse_mV (value reported by the source)")
    add("wh.matlab_prefix", f"used by that baseline, the model of this work gives {variants[('matlab_prefix', 'output_error')]:.1f}~mV",
        variants[("matlab_prefix", "output_error")], "outputs/step01/metrics.json#variants")
    add("wh.dlsim", f"confirms {graph['rmse_mV']:.1f}~mV", graph["rmse_mV"], "outputs/step01/graph_checks.json")
    n_init = 78800 - met["scored_test_samples"]
    add("wh.init", f"from the first {n_init} test samples, inputs and outputs", n_init,
        "outputs/step01/metrics.json#initialization")
    if met["initialization"] != (f"Least squares from first {n_init} test inputs and outputs; "
                                 "no later test output used for fitting"):
        reg["wh.init"]["text"] = "MISMATCH: initialization rule of the W-H evaluation"
    add("wh.scored", f"computed on the remaining {met['scored_test_samples']:,} samples", met["scored_test_samples"],
        "outputs/step01/metrics.json#scored_test_samples")
    add("wh.edges", f"verify its {WORDS[graph['open_edges_checked']]} relations", graph["open_edges_checked"],
        "outputs/step01/graph_checks.json#open_edges_checked")
    add("wh.edges.caption", f"verify the {WORDS[graph['open_edges_checked']]} open-workflow relations",
        graph["open_edges_checked"], "outputs/step01/graph_checks.json#open_edges_checked")
    a = vd["input_amplitude"]
    add("wh.amplitude", f"$[{a['lower']:.2f},{a['upper']:.2f}]$~V", [a["lower"], a["upper"]],
        "outputs/step01/metrics.json#validity_domain.input_amplitude")
    b = vd["input_band"]
    add("wh.band", f"with 99\\% of input power in {b['lower']:.0f}--{b['upper']:.0f}~Hz", [b["lower"], b["upper"]],
        "outputs/step01/metrics.json#validity_domain.input_band")
    if "99%" not in b.get("note", ""):
        reg["wh.band"]["text"] = "MISMATCH: power fraction of the band"
    outside = round(met["scored_test_samples"] * (1 - met["test_inside_training_amplitude"]))
    add("wh.outside", "one test sample lies outside", outside, "outputs/step01/metrics.json")
    if outside != 1:
        reg["wh.outside"]["text"] = f"MISMATCH: {outside} test samples outside"

    retau = load("outputs/step07/retau_summary.json")["statistics"]
    fp = retau["full_precision"]
    add("jhtdb.extrema", f"$[{fp['min']:.2f},{fp['max']:.2f}]$", [fp["min"], fp["max"]],
        "outputs/step07/retau_summary.json")
    add("jhtdb.n", f"the {retau['n']} samples", retau["n"], "outputs/step07/retau_summary.json#n")
    rec = json.loads(Path(glob.glob(str(RECS / "https______turbulence.idies*"))[0]).read_text())
    fs = rec["eng:fidelityStatements"][0]
    add("jhtdb.mean", f"time mean of {fs['eng:estimate']:.2f} with standard uncertainty "
                      f"{fs['eng:uncertainty']['eng:value']:.2f}", fs["eng:estimate"], "JHTDB record, fidelity statement")
    add("jhtdb.tau", f"is {fs['eng:integratedAutocorrelationTime']:.0f} samples, so the window holds about "
                     f"{fs['eng:effectiveSampleSize']:.1f} independent samples",
        fs["eng:integratedAutocorrelationTime"], "JHTDB record, fidelity statement")

    sur = load("outputs/surrogate/results.json")
    fig5 = load("outputs/surrogate/figure5_data.json")
    d = sur["design"]
    add("burgers.samples", f"for {sum(v['n'] for v in d.values()):,} parameter samples",
        sum(v["n"] for v in d.values()), "outputs/surrogate/results.json#design")
    add("burgers.design", f"Split~A holds {d['train-a']['n']} samples with $Re\\in[{d['train-a']['re'][0]:.0f},"
                          f"{d['train-a']['re'][1]:.0f}]$, split~B {d['train-b']['n']} samples with "
                          f"$Re\\in[{d['train-b']['re'][0]:.0f},{d['train-b']['re'][1]:.0f}]$ and the test split "
                          f"{d['test']['n']} independent samples with $Re\\in[{d['test']['re'][0]:.0f},"
                          f"{d['test']['re'][1]:.0f}]$", d, "outputs/surrogate/results.json#design")
    ref = sur["refinement"]
    s = ref["summary"]
    tmax = max(v[k]["max"] for v in s.values() for k in v if k.startswith("time|"))
    nper = len(s["train-a"]["samples"])
    add("burgers.refinement", f"For {WORDS[nper]} samples per split and the {ref['samples']} samples with the largest "
                              f"$Re$, doubling $N$, halving $\\Delta t$, or both change the stored fields by at most "
                              f"{sci(ref['max_any'])} in relative $L_2$ norm", ref["max_any"],
        "outputs/surrogate/results.json#refinement")
    add("burgers.time", f"temporal refinement contributes at most {sci(tmax)}", tmax,
        "outputs/surrogate/results.json#refinement.summary")
    rp = sur["replay"]
    add("burgers.replay", f"A replay of {WORDS[rp['samples']]} samples reproduces the archived fields exactly",
        rp["max_abs_difference"], "outputs/surrogate/results.json#replay")
    if not (rp["passed"] and rp["max_abs_difference"] == 0.0):
        reg["burgers.replay"]["text"] = "MISMATCH: replay not exact"
    e1, e2 = sur["envelope"]["v1"], sur["envelope"]["v2"]
    add("burgers.envelopes", f"$Re\\in[{e1[0]:.2f},{e1[1]:.2f}]$ for v1 and $Re\\in[{e2[0]:.2f},{e2[1]:.2f}]$ for v2",
        [e1, e2], "outputs/surrogate/results.json#envelope")
    v1, v2 = sur["validation"]["v1"], sur["validation"]["v2"]
    ci = lambda st, k: f"[{pct(st['ci95'][0], k)}, {pct(st['ci95'][1], k)}]"
    add("burgers.val.v1", f"{pct(v1['inside']['median'], 2)}\\% {ci(v1['inside'], 2)} (95\\% bootstrap interval) inside "
                          f"its envelope and {pct(v1['outside']['median'], 0)}\\% {ci(v1['outside'], 0)} outside",
        v1, "outputs/surrogate/results.json#validation.v1")
    add("burgers.val.v2", f"v2 has {pct(v2['inside']['median'], 1)}\\% {ci(v2['inside'], 1)} inside and "
                          f"{pct(v2['outside']['median'], 0)}\\% {ci(v2['outside'], 0)} outside", v2,
        "outputs/surrogate/results.json#validation.v2")
    add("burgers.test_n", f"on the {sum(v1[k]['n'] for k in ('inside', 'outside'))} test samples",
        v1["inside"]["n"] + v1["outside"]["n"], "outputs/surrogate/results.json#validation")
    src = (ROOT / "figures.py").read_text()
    bands = eval(re.search(r"^BANDS = (\{.*?\})$", src, flags=re.M).group(1))
    for qn, (blo, bhi) in bands.items():
        txt = {"Q4": f"Q4, $[{blo:g},{bhi:g}]$"}.get(qn)
        if txt:
            add(f"fig4.{qn}", txt, [blo, bhi], "code/figures.py#BANDS")
    rg, rq = fig5["regime"], fig5["requirement"]
    r1, r2 = rg["v1"], rg["v2"]
    lo, hi = r2["band"]
    add("cq8.band", f"$30\\leq Re\\leq45$", [lo, hi], "outputs/surrogate/figure5_data.json#regime.v2.band")
    if (lo, hi) != (30.0, 45.0):
        reg["cq8.band"]["text"] = "MISMATCH band"
    add("cq8.v2", f"On the {r2['n']} test samples in the band, v2 has a median error of {pct(r2['median'], 1)}\\% "
                  f"[{pct(r2['medianInterval95'][0], 1)}, {pct(r2['medianInterval95'][1], 1)}], a 90th percentile of "
                  f"{pct(r2['p90'], 1)}\\% and a maximum of {pct(r2['max'], 1)}\\%, and {r2['countWithin']} predictions "
                  f"({pct(r2['fractionWithin'], 1)}\\%; Wilson 95\\% interval [{pct(r2['fractionInterval95'][0], 1)}, "
                  f"{pct(r2['fractionInterval95'][1], 1)}]) lie within {pct(rq['threshold'], 0)}\\%", r2,
        "outputs/surrogate/figure5_data.json#regime.v2")
    add("cq8.v1", f"with {pct(r1['fractionWithin'], 1)}\\% of predictions within", r1["fractionWithin"],
        "outputs/surrogate/figure5_data.json#regime.v1")
    add("cq8.requirement", f"at least {pct(rq['fraction'], 0)}\\% of the test predictions in the band must have relative "
                           f"error at most {pct(rq['threshold'], 0)}\\%", rq, "outputs/surrogate/figure5_data.json#requirement")
    add("cq8.life", f"shows {pct(r2['fractionWithin'], 1)}\\% of band predictions within {pct(rq['threshold'], 0)}\\%",
        r2["fractionWithin"], "outputs/surrogate/figure5_data.json#regime.v2")
    add("abstract.cq8", f"only {pct(r2['fractionWithin'], 0)}\\% of its {r2['n']} test predictions in that band meet an "
                        f"illustrative {pct(rq['threshold'], 0)}\\% error requirement", r2["fractionWithin"],
        "outputs/surrogate/figure5_data.json#regime.v2")
    add("caption.cq8n", f"Statistics of the {r2['n']} test samples in the band", r2["n"],
        "outputs/surrogate/figure5_data.json#regime.v2.n")
    c = sur["control"]["summary"]
    add("control.band", f"median error of {pct(c['median_cq7_band']['mean'], 2)}\\% $\\pm$ "
                        f"{pct(c['median_cq7_band']['sd'], 2)}\\% (mean $\\pm$ standard deviation over seeds; range "
                        f"{pct(c['median_cq7_band']['min'], 2)}--{pct(c['median_cq7_band']['max'], 2)}\\%) and "
                        f"{pct(c['fraction_within_cq7_band']['mean'], 1)}\\% $\\pm$ "
                        f"{pct(c['fraction_within_cq7_band']['sd'], 1)}\\% of predictions within",
        c, "outputs/surrogate/results.json#control.summary")
    add("control.seeds", f"{['', '', '', '', '', '', '', '', '', '', 'Ten'][sur['control']['seeds']]} fits on "
                         f"{sur['control']['n_train']} samples", sur["control"]["seeds"], "outputs/surrogate/results.json#control")
    add("control.v1band", f"whose band median is {pct(r1['median'], 1)}\\%", r1["median"],
        "outputs/surrogate/figure5_data.json#regime.v1.median")
    add("control.v2band", f"(median {pct(r2['median'], 2)}\\%)", r2["median"], "outputs/surrogate/figure5_data.json#regime.v2.median")
    add("control.low", f"the median is {pct(c['median_re_10_25']['mean'], 2)}\\% $\\pm$ "
                       f"{pct(c['median_re_10_25']['sd'], 2)}\\%, against {pct(v1['inside']['median'], 2)}\\% for v1",
        c["median_re_10_25"], "outputs/surrogate/results.json#control.summary.median_re_10_25")
    add("burgers.records", f"{WORDS[sur['records']]} records describe the lineage", sur["records"],
        "outputs/surrogate/results.json#records")
    add("fig5.example", f"$Re={fig5['example']['re']:.1f}$", fig5["example"]["re"], "outputs/surrogate/figure5_data.json#example")

    q = load("outputs/step06/query_results.json")
    n_rec = q["record_count"]
    add("records.conformance", f"all {n_rec} reference records pass them", n_rec, "outputs/step06/query_results.json#record_count")
    add("records.das", f"the {n_rec} reference records", n_rec, "outputs/step06/query_results.json#record_count")
    fed = load("outputs/step06/federation_check.json")
    add("federation.two", f"a two-provider run ({fed['outcome_comparisons']} record--query comparisons agree)",
        fed["outcome_comparisons"], "outputs/step06/federation_check.json")
    lf = load("outputs/federation/lineage_federation.json")
    add("federation.three", f"In each of {WORDS[len(lf['scenarios'])]} tested scenarios", len(lf["scenarios"]),
        "outputs/federation/lineage_federation.json#scenarios")
    if not (lf["allScenariosPassed"] and lf["agreesWithCentral"]):
        reg["federation.three"]["text"] = "MISMATCH: federation scenarios"
    adv = len(re.findall(r"def test_\d\d_", (ROOT / "tests/test_adversarial.py").read_text()))
    add("conformance.adversarial", f"{WORDS[adv]} tests with deliberately invalid records", adv, "tests/test_adversarial.py")
    rc = load("outputs/rocrate/check.json")
    add("rocrate.extensions", f"{WORDS[len(rc['extensions'])].lower()} terms were carried as profile extensions",
        len(rc["extensions"]), "outputs/rocrate/check.json#extensions")
    if not rc["passed"]:
        reg["rocrate.extensions"]["text"] = "MISMATCH: RO-Crate check failed"

    rows = load("outputs/step11/readiness_from_records.json")["rows"]
    enr = sum(len(r["enrichment"]) for r in rows)
    ncell = sum(len(r["cells"]) for r in rows)
    add("readiness.enrichment", f"{WORDS[enr]} of the {ncell} cells rest on curator-computed or newly generated evidence",
        [enr, ncell], "outputs/step11/readiness_from_records.json#enrichment")

    plan = json.loads((ROOT.parent / "manuscript/pilot_statistics_plan.json").read_text())
    add("pilot.version", f"A draft protocol (version~{plan['version']}, not registered)", plan["version"],
        "manuscript/pilot_statistics_plan.json#version")
    dsg = plan["design"]
    add("pilot.annotators", f"At least {WORDS[dsg['annotatorsPerAsset']]} independent", dsg["annotatorsPerAsset"],
        "manuscript/pilot_statistics_plan.json#design")
    add("pilot.census", f"fewer than {dsg['censusBelow']} assets is annotated in full", dsg["censusBelow"],
        "manuscript/pilot_statistics_plan.json#design.censusBelow")
    add("pilot.minimum", f"with at least {dsg['stratifiedMinimum']} assets", dsg["stratifiedMinimum"],
        "manuscript/pilot_statistics_plan.json#design.stratifiedMinimum")
    e2_ = next(e for e in plan["primaryEndpoints"] if e["id"] == "E2")
    nrare = int(re.search(r"fewer than (\d+) pairs", e2_["rareActivation"]).group(1))
    add("pilot.rare", f"fields activated in fewer than {nrare} pairs", nrare, "manuscript/pilot_statistics_plan.json#E2")
    # v39: values still recomputed and recorded, but no longer printed in the
    # text (number-free abstract and the shortened main text).
    for k in ("wh.dlsim", "burgers.time", "cq8.life", "abstract.cq8", "control.v2band", "control.low", "pilot.rare",
              "burgers.records", "pilot.census", "pilot.minimum"):   # v40: last three moved to Fig. 5 / Table 8
        reg[k]["text"] = None
    # Recorded but not printed in the prose (tables are generated from the same outputs)
    val = load("outputs/validation.json")
    add("tests.count", None, val["tests_run"], "outputs/validation.json#tests_run")
    for qr in q["results"]:
        if qr["world"] == "open":
            add(f"queries.{qr['query']}", None, qr["counts"], "outputs/step06/query_results.json")
    add("federation.two.agree", None, fed["all_agree"], "outputs/step06/federation_check.json#all_agree")
    return reg


# ----------------------------------------------------------------------
# Source facts: numbers quoted from audited sources; each must appear in the
# canonical record (or source file) named here.
SOURCE_FACTS = {
    "https______turbulence.idies.jhu.edu__datasets__wallBoundedTurbulence__channelFlow":
        ["2048", "512", "1536", "1000"],
    "esm__IT-2012-0008__IT.NVL..HNE__ACC__MP": ["6.1", "9.5", "42.4", "190", "0.04", "30", "2012", "0008"],
    "realvibrations__rv-000145": ["700", "20", "000145"],
}
SOURCE_FILES = {"outputs/step01/metrics.json": ["188000", "78750"]}
ALLOWED = {
    # identifiers, versions and definitions, not measured or computed values
    "0.8", "1.1", "0.6", "0.4", "1.0.0", "25270", "7009", "1.0", "2026", "4",
    "100,000",  # W-H estimation length stated by the official loader (source fact)
    "78,800", "19.53125",  # W-H loader facts, checked against outputs/step01/metrics.json
    "1024", "2", "3", "10", "64", "256", "1000", "50", "75", "25", "45", "30", "90", "800", "120",
    "950", "1050",  # v40: the illustrative request 1000 +/- 50 written as a range
}


def prose(tex):
    """Abstract, impact statement, main text and captions, without commands that hold identifiers."""
    abstract = re.search(r"\\abstract\{(.*?)\}\n", tex, flags=re.S).group(1)
    impact = re.search(r"\\begin\{policy\}\[Impact Statement\](.*?)\\end\{policy\}", tex, flags=re.S).group(1)
    main = tex[tex.index(r"\section{Computational assets"):tex.index(r"\begin{Backmatter}")]
    t = abstract + " " + impact + " " + main
    t = re.sub(r"\\(cite[pt]?|ref|label|input|includegraphics|href|url|eqref)\{[^}]*\}(\{[^}]*\})?", " ", t)
    t = re.sub(r"\\begin\{tabularx\}.*?\\end\{tabularx\}", " ", t, flags=re.S)
    t = re.sub(r"\{[\d.]+\\(line|text)width\}", " ", t)
    return t


def number_tokens(text):
    """Numbers not glued to letters (CQ7, Q4, v2, X3, L_2 are identifiers)."""
    toks = []
    for m in re.finditer(r"(?<![A-Za-z_^\\\d.,])(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?![A-Za-z\d])", text):
        tok = m.group(0).rstrip(",.")
        toks.append(tok)
    return toks


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--submission", action="store_true", help="also fail on open submission gates")
    args = ap.parse_args()
    if not TEX.exists():
        # Public supplement: the paper source is not included. The committed
        # registry holds the numbers as printed (checked against the text at
        # the author build); rebuild it from the regenerated outputs and compare.
        committed = json.loads((ROOT / "outputs/manuscript_numbers.json").read_text(encoding="utf-8"))
        rebuilt = build_registry()
        (ROOT / "outputs/manuscript_numbers_reproduced.json").write_text(
            json.dumps(rebuilt, indent=1, default=str), encoding="utf-8")
        bad = [k for k in committed if k not in rebuilt or (committed[k]["text"] != rebuilt[k]["text"]
               and committed[k]["text"] is not None)]
        bad += [k for k in committed if committed[k]["text"] is None and k in rebuilt
                and json.dumps(committed[k]["value"], default=str) != json.dumps(rebuilt[k]["value"], default=str)
                and not k.startswith("tests.")]
        for k in bad:
            print(f"  FAIL  {k}: published {committed[k]['text'] or committed[k]['value']!r}, "
                  f"reproduced {rebuilt.get(k, {}).get('text') or rebuilt.get(k, {}).get('value')!r}")
        if bad:
            sys.exit(f"{len(bad)} published number(s) not reproduced")
        print(f"Supplement mode: {len(committed)} published numbers reproduced from regenerated outputs "
              f"(manuscript source not included)")
        return
    tex = TEX.read_text(encoding="utf-8")
    flat = re.sub(r"\s+", " ", tex)

    reg = build_registry()
    (ROOT / "outputs/manuscript_numbers.json").write_text(json.dumps(reg, indent=1, default=str), encoding="utf-8")
    checks = [(f"registered {k}", v["text"], v["text"] in flat) for k, v in reg.items() if v["text"] is not None]

    # Prose scan ---------------------------------------------------------
    reg_tokens = set(number_tokens(" ".join(v["text"] for v in reg.values() if v["text"])))
    src_ok = set()
    for stem, facts in SOURCE_FACTS.items():
        body = (RECS / f"{stem}.jsonld").read_text(encoding="utf-8")
        for f in facts:
            if f in body:
                src_ok.add(f)
            else:
                checks.append((f"source fact {f} in {stem}", f, False))
    met = load("outputs/step01/metrics.json")
    ts = met["validity_domain"]["sampling_time"]["value"]
    checks.append(("W-H test length", "78,800", met["scored_test_samples"] + 50 == 78800))
    checks.append(("W-H sampling time", "19.53125", abs(ts * 1e6 - 19.53125) < 1e-9))
    unregistered = sorted({t for t in number_tokens(prose(tex))
                           if t not in reg_tokens | src_ok | ALLOWED and not (len(t) == 1)})
    checks.append(("every prose number registered or allowed", ", ".join(unregistered) or "-", not unregistered))

    # Findings -------------------------------------------------------------
    rows = {r["label"]: r for r in load("outputs/step11/readiness_from_records.json")["rows"]}
    cells = lambda row: {k: v["cells"][row] for k, v in rows.items()}
    use = lambda row: {k: v["use"][row]["status"] for k, v in rows.items()}

    def finding(desc, text, ok):
        checks.append((desc, text, ok and text in flat))

    finding("origin and system", "data origin and system are stated in all six",
            all(v == "S" for v in list(cells("Data origin").values()) + list(cells("System").values())))
    finding("fidelity partial", "none provides a complete quantified uncertainty characterization",
            all(v == "P" for v in cells("Fidelity and uncertainty").values()))
    finding("no resolving PID", "No record has a persistent identifier that resolves to the audited unit",
            "S" not in cells("Identity").values())
    n_none = sum(v == "A" for v in cells("Terms stated").values())
    finding("terms", f", {WORDS[n_none].lower()} state no reuse terms", True)
    tr = list(use("Training permitted").values())
    finding("training", f"permission to train models is undetermined for {WORDS[tr.count('undetermined')].lower()}",
            all(v["use"]["Training permitted"]["interpretation"] == "curator-interpretation"
                for v in rows.values() if v["use"]["Training permitted"]["status"] == "conditional-permission"))
    rd = list(use("Redistribution permitted").values())
    # v40: the redistribution counts are shown in Figure 3b and no longer printed in the text
    finding("redistribution (Figure 3b): one prohibition", "", rd.count("prohibition") == 1)
    finding("relations", "The only standardized links that resolve were generated by the open W--H workflow",
            all(v == "A" for k, v in cells("Relations").items() if k != "W–H") and rows["W–H"]["cells"]["Relations"] == "S"
            and "Relations" in rows["W–H"]["this_work"])
    q = load("outputs/step06/query_results.json")
    ow = {r["query"]: r for r in q["results"] if r["world"] == "open"}
    finding("CQ7 v2 only", "Surrogate~v2 therefore matches CQ7 and fails CQ8",
            [o["id"] for o in ow["CQ7"]["outcomes"] if o["outcome"] == "match"] == ["urn:fca:burgers:model:v2"]
            and ow["CQ8"]["counts"]["match"] == 0)
    lf = load("outputs/federation/lineage_federation.json")
    down = next(s for s in lf["scenarios"] if s["scenario"] == "validation-provider-down")
    finding("central agreement (all providers available)",
            "With all repositories available, the distributed answers equal those of a central evaluation",
            lf["agreesWithCentral"] and lf["scenarios"][0]["scenario"] == "all-available")
    finding("scenarios match fixed expectations", "the answers and diagnostics equal those fixed in advance",
            all(s_["passed"] for s_ in lf["scenarios"]))
    finding("provider down", "the CQ8 answer for v2 becomes indeterminate", "'indeterminate', False" in str(down["got"])
            or down["got"][3] == "indeterminate")
    val = load("outputs/validation.json")
    obc = load("outputs/step06/official_backend_check.json")
    finding("OPTIMADE filters agree with the evaluator on the canonical records",
            "return the evaluator's outcome for every record and query",
            obc["all_verified"] and obc["records"] == 29 and obc["outcome_comparisons"] == 464)
    finding("periodic partial envelope test",
            "as a deliberately difficult test case confirms",
            "def test_periodic_partial_envelope_is_indeterminate" in (ROOT / "tests/test_adversarial.py").read_text())
    pplan = json.loads((ROOT.parent / "manuscript/pilot_statistics_plan.json").read_text())
    finding("pilot includes interoperability (not conducted)",
            "Interoperability is tested with the same frozen query set",
            pplan["interoperability"]["status"].startswith("proposed") and "interoperability" in pplan["questions"])
    finding("conformance", "These four checks are automated, and all",
            all(val["conformance"][k]["passed"] for k in ("structural", "semantic", "referential", "integrity")))
    fig4 = load("outputs/step07/figure4_outcomes.json")
    finding("Q4 extrema indeterminate", "so it stays indeterminate", fig4["Q4"]["some"] == "indeterminate")
    finding("Q4 declared match", "The same interval declared as a continuous domain makes Q4 a match",
            fig4["Q4"]["declared"] == "match")
    finding("stated bound", "makes Q1 a match and leaves Q2--Q4 indeterminate",
            all(fig4[k]["bound"] == "indeterminate" for k in ("Q2", "Q3", "Q4")) and fig4["Q1"]["bound"] == "match")
    finding("table files", r"\input{tables/tab_queries}",
            all((TEX.parent / f"tables/{n}.tex").exists() for n in ("tab_capabilities", "tab_queries", "tab_reuse", "tab_pilot")))
    for word in ("rather than", "instead of"):
        checks.append((f"no '{word}'", word, word not in flat.lower()))

    failed = [c for c in checks if not c[2]]
    for desc, text, ok in checks:
        print(f"  {'ok ' if ok else 'FAIL'}  {desc}: {text[:110]}")
    gates = []
    if "RESERVED-ZENODO-DOI" in tex or "COMMIT-PENDING" in tex:
        gates.append("Supplement availability placeholder: set \\SupplementCommit (and a DOI once archived)")
    for g in gates:
        print("  OPEN SUBMISSION GATE:", g)
    # v40: submission gates are printed only; the archived report must not depend on
    # whether the manuscript already names the archived version of this repository.
    report = {"checks": [{"check": d, "text": t, "ok": o} for d, t, o in checks],
              "registry": "outputs/manuscript_numbers.json"}
    (ROOT / "outputs/manuscript_number_check.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    if failed:
        sys.exit(f"{len(failed)} manuscript check(s) failed")
    if args.submission and gates:
        sys.exit("submission gates are open")
    print(f"Manuscript: {len(checks)} checks OK ({sum(v['text'] is not None for v in reg.values())} printed numbers, "
          f"{len(reg)} registry entries); open submission gates: {len(gates)}")


if __name__ == "__main__":
    main()
