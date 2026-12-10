#!/usr/bin/env python3
"""
export_rocrate.py
=================

Export the lineage of Burgers surrogate v2 to an RO-Crate that follows the
Process Run Crate profile 0.5 of the Workflow Run RO-Crate collection, with
PROV-compatible terms, and check it against the canonical records.

Mapping (inherited from RO-Crate / Process Run Crate / schema.org / PROV-O):
  workflow-run (training, validation)  -> CreateAction
  input, training-data                 -> object        (prov:used)
  generated-by                         -> result        (prov:generated)
  script that ran                      -> instrument (SoftwareApplication)
  software versions                    -> softwareRequirements
  derived-from                         -> isBasedOn
  revision-of                          -> prov:wasRevisionOf (PROV term)
Profile-specific extensions (namespace eng: = urn:fca:terms:):
  eng:trainingData         role of the objects that trained the model
  eng:validationTarget     the model a validation action assessed
  eng:executionEnvironment link to the recorded environment record
  eng:trainingEnvelope     rule-TE1 envelope of the model
  eng:regimeEvaluation     CQ8 statistics of the validation record
  eng:sha256               file digest, as recorded in the canonical records

The check parses the crate with ro-crate-py, recomputes every file digest,
verifies that every reference resolves inside the graph, and compares the
lineage read back from the crate with the canonical records.

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : December 2026
"""

import json
import shutil
from pathlib import Path

from fcaprofile import records as R

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs/rocrate/burgers_v2"
P = "urn:fca:burgers:"
PROFILE = "https://w3id.org/ro/wfrun/process/0.5"
FILES = {P + "dataset:train-a": "data/train-a.npz", P + "dataset:train-b": "data/train-b.npz",
         P + "dataset:test": "data/test.npz", P + "model:v1": "models/surrogate_v1.npz",
         P + "model:v2": "models/surrogate_v2.npz"}


