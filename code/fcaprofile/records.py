"""
fcaprofile.records
==================

Build, check and save profile records as JSON-LD, plus two utilities that
every audit needs: file checksums and a snapshot of the software
environment.

Record layout (kept deliberately flat and readable)
---------------------------------------------------
{
  "@context": {...},
  "@id": "urn:fca:wh:trained-model:lti-n6",
  "@type": "eng:trained-model",
  "dcterms:conformsTo": "<profile IRI>",
  "eng:profileVersion": "0.7.0",
  "eng:title": "...",
  "eng:dataOrigin": "experiment",          # datasets only
  "eng:relations": [ {"eng:role": "generated-by",
                      "eng:target": "urn:...",
                      "eng:resolution": "local" | "persistent" | "unresolved",
                      "eng:note": "..."} ],
  "eng:evidence": {"eng:runIdentity": "...", "eng:reproducibility": "..."},
  ... any other "eng:" fields ...
}

"resolution" separates three situations the manuscript mixes up:
  persistent  -- the target has a PID that resolves (DOI, Handle, ...)
  local       -- the target exists only inside this annotation graph
  unresolved  -- the target is known to exist but cannot be identified

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : October 2026
"""

import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path

from . import vocabulary as V

RESOLUTIONS = ("persistent", "local", "unresolved")


