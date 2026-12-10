#!/usr/bin/env python3
"""
federation_lineage.py
=====================

Local multi-provider proof of concept: the Burgers lineage distributed over
three logically separate providers, each a local HTTP service with its own
storage representation and adapter.  A scientific reuse decision (CQ7 and
CQ8) needs records from all three.

  Provider A  simulation run, solver output, training splits, environment
              storage: SQLite rows (records table + parameters table)
  Provider B  training runs and trained surrogates (with a cached copy of the
              inherited training envelope)
              storage: nested Python documents with provider-specific keys
  Provider C  test split, validation runs and validation records
              storage: JSON-lines file on disk

Adapter contract (every provider, profile v0.8, interface v0.6):
  GET /info                         provider, profileVersion, interfaceVersion,
                                    authoritative identifiers
  GET /records/<quoted id>          one profile record, or 404
  GET /records?type=<asset type>    identifiers of that type
  GET /records?role=<r>&target=<id> identifiers of records with that relation
  Required properties of a validation record: eng:validationEvidence with
  eng:metric and eng:regimeEvaluations holding eng:band, eng:n and either
  eng:sampleErrors or (eng:threshold, eng:fractionWithin).

Client steps for CQ7/CQ8: provider discovery, dispatch, model resolution,
remote training-data traversal, training-envelope assessment (rule TE1),
remote validation-record resolution, the accuracy requirement, and the
consolidation of answers with reasons and diagnostics.  The distributed
answer is compared with the central evaluation.

Failure scenarios: provider unavailable (training data, validation),
removed record, superseded record, stale cached envelope, conflicting copies
of one identifier, adapter omission of a required property, unsupported
profile version.  A search that could not consult every provider is reported
as incomplete; it is never presented as a complete search without matches.
Absent evidence is never inferred from an unavailable provider.

This is not an institutional deployment: the providers run on one machine
under one author.  Independent adapters and real governance are future work.

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : December 2026
"""

import copy
import json
import sqlite3
import tempfile
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from fcaprofile import envelope as E
from fcaprofile import records as R
from fcaprofile import vocabulary as V
from fcaprofile.logic import TV, Interval, accuracy, covers, tv_and

ROOT = Path(__file__).resolve().parent
P = "urn:fca:burgers:"
BAND = [30.0, 45.0]
REQ = {"threshold": 0.02, "minFraction": 0.90, "metric": "relative L2 error"}
NS = "urn:dce:domain-extension:pde-surrogate:0.2"
PARTITION = {
    "A": [P + x for x in ("environment", "run:simulation", "dataset:solver-output", "dataset:train-a", "dataset:train-b")],
    "B": [P + x for x in ("run:training-v1", "run:training-v2", "model:v1", "model:v2")],
    "C": [P + x for x in ("dataset:test", "run:validation-v1", "run:validation-v2",
                          "validation-record:v1", "validation-record:v2")],
}


# ======================================================================
# Storage representations and adapters
# ======================================================================
class StoreA:
    """SQLite rows; parameters in their own table."""

    def __init__(self, records):
        self.db = sqlite3.connect(":memory:", check_same_thread=False)
        self.db.execute("create table rec (id text, type text, version text, body text)")
        self.db.execute("create table par (id text, name text, body text)")
        for r in records:
            r = copy.deepcopy(r)
            params = r.pop("eng:parameters", {})
            self.db.execute("insert into rec values (?,?,?,?)", (r["@id"], r["eng:assetType"],
                            (r.get("eng:versionLifecycle") or {}).get("eng:version"), json.dumps(r)))
            for k, v in params.items():
                self.db.execute("insert into par values (?,?,?)", (r["@id"], k, json.dumps(v)))

    def get(self, rid):
        row = self.db.execute("select body from rec where id=?", (rid,)).fetchone()
        if not row:
            return None
        rec = json.loads(row[0])
        pars = self.db.execute("select name, body from par where id=?", (rid,)).fetchall()
        if pars:
            rec["eng:parameters"] = {k: json.loads(b) for k, b in pars}
        return rec

    def ids(self):
        return [x[0] for x in self.db.execute("select id from rec")]