def build(records):
    ix = {r["@id"]: r for r in records}
    shutil.rmtree(OUT, ignore_errors=True)
    (OUT / "data").mkdir(parents=True)
    (OUT / "models").mkdir()
    (OUT / "records").mkdir()
    for rid, rel in FILES.items():
        shutil.copy2(ROOT / ix[rid]["eng:integrity"]["eng:localFile"], OUT / rel)
    vrec = ix[P + "validation-record:v2"]
    R.write_json(OUT / "records/validation-record-v2.jsonld", vrec)
    env = ix[P + "environment"]
    sw = env["eng:software"]
    software = {"python": f"{sw.get('implementation', 'Python')} {sw['python']}", **sw.get("packages", {})}
    reg = vrec["eng:validationEvidence"]["eng:regimeEvaluations"][0]
    rel = lambda r, role: [e["eng:target"] for e in r["eng:relations"] if e["eng:role"] == role]
    run_t, run_v = ix[P + "run:training-v2"], ix[P + "run:validation-v2"]
    m2 = ix[P + "model:v2"]
    env_re = m2["eng:trainingEnvelope"]["eng:parameters"]["eng:reynoldsNumber"]

    def file_entity(rid):
        r = ix[rid]
        ent = {"@id": FILES[rid], "@type": "File", "name": r["eng:title"], "identifier": rid,
               "encodingFormat": "application/x-npz", "contentSize": (OUT / FILES[rid]).stat().st_size,
               "eng:sha256": R.sha256_file(OUT / FILES[rid]),
               "version": (r.get("eng:versionLifecycle") or {}).get("eng:version")}
        if rid.startswith(P + "dataset:"):
            ent["isBasedOn"] = {"@id": P + "dataset:solver-output"}
        return ent

    graph = [
        {"@id": "ro-crate-metadata.json", "@type": "CreativeWork",
         "conformsTo": {"@id": "https://w3id.org/ro/crate/1.1"}, "about": {"@id": "./"}},
        {"@id": "./", "@type": "Dataset", "name": "Lineage of Burgers surrogate v2",
         "description": "Training data, training run, model, execution environment and validation evidence of "
                        "surrogate v2, exported from engineering-asset-profile 0.8 records.",
         "license": {"@id": "https://creativecommons.org/licenses/by/4.0/"},
         "conformsTo": [{"@id": PROFILE}],
         "hasPart": [{"@id": f} for f in FILES.values()] + [{"@id": "records/validation-record-v2.jsonld"},
                                                             {"@id": P + "dataset:solver-output"}],
         "mentions": [{"@id": "#run-training-v2"}, {"@id": "#run-validation-v2"}]},
        {"@id": PROFILE, "@type": "CreativeWork", "name": "Process Run Crate", "version": "0.5"},
        {"@id": "#surrogate_lineage.py", "@type": "SoftwareApplication", "name": "surrogate_lineage.py",
         "softwareRequirements": [{"@id": "#" + k} for k in software]},
        *[{"@id": "#" + k, "@type": "SoftwareApplication", "name": k, "softwareVersion": v}
          for k, v in software.items()],
        {"@id": P + "environment", "@type": "SoftwareApplication", "name": env["eng:title"],
         "identifier": P + "environment", "eng:scriptSha256": env.get("eng:scriptSha256"),
         "eng:platform": sw.get("platform"), "eng:capturedAt": sw.get("captured_at")},
        {"@id": P + "dataset:solver-output", "@type": "Dataset", "name": "Burgers solver output",
         "description": "Referenced by identifier; the 1000-sample solver output is not packed in this crate.",
         "identifier": P + "dataset:solver-output"},
        *[file_entity(rid) for rid in FILES],
        {"@id": "#run-training-v2", "@type": "CreateAction", "name": run_t["eng:title"], "identifier": run_t["@id"],
         "instrument": {"@id": "#surrogate_lineage.py"},
         "object": [{"@id": FILES[t]} for t in rel(run_t, "training-data")],
         "result": [{"@id": FILES[P + "model:v2"]}],
         "eng:trainingData": [{"@id": FILES[t]} for t in rel(run_t, "training-data")],
         "eng:executionEnvironment": {"@id": rel(run_t, "execution-environment")[0]}},
        {"@id": "#run-validation-v2", "@type": "CreateAction", "name": run_v["eng:title"], "identifier": run_v["@id"],
         "instrument": {"@id": "#surrogate_lineage.py"},
         "object": [{"@id": FILES[t]} for t in rel(run_v, "input")] + [{"@id": FILES[P + "model:v2"]}],
         "result": [{"@id": "records/validation-record-v2.jsonld"}],
         "eng:validationTarget": {"@id": FILES[rel(run_v, "validation-target")[0]]},
         "eng:executionEnvironment": {"@id": rel(run_v, "execution-environment")[0]}},
        {"@id": "records/validation-record-v2.jsonld", "@type": "File", "name": vrec["eng:title"],
         "identifier": vrec["@id"], "encodingFormat": "application/ld+json",
         "eng:sha256": R.sha256_file(OUT / "records/validation-record-v2.jsonld"),
         "eng:regimeEvaluation": {"@id": "#regime-evaluation-v2"}},
        {"@id": "#regime-evaluation-v2", "@type": "eng:RegimeEvaluation",
         "eng:bandMin": reg["eng:band"][0], "eng:bandMax": reg["eng:band"][1], "eng:n": reg["eng:n"],
         "eng:median": reg["eng:median"], "eng:p90": reg["eng:p90"], "eng:max": reg["eng:max"],
         "eng:fractionWithin": reg["eng:fractionWithin"], "eng:threshold": reg["eng:threshold"]},
        {"@id": "#training-envelope-v2", "@type": "eng:TrainingEnvelope",
         "eng:parameter": env_re["eng:definition"], "eng:status": env_re["eng:status"],
         "eng:min": env_re["eng:min"], "eng:max": env_re["eng:max"], "eng:unit": env_re["eng:unit"],
         "eng:n": env_re["eng:n"]},
    ]
    for g in graph:
        if g["@id"] == FILES[P + "model:v2"]:
            g["prov:wasRevisionOf"] = {"@id": FILES[P + "model:v1"]}
            g["eng:trainingEnvelope"] = {"@id": "#training-envelope-v2"}
    crate = {"@context": ["https://w3id.org/ro/crate/1.1/context",
                          {"eng": "urn:fca:terms:", "prov": "http://www.w3.org/ns/prov#"}],
             "@graph": graph}
    R.write_json(OUT / "ro-crate-metadata.json", crate)
    return crate


