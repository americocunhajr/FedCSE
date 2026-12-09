"""
tests/fixtures_v08.py -- synthetic v0.8 records for adversarial and query tests.

The fixtures are separate from the canonical scientific records: tests
mutate copies of these, never the audited records.

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : December 2026
"""
import copy
import hashlib
import tempfile
from pathlib import Path

from fcaprofile import envelope as E
from fcaprofile import records as R
from fcaprofile import vocabulary as V

NS = "urn:dce:domain-extension:pde-surrogate:0.2"
X = "urn:fix:"


def _governance(rec, version="1.0.0"):
    rec["@context"] = dict(V.JSONLD_CONTEXT)
    rec["dcterms:conformsTo"] = V.PROFILE_IRI
    rec["eng:profileVersion"] = V.PROFILE_VERSION
    rec["eng:assetType"] = R.asset_type_of(rec)
    rec["eng:steward"] = [{"schema:name": "Fixture Steward"}]
    rec["eng:identity"] = {"eng:mode": "local-annotation", "eng:assetUri": rec["@id"], "eng:strength": "annotation"}
    rec["eng:versionLifecycle"] = {"eng:status": "versioned-active", "eng:version": version}
    use = lambda act: {"eng:activity": act, "eng:status": "conditional-permission", "eng:conditions": ["attribution"],
                       "eng:interpretation": {"eng:status": "source-statement", "eng:reason": "fixture"}}
    rec["eng:accessAndTerms"] = {"eng:visibility": "public", "eng:termsStatus": "explicit-license",
                                 "eng:license": "https://creativecommons.org/licenses/by/4.0/",
                                 "eng:trainingUse": "conditional-permission", "eng:redistribution": "conditional-permission",
                                 "eng:sourceTerms": {"eng:termsStatus": "explicit-license"},
                                 "eng:useAssessments": [use("model-training"), use("redistribution")]}
    rec.setdefault("eng:macro", {k: {"status": "unknown", "value": None} for k in V.MACRO_ASPECTS})
    return rec


def _file(tmp, name, payload):
    path = Path(tmp) / name
    path.write_bytes(payload)
    return {"eng:status": "checksum-verified", "eng:checksumAlgorithm": "SHA-256",
            "eng:checksumValue": hashlib.sha256(payload).hexdigest(), "eng:localFile": name,
            "eng:verification": {"eng:method": "fixture digest", "eng:verifiedBy": "test"}}


def lineage(errors=(0.01,) * 9 + (0.05,), extra_dataset=False):
    """A minimal valid lineage: two training datasets, run, model, validation."""
    tmp = tempfile.mkdtemp()
    reg = E.load_registry()
    ext = reg[NS]
    recs = []
    env = _governance(R.new_record(X + "env", "execution-environment", "env"))
    recs.append(env)
    sim = _governance(R.new_record(X + "sim", "workflow-run", "simulation run", runKind="simulation"))
    R.set_evidence(sim, "asserted", "replayable")
    recs.append(sim)
    for name, (lo, hi) in (("a", (10.0, 25.0)), ("b", (25.0, 50.0))):
        d = _governance(R.new_record(X + f"data:{name}", "dataset", f"data {name}", data_origin="simulation"))
        R.add_relation(d, "generated-by", sim["@id"])
        R.set_evidence(d, "asserted", "replayable")
        d["eng:parameters"] = {"eng:reynoldsNumber": E.dataset_parameter(NS, "reynoldsNumber",
                                                                         ext["parameters"]["reynoldsNumber"], [lo, hi])}
        d["eng:domainExtension"] = {"eng:namespace": NS}
        d["eng:integrity"] = _file(tmp, f"{name}.bin", f"data {name}".encode())
        recs.append(d)
    run = _governance(R.new_record(X + "train", "workflow-run", "training run", runKind="training"))
    R.add_relation(run, "training-data", X + "data:a")
    R.add_relation(run, "training-data", X + "data:b")
    R.add_relation(run, "execution-environment", env["@id"])
    R.set_evidence(run, "asserted", "replayable")
    recs.append(run)
    model = _governance(R.new_record(X + "model", "trained-model", "model", parameterFile="model.bin"))
    R.add_relation(model, "generated-by", run["@id"])
    model["eng:domainExtension"] = {"eng:namespace": NS}
    model["eng:integrity"] = _file(tmp, "model.bin", b"weights")
    recs.append(model)
    vrun = _governance(R.new_record(X + "vrun", "workflow-run", "validation run", runKind="validation"))
    R.add_relation(vrun, "validation-target", model["@id"])
    R.add_relation(vrun, "input", X + "data:b")
    R.set_evidence(vrun, "asserted", "replayable")
    recs.append(vrun)
    vrec = _governance(R.new_record(X + "vrec", "validation-record", "validation record"))
    R.add_relation(vrec, "generated-by", vrun["@id"])
    vrec["eng:validationEvidence"] = {
        "eng:metric": {"eng:name": "relative L2 error"},
        "eng:regimeEvaluations": [{"eng:parameter": "eng:reynoldsNumber", "eng:band": [30.0, 45.0],
                                   "eng:n": len(errors), "eng:sampleErrors": list(errors)}]}
    recs.append(vrec)
    index = {r["@id"]: r for r in recs}
    model["eng:trainingEnvelope"] = E.inherit(model, index, reg)
    return recs, tmp, reg


def by_id(recs):
    return {r["@id"]: r for r in recs}


def clone(recs):
    return copy.deepcopy(recs)