class StoreB:
    """Nested documents with provider keys; adapter maps them back."""

    def __init__(self, records):
        self.docs = {}
        for r in records:
            r = copy.deepcopy(r)
            self.docs[r["@id"]] = {"kind": r.pop("eng:assetType"), "links": r.pop("eng:relations"),
                                   "cache": {"training_envelope": r.pop("eng:trainingEnvelope", None)}, "rest": r}

    def get(self, rid):
        d = self.docs.get(rid)
        if d is None:
            return None
        rec = copy.deepcopy(d["rest"])
        rec.update({"eng:assetType": d["kind"], "eng:relations": copy.deepcopy(d["links"])})
        if d["cache"]["training_envelope"] is not None:
            rec["eng:trainingEnvelope"] = copy.deepcopy(d["cache"]["training_envelope"])
        return rec

    def ids(self):
        return list(self.docs)


class StoreC:
    """JSON-lines file on disk with renamed keys."""

    def __init__(self, records, omit=()):
        self.path = Path(tempfile.mkdtemp()) / "provider_c.jsonl"
        self.omit = omit
        with self.path.open("w") as fh:
            for r in records:
                fh.write(json.dumps({"identifier": r["@id"], "payload": r}) + "\n")

    def _all(self):
        return [json.loads(x) for x in self.path.read_text().splitlines() if x.strip()]

    def get(self, rid):
        for row in self._all():
            if row["identifier"] == rid:
                rec = row["payload"]
                for key in self.omit:                     # adapter defect injected by a scenario
                    for g in rec.get("eng:validationEvidence", {}).get("eng:regimeEvaluations", []):
                        g.pop(key, None)
                return rec
        return None

    def ids(self):
        return [r["identifier"] for r in self._all()]


# ======================================================================
# HTTP services
# ======================================================================
def serve(name, store, info):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _send(self, code, obj):
            body = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            u = urllib.parse.urlparse(self.path)
            if u.path == "/info":
                return self._send(200, info)
            if u.path.startswith("/records/"):
                rec = store.get(urllib.parse.unquote(u.path[len("/records/"):]))
                return self._send(200, rec) if rec else self._send(404, {"error": "not found"})
            if u.path == "/records":
                q = urllib.parse.parse_qs(u.query)
                out = []
                for rid in store.ids():
                    rec = store.get(rid)
                    if "type" in q and rec.get("eng:assetType") != q["type"][0]:
                        continue
                    if "role" in q and not any(e["eng:role"] == q["role"][0] and e["eng:target"] == q["target"][0]
                                               for e in rec.get("eng:relations", [])):
                        continue
                    out.append(rid)
                return self._send(200, out)
            return self._send(404, {"error": "unknown path"})

    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


# ======================================================================
# Registry and client
# ======================================================================
class Registry:
    def __init__(self, providers):
        self.providers = providers          # name -> {"url", "prefixes"}

    def authoritative(self, rid):
        return [n for n, p in self.providers.items() if any(rid == x or rid.startswith(x) for x in p["prefixes"])]


def verify_response(registry, provider, record):
    """A response counts only if a registered provider is authoritative for the id."""
    if provider not in registry.providers:
        return False, f"provider {provider!r} is not registered"
    if provider not in registry.authoritative(record.get("@id", "")):
        return False, f"provider {provider!r} is not authorized for {record.get('@id')}"
    return True, ""


def _get(url, timeout=2.0):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return 200, json.loads(resp.read())
    except urllib.error.HTTPError as e:
        return e.code, None
    except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
        return None, str(e)