# ----------------------------------------------------------------------
# Small utilities
# ----------------------------------------------------------------------
def utc_now():
    """Timestamp in ISO 8601, UTC, second precision."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def sha256_file(path, chunk_bytes=1 << 20):
    """SHA-256 of a file, streamed in 1 MiB chunks (works for large archives)."""
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk_bytes), b""):
            digest.update(block)
    return digest.hexdigest()


def sha256_bytes(data: bytes):
    return hashlib.sha256(data).hexdigest()


def capture_environment(packages=("numpy", "scipy", "matplotlib")):
    """Snapshot of the software environment, for an execution-environment record.

    Records the interpreter, the operating system and the version of every
    listed package ("not installed" when absent).
    """
    versions = {}
    for name in packages:
        try:
            versions[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            versions[name] = "not installed"
    return {
        "python": sys.version.split()[0],
        "implementation": platform.python_implementation(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "packages": versions,
        "captured_at": utc_now(),
    }


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


# ----------------------------------------------------------------------
# Building records
# ----------------------------------------------------------------------
def new_record(record_id, asset_type, title, data_origin=None, **fields):
    """Create a record skeleton.

    Parameters
    ----------
    record_id   : URN or PID of the asset (e.g. "urn:fca:wh:dataset")
    asset_type  : one of vocabulary.ASSET_TYPES
    title       : short human-readable name
    data_origin : one of vocabulary.DATA_ORIGINS (mandatory for datasets)
    fields      : extra keys; written as "eng:<key>" unless they contain ':'
    """
    V.check_term(asset_type, V.ASSET_TYPES, "asset type")
    rec = {
        "@context": V.JSONLD_CONTEXT,
        "@id": record_id,
        "@type": f"eng:{asset_type}",
        "dcterms:conformsTo": V.PROFILE_IRI,
        "eng:profileVersion": V.PROFILE_VERSION,
        "eng:title": title,
        "eng:relations": [],
    }
    if data_origin is not None:
        rec["eng:dataOrigin"] = V.check_term(data_origin, V.DATA_ORIGINS, "data origin")
    for key, value in fields.items():
        rec[key if ":" in key else f"eng:{key}"] = value
    return rec


def asset_type_of(record):
    return record["@type"].split(":", 1)[1]


def add_relation(record, role, target_id, resolution="local", note=None):
    """Append one typed relation to `record` (source = this record)."""
    V.check_term(role, tuple(V.ROLES), "relation role")
    V.check_term(resolution, RESOLUTIONS, "resolution")
    rel = {"eng:role": role, "eng:target": target_id, "eng:resolution": resolution}
    if note:
        rel["eng:note"] = note
    record["eng:relations"].append(rel)
    return record


def set_evidence(record, run_identity, reproducibility, kind="simulation", note=None):
    """Attach the two-axis execution/acquisition evidence to a run record.

    kind = "simulation" uses replayable/reconstructable;
    kind = "experiment" uses repeatable/described;
    kind = "field-monitoring" uses reprocessable/described.
    """
    V.check_term(run_identity, V.EVIDENCE_RUN_IDENTITY, "run identity")
    V.check_term(kind, tuple(V.EVIDENCE_KINDS), "evidence kind")
    V.check_term(reproducibility, V.EVIDENCE_KINDS[kind], f"reproducibility ({kind})")
    record["eng:evidence"] = {"eng:kind": kind,
                              "eng:runIdentity": run_identity,
                              "eng:reproducibility": reproducibility}
    if note:
        record["eng:evidence"]["eng:note"] = note
    return record


# ----------------------------------------------------------------------
# Checking records
# ----------------------------------------------------------------------
def validate_records(records):
    """Structural checks over a set of records. Returns a list of messages.

    Checks:
      * controlled asset type and data origin (origin mandatory for datasets)
      * every role is controlled, and source/target types are allowed
      * every "local" target exists inside the record set
    Scientific correctness is NOT checked here (that is the curator's job).
    """
    issues = []
    index = {r["@id"]: r for r in records if isinstance(r.get('@id'),str)}
    if len(index)!=len(records): issues.append('missing or duplicate @id')
    for rec in records:
        rid = rec.get("@id", "<no id>")
        try:
            atype = asset_type_of(rec)
        except (KeyError, IndexError, AttributeError, TypeError):
            issues.append(f"{rid}: missing or malformed @type")
            continue
        if atype not in V.ASSET_TYPES:
            issues.append(f"{rid}: unknown asset type '{atype}'")
        if rec.get('eng:profileVersion')!=V.PROFILE_VERSION:
            issues.append(f'{rid}: incorrect profile version')
        if rec.get('dcterms:conformsTo')!=V.PROFILE_IRI:
            issues.append(f'{rid}: incorrect profile target')
        if len([x for x in rec.get('eng:relations',[]) if x.get('eng:role')=='generated-by'])>1:
            issues.append(f'{rid}: generated-by is functional')
        ev=rec.get('eng:evidence',{})
        if ev and ev.get('eng:runIdentity') not in V.EVIDENCE_RUN_IDENTITY:
            issues.append(f'{rid}: invalid run identity')
        if ev:
            if ev.get('eng:kind') not in V.EVIDENCE_KINDS:
                issues.append(f'{rid}: invalid evidence kind')
            elif ev.get('eng:reproducibility') not in V.EVIDENCE_KINDS[ev['eng:kind']]:
                issues.append(f'{rid}: invalid reproducibility for evidence kind')
        # Conditional rule of Table 4: datasets and runs carry two-axis evidence.
        if atype in ('dataset', 'workflow-run') and not ev:
            issues.append(f'{rid}: {atype} without run-identity and reproducibility evidence')
        if atype == "dataset" and rec.get("eng:dataOrigin") not in V.DATA_ORIGINS:
            issues.append(f"{rid}: dataset without a controlled data origin")
        for rel in rec.get("eng:relations", []):
            role = V.ROLES.get(rel.get("eng:role"))
            if role is None:
                issues.append(f"{rid}: uncontrolled role '{rel.get('eng:role')}'")
                continue
            if atype not in role.sources:
                issues.append(f"{rid}: '{role.name}' not allowed from type '{atype}'")
            if not isinstance(rel.get('eng:target'),str) or rel.get('eng:resolution') not in RESOLUTIONS:
                issues.append(f'{rid}: malformed relation target or resolution');continue
            tgt = index.get(rel["eng:target"])
            if rel["eng:resolution"] == "local" and tgt is None:
                issues.append(f"{rid}: local target {rel['eng:target']} not in record set")
            if tgt is not None and asset_type_of(tgt) not in role.targets:
                issues.append(f"{rid}: '{role.name}' cannot point to type "
                              f"'{asset_type_of(tgt)}'")
    return issues


# ----------------------------------------------------------------------
# Saving and loading
# ----------------------------------------------------------------------
def record_filename(record_id):
    """Turn 'urn:fca:wh:trained-model' into 'wh__trained-model.jsonld'."""
    stem = record_id.split("urn:fca:", 1)[-1]
    for ch in ":/#?":
        stem = stem.replace(ch, "__")
    return f"{stem}.jsonld"


def save_records(records, out_dir):
    out_dir = Path(out_dir)
    paths = [write_json(out_dir / record_filename(r["@id"]), r) for r in records]
    return paths


def load_records(in_dir):
    return [json.loads(p.read_text(encoding="utf-8"))
            for p in sorted(Path(in_dir).glob("*.jsonld"))]