def check(records):
    """Parse the crate and compare its lineage with the canonical records."""
    from rocrate.rocrate import ROCrate
    ix = {r["@id"]: r for r in records}
    crate = ROCrate(str(OUT))
    meta = json.loads((OUT / "ro-crate-metadata.json").read_text())
    graph = {g["@id"]: g for g in meta["@graph"]}
    problems = []
    root = graph["./"]
    if {"@id": PROFILE} not in root["conformsTo"]:
        problems.append("root does not declare the Process Run Crate profile")
    refs = [v["@id"] for g in graph.values() for v in
            [x for val in g.values() for x in (val if isinstance(val, list) else [val]) if isinstance(x, dict)]
            if "@id" in v]
    external = ("https://", "http://", P)
    for ref in refs:
        if ref not in graph and not ref.startswith(external):
            problems.append(f"dangling reference {ref}")
    for g in graph.values():
        if g.get("@type") == "File":
            if R.sha256_file(OUT / g["@id"]) != g["eng:sha256"]:
                problems.append(f"digest mismatch {g['@id']}")
    by_file = {v: k for k, v in FILES.items()}
    rel = lambda r, role: sorted(e["eng:target"] for e in r["eng:relations"] if e["eng:role"] == role)
    t = graph["#run-training-v2"]
    if sorted(by_file[x["@id"]] for x in t["eng:trainingData"]) != rel(ix[P + "run:training-v2"], "training-data"):
        problems.append("training data differ from the canonical records")
    if [by_file[x["@id"]] for x in t["result"]] != [P + "model:v2"]:
        problems.append("training result differs")
    v = graph["#run-validation-v2"]
    if by_file[v["eng:validationTarget"]["@id"]] != rel(ix[P + "run:validation-v2"], "validation-target")[0]:
        problems.append("validation target differs")
    if graph[FILES[P + "model:v2"]]["prov:wasRevisionOf"]["@id"] != FILES[P + "model:v1"] or \
            rel(ix[P + "model:v2"], "revision-of") != [P + "model:v1"]:
        problems.append("revision relation differs")
    if t["eng:executionEnvironment"]["@id"] != rel(ix[P + "run:training-v2"], "execution-environment")[0]:
        problems.append("environment differs")
    canon_env = ix[P + "model:v2"]["eng:trainingEnvelope"]["eng:parameters"]["eng:reynoldsNumber"]
    ce = graph["#training-envelope-v2"]
    if (ce["eng:min"], ce["eng:max"], ce["eng:status"]) != (canon_env["eng:min"], canon_env["eng:max"],
                                                            canon_env["eng:status"]):
        problems.append("training envelope differs")
    canon_reg = ix[P + "validation-record:v2"]["eng:validationEvidence"]["eng:regimeEvaluations"][0]
    cr = graph["#regime-evaluation-v2"]
    if (cr["eng:n"], cr["eng:median"], cr["eng:fractionWithin"]) != (canon_reg["eng:n"], canon_reg["eng:median"],
                                                                     canon_reg["eng:fractionWithin"]):
        problems.append("regime evaluation differs")
    actions = [e for e in crate.get_entities() if e.type == "CreateAction"]
    return {"parsedBy": "ro-crate-py", "entities": len(list(crate.get_entities())), "createActions": len(actions),
            "profile": PROFILE, "problems": problems, "passed": not problems,
            "inherited": ["CreateAction", "object", "result", "instrument", "softwareRequirements", "isBasedOn",
                          "conformsTo", "hasPart", "prov:wasRevisionOf"],
            "extensions": ["eng:trainingData", "eng:validationTarget", "eng:executionEnvironment",
                           "eng:trainingEnvelope", "eng:regimeEvaluation", "eng:sha256"]}


def main():
    records = R.load_records(ROOT / "outputs/step05/canonical_records")
    build(records)
    report = check(records)
    R.write_json(ROOT / "outputs/rocrate/check.json", report)
    print(f"RO-Crate export of surrogate v2: {report['entities']} entities, {report['createActions']} actions, "
          f"consistent with the records: {report['passed']}")
    if not report["passed"]:
        raise SystemExit(report["problems"])


if __name__ == "__main__":
    main()