class Client:
    def __init__(self, registry):
        self.reg = registry
        self.diag = []
        self.available = {}

    def discover(self):
        for name, p in self.reg.providers.items():
            code, info = _get(p["url"] + "/info")
            if code != 200:
                self.diag.append({"code": "provider-unavailable", "provider": name})
                continue
            if info.get("profileVersion") != V.PROFILE_VERSION:
                self.diag.append({"code": "unsupported-profile-version", "provider": name,
                                  "version": info.get("profileVersion")})
                continue
            self.available[name] = p["url"]

    def resolve(self, rid, pinned=None):
        """Return (record or None, reason)."""
        names = self.reg.authoritative(rid)
        if not names:
            return None, "no registered provider is authoritative"
        got = []
        for n in names:
            if n not in self.available:
                self.diag.append({"code": "unresolved-provider-unavailable", "record": rid, "provider": n})
                continue
            code, rec = _get(self.available[n] + "/records/" + urllib.parse.quote(rid, safe=""))
            if code == 404:
                self.diag.append({"code": "record-removed", "record": rid, "provider": n})
                continue
            if code != 200 or rec is None:
                self.diag.append({"code": "unresolved-provider-error", "record": rid, "provider": n})
                continue
            ok, why = verify_response(self.reg, n, rec)
            if not ok:
                self.diag.append({"code": "unverified-response", "record": rid, "reason": why})
                continue
            got.append(rec)
        if not got:
            return None, "unresolved"
        if any(json.dumps(g, sort_keys=True) != json.dumps(got[0], sort_keys=True) for g in got[1:]):
            self.diag.append({"code": "conflicting-copies", "record": rid})
            return None, "conflicting copies of one identifier"
        rec = got[0]
        version = (rec.get("eng:versionLifecycle") or {}).get("eng:version")
        status = (rec.get("eng:versionLifecycle") or {}).get("eng:status")
        if (pinned and version != pinned) or status == "versioned-superseded":
            self.diag.append({"code": "record-superseded", "record": rid, "pinned": pinned, "found": version})
            return None, "superseded version"
        return rec, ""

    def list(self, provider_filter):
        ids = []
        for n, url in self.available.items():
            code, out = _get(url + "/records?" + urllib.parse.urlencode(provider_filter))
            if code == 200:
                ids += out
        return sorted(set(ids))

    def evaluate(self):
        """CQ7 and CQ8 across providers; returns answers and diagnostics."""
        self.discover()
        answers = {"CQ7": {}, "CQ8": {}}
        details = {}
        for mid in self.list({"type": "trained-model"}):
            model, why = self.resolve(mid)
            if model is None:
                continue
            local = tv_and(TV.TRUE if model.get("eng:assetType") == "trained-model" else TV.FALSE,
                           TV.TRUE if (model.get("eng:domainExtension") or {}).get("eng:namespace") == NS else TV.FALSE)
            index = {mid: model}
            gen = [e for e in model.get("eng:relations", []) if e["eng:role"] == "generated-by"]
            for e in gen:
                run, _ = self.resolve(e["eng:target"], e.get("eng:targetVersion"))
                if run:
                    index[run["@id"]] = run
                    for t in run.get("eng:relations", []):
                        if t["eng:role"] == "training-data":
                            d, _ = self.resolve(t["eng:target"], t.get("eng:targetVersion"))
                            if d:
                                index[d["@id"]] = d
            env = E.inherit(model, index, E.load_registry())
            cached = model.get("eng:trainingEnvelope")
            if cached and json.dumps(cached, sort_keys=True) != json.dumps(env, sort_keys=True):
                self.diag.append({"code": "stale-cached-envelope", "record": mid,
                                  "action": "recomputed from resolved training records"})
            p = env["eng:parameters"].get("eng:reynoldsNumber", {})
            if p.get("eng:status") in ("complete", "partial"):
                kind = "envelope-complete" if p["eng:status"] == "complete" else "envelope-partial"
                env_tv = covers((Interval(p["eng:min"], p["eng:max"]), kind), Interval(*BAND))
            else:
                env_tv = TV.UNKNOWN
            evals, used_validation = [], set()
            for vrun_id in self.list({"role": "validation-target", "target": mid}):
                vrun, _ = self.resolve(vrun_id)
                if not vrun:
                    continue
                for vid in self.list({"role": "generated-by", "target": vrun_id}):
                    vrec, _ = self.resolve(vid)
                    if not vrec:
                        continue
                    ev = vrec.get("eng:validationEvidence", {})
                    for g in ev.get("eng:regimeEvaluations", []):
                        if "eng:sampleErrors" not in g and "eng:fractionWithin" not in g:
                            self.diag.append({"code": "adapter-omitted-required-property", "record": vid,
                                              "property": "eng:sampleErrors / eng:fractionWithin"})
                        evals.append({"band": g.get("eng:band"), "metric": ev.get("eng:metric", {}).get("eng:name"),
                                      "n": g.get("eng:n"), "sampleErrors": g.get("eng:sampleErrors"),
                                      "threshold": g.get("eng:threshold"), "fractionWithin": g.get("eng:fractionWithin")})
                    used_validation.add(vid)
            acc_tv, acc_why, frac = accuracy(evals, BAND, REQ["threshold"], REQ["minFraction"], REQ["metric"])
            cq7, cq8 = tv_and(local, env_tv), tv_and(local, env_tv, acc_tv)
            answers["CQ7"][mid], answers["CQ8"][mid] = cq7.outcome, cq8.outcome
            details[mid] = {"envelope": env["eng:status"], "envelopeRe": [p.get("eng:min"), p.get("eng:max")],
                            "accuracy": acc_why, "fraction": frac,
                            "providersUsed": sorted({n for rid in list(index) + sorted(used_validation)
                                                     for n in self.reg.authoritative(rid)})}
        complete = len(self.available) == len(self.reg.providers) and not any(
            d["code"].startswith(("unresolved", "provider", "unsupported", "record-removed", "conflicting",
                                  "record-superseded", "unverified", "adapter")) for d in self.diag)
        return {"answers": answers, "details": details, "diagnostics": self.diag, "searchComplete": complete}


# ======================================================================
# Scenarios
# ======================================================================
def start(records, scenario):
    index = {r["@id"]: r for r in records}
    part = {k: [copy.deepcopy(index[i]) for i in v] for k, v in PARTITION.items()}
    info = lambda n: {"provider": n, "profileVersion": V.PROFILE_VERSION, "interfaceVersion": V.INTERFACE_VERSION,
                      "authoritative": PARTITION[n]}
    infos = {n: info(n) for n in PARTITION}
    prefixes = {n: list(PARTITION[n]) for n in PARTITION}
    omit = ()
    if scenario == "removed":
        part["A"] = [r for r in part["A"] if r["@id"] != P + "dataset:train-b"]
    if scenario == "superseded":
        for r in part["B"]:
            for e in r["eng:relations"]:
                if e["eng:role"] == "training-data":
                    e["eng:targetVersion"] = "1.0.0"
        for r in part["A"]:
            if r["@id"] == P + "dataset:train-a":
                r["eng:versionLifecycle"] = {"eng:status": "versioned-active", "eng:version": "1.1.0"}
    if scenario == "stale":
        for r in part["B"]:
            if r["@id"] == P + "model:v2":
                r["eng:trainingEnvelope"]["eng:parameters"]["eng:reynoldsNumber"]["eng:max"] = 60.0
    if scenario == "conflict":
        twin = copy.deepcopy(index[P + "dataset:train-a"])
        twin["eng:title"] = "a different record under the same identifier"
        part["C"].append(twin)
        prefixes["C"].append(P + "dataset:train-a")
    if scenario == "omission":
        omit = ("eng:sampleErrors", "eng:fractionWithin")
    if scenario == "profile-version":
        infos["B"]["profileVersion"] = "0.6.0"
    stores = {"A": StoreA(part["A"]), "B": StoreB(part["B"]), "C": StoreC(part["C"], omit)}
    down = {"training-provider-down": "A", "validation-provider-down": "C"}.get(scenario)
    servers, urls = [], {}
    for n, st in stores.items():
        if n == down:
            urls[n] = "http://127.0.0.1:9"                     # nothing listens there
            continue
        srv = serve(n, st, infos[n])
        servers.append(srv)
        urls[n] = f"http://127.0.0.1:{srv.server_address[1]}"
    reg = Registry({n: {"url": urls[n], "prefixes": prefixes[n]} for n in stores})
    return reg, servers


# Expected answers (CQ7 v1, CQ7 v2, CQ8 v1, CQ8 v2, searchComplete, diagnostic).
# Kleene conjunction: an available FALSE clause decides a non-match even when
# another clause is undecided; a partial envelope that already contains the
# band decides a match, because unresolved training records can only widen it.
EXPECTED = {
    "all-available": ("non-match", "match", "non-match", "non-match", True, None),
    "training-provider-down": ("indeterminate", "indeterminate", "non-match", "non-match", False,
                               "provider-unavailable"),
    "validation-provider-down": ("non-match", "match", "non-match", "indeterminate", False, "provider-unavailable"),
    "removed": ("non-match", "indeterminate", "non-match", "non-match", False, "record-removed"),
    "superseded": ("indeterminate", "match", "non-match", "non-match", False, "record-superseded"),
    "stale": ("non-match", "match", "non-match", "non-match", True, "stale-cached-envelope"),
    "conflict": ("indeterminate", "match", "non-match", "non-match", False, "conflicting-copies"),
    "omission": ("non-match", "match", "non-match", "indeterminate", False, "adapter-omitted-required-property"),
    "profile-version": (None, None, None, None, False, "unsupported-profile-version"),
}


def run_scenario(records, scenario):
    reg, servers = start(records, scenario)
    try:
        out = Client(reg).evaluate()
    finally:
        for s in servers:
            s.shutdown()
            s.server_close()
    a = out["answers"]
    got = (a["CQ7"].get(P + "model:v1"), a["CQ7"].get(P + "model:v2"), a["CQ8"].get(P + "model:v1"),
           a["CQ8"].get(P + "model:v2"), out["searchComplete"])
    exp = EXPECTED[scenario]
    codes = {d["code"] for d in out["diagnostics"]}
    ok = got == exp[:5] and (exp[5] is None or exp[5] in codes) and (exp[5] is not None or not codes)
    return {"scenario": scenario, "expected": list(exp), "got": list(got), "diagnostics": out["diagnostics"],
            "details": out["details"], "passed": ok}


def main():
    records = [r for r in R.load_records(ROOT / "outputs/step05/canonical_records") if r["@id"].startswith(P)]
    central = {(r["query"], o["id"]): o["outcome"]
               for r in json.loads((ROOT / "outputs/step06/query_results.json").read_text())["results"]
               if r["world"] == "open" for o in r["outcomes"]}
    results = [run_scenario(records, s) for s in EXPECTED]
    base = results[0]
    agree = all(base["got"][k] == central[(q, P + f"model:{m}")]
                for k, (q, m) in enumerate((("CQ7", "v1"), ("CQ7", "v2"), ("CQ8", "v1"), ("CQ8", "v2"))))
    cross = sorted(set(base["details"][P + "model:v2"]["providersUsed"]))
    out = {"providers": {k: len(v) for k, v in PARTITION.items()}, "transport": "HTTP on 127.0.0.1",
           "storage": {"A": "SQLite rows", "B": "nested documents", "C": "JSON-lines file"},
           "agreesWithCentral": agree, "crossProviderDecision": cross, "scenarios": results,
           "allScenariosPassed": all(r["passed"] for r in results),
           "scope": "local multi-provider proof of concept; one machine, one author; not an institutional deployment"}
    R.write_json(ROOT / "outputs/federation/lineage_federation.json", out)
    print(f"Three-provider lineage: agrees with central {agree}; decision uses providers {cross}; "
          f"{sum(r['passed'] for r in results)}/{len(results)} scenarios as expected")
    if not (agree and out["allScenariosPassed"]):
        for r in results:
            if not r["passed"]:
                print("  FAILED", r["scenario"], r["got"], [d["code"] for d in r["diagnostics"]])
        raise SystemExit(1)


if __name__ == "__main__":
    main()
