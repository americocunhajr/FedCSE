#!/usr/bin/env python3
"""
step02_record_audit.py
======================

Purpose
-------
#3  ESM and Real Vibrations need record-level audits.
    This script audits ONE concrete record from a repository and turns the
    audit into (a) a profile record, (b) a readiness row for Figure 3 and
    (c) a short audit report with the evidence behind every cell.

How it works
------------
The curator fills an "evidence sheet" (JSON) while reading the source:
for each item, a value, a status and WHERE the evidence was found.
For ESM waveforms the script can pre-fill the sheet from the header of the
downloaded ASCII file (--esm-ascii), because ESM headers carry event,
station, processing and licence fields.

Two rules keep the audit honest:
  * a "supported" item without an evidence pointer is downgraded to
    "partial" and reported;
  * the script never overwrites what the curator wrote; header values only
    fill items that are still empty.

Readiness states (Figure 3):  supported / partial / absent / not-assessed.
"absent" means "not found in the source", never "prohibited".

Usage
-----
  # 1. copy a template and fill it while reading the source
  cp templates/esm_evidence_sheet.json my_esm_sheet.json
  # 2. audit (the ESM header pre-fills what it can)
  python step02_record_audit.py --sheet my_esm_sheet.json \
         --esm-ascii path/to/waveform.ASC --files path/to/waveform.ASC
  # 3. Real Vibrations: sheet only (no header parser)
  python step02_record_audit.py --sheet my_rv_sheet.json --files signal.csv

Outputs (in --out, default outputs/step02/<repository>)
-------------------------------------------------------
  record.jsonld   readiness_row.json   audit_report.md   filled_sheet.json

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : October 2026
"""

import argparse
import copy
import json
import re
from pathlib import Path

from fcaprofile import records as R
from fcaprofile import vocabulary as V

# ----------------------------------------------------------------------
# 1. ESM ASCII header -> profile items
# ----------------------------------------------------------------------
# ESM ASCII files start with "KEY: value" lines.  The key names below follow
# the ESM ASCII header format as we understand it.  VERIFY them against a
# file you download: unknown keys are listed in the report, so a renamed key
# is easy to spot.  Each macro aspect lists the keys that document it; the
# aspect is "supported" when all keys are present, "partial" when some are.
ESM_MACRO_KEYS = {
    "system": ["NETWORK", "STATION_CODE", "INSTRUMENT"],
    "domain_of_definition": ["STATION_LATITUDE_DEGREE", "STATION_LONGITUDE_DEGREE",
                             "DATE_TIME_FIRST_SAMPLE_YYYYMMDD_HHMMSS", "DURATION_S"],
    "discretization_or_sampling": ["SAMPLING_INTERVAL_S", "NDATA", "STREAM"],
    "forcing": ["EVENT_ID", "EVENT_LATITUDE_DEGREE", "EVENT_LONGITUDE_DEGREE",
                "EVENT_DEPTH_KM", "MAGNITUDE_W"],
    "quantities": ["UNITS", "DATA_TYPE"],
    "fidelity_and_uncertainty": ["PROCESSING", "FILTER_TYPE", "FILTER_ORDER",
                                 "LOW_CUT_FREQUENCY_HZ", "HIGH_CUT_FREQUENCY_HZ"],
    "regime_or_validity_domain": ["MAGNITUDE_W", "EPICENTRAL_DISTANCE_KM",
                                  "VS30_M/S", "SITE_CLASSIFICATION_EC8"],
    "volume_and_format": ["NDATA", "HEADER_FORMAT"],
}
ESM_EXTENSION_KEYS = {          # the ESM domain extension (namespace "esm")
    "moment_magnitude": "MAGNITUDE_W",
    "epicentral_distance_km": "EPICENTRAL_DISTANCE_KM",
    "vs30_m_per_s": "VS30_M/S",
    "site_class_ec8": "SITE_CLASSIFICATION_EC8",
    "instrument": "INSTRUMENT",
    "filter_low_cut_hz": "LOW_CUT_FREQUENCY_HZ",
    "filter_high_cut_hz": "HIGH_CUT_FREQUENCY_HZ",
}
ESM_OTHER_KEYS = {"license": "DATA_LICENSE", "citation": "DATA_CITATION",
                  "creator": "DATA_CREATOR", "database_version": "DATABASE_VERSION",
                  "event_id": "EVENT_ID", "network": "NETWORK",
                  "station": "STATION_CODE", "stream": "STREAM"}
HEADER_LINE = re.compile(r"^\s*([A-Z0-9_/^.\-]+)\s*:\s*(.*?)\s*$")


def parse_esm_header(path):
    """Read 'KEY: value' lines until the first line that is not a header line."""
    header = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = HEADER_LINE.match(line)
            if not m:
                break
            key, value = m.group(1), m.group(2)
            # Observed ESM export joins an empty DATABASE_VERSION with the next
            # header key. Preserve the empty version; never call DYNA a version.
            if key == "DATABASE_VERSION" and value.startswith("HEADER_FORMAT:"):
                header[key] = ""
                header["HEADER_FORMAT"] = value.split(":", 1)[1].strip()
            else:
                header[key] = value
    return header


def prefill_from_esm(sheet, header, header_file):
    """Fill EMPTY sheet items from the ESM header; return the list of changes."""
    changes, used = [], set()
    where = f"ESM ASCII header of {Path(header_file).name}"
    for aspect, keys in ESM_MACRO_KEYS.items():
        item = sheet["macro"][aspect]
        if item.get("value") not in (None, "", {}) or item["status"] != "not-assessed":
            continue                                   # curator already decided
        present = {k: header[k] for k in keys if header.get(k, "").strip()}
        used.update(keys)
        if present:
            item["value"] = present
            item["status"] = "supported" if len(present) == len(keys) else "partial"
            item["evidence"] = where
        else:
            item["status"] = "absent"
            item["evidence"] = f"{where}: keys {keys} missing"
        changes.append(f"macro.{aspect} -> {item['status']}")

    ext = sheet["domain_extension"]
    for field, key in ESM_EXTENSION_KEYS.items():
        used.add(key)
        if ext["fields"].get(field) in (None, "") and header.get(key, "").strip():
            ext["fields"][field] = header[key]
            changes.append(f"extension.{field}")
    if ext.get("status") == "not-assessed":
        filled = sum(1 for f in ESM_EXTENSION_KEYS if ext["fields"].get(f) not in (None, ""))
        ext["status"] = ("supported" if filled == len(ESM_EXTENSION_KEYS)
                         else "partial" if filled else "absent")
        ext["evidence"] = where

    lic = sheet["rights"]["license"]
    used.update(ESM_OTHER_KEYS.values())
    if not lic.get("value") and header.get("DATA_LICENSE"):
        lic["value"], lic["evidence"] = header["DATA_LICENSE"], where
        lic["status"] = "supported"
        changes.append("rights.license")
    ver = sheet["version"]
    if ver["status"] == "not-assessed" and header.get("DATABASE_VERSION"):
        ver.update(value=header["DATABASE_VERSION"], status="supported", evidence=where)
        changes.append("version")

    unknown = sorted(set(header) - used)
    return changes, unknown


# ----------------------------------------------------------------------
# 2. Rights: map what the licence states to the three Figure 3 rows
# ----------------------------------------------------------------------
# These are READING AIDS for the curator, not legal conclusions.  The script
# only suggests; the sheet keeps whatever the curator decides.
LICENSE_HINTS = {
    "CC-BY-4.0": ("permitted-with-conditions", "permitted-with-conditions"),
    "CC BY 4.0": ("permitted-with-conditions", "permitted-with-conditions"),
    "ODC-BY": ("permitted-with-conditions", "permitted-with-conditions"),
    "CC0": ("permitted", "permitted"),
    "CC-BY-NC-4.0": ("unclear", "permitted-with-conditions"),
    "CC-BY-NC-ND-4.0": ("unclear", "restricted"),
}

RIGHTS_TO_READINESS = {"permitted": "supported", "permitted-with-conditions": "supported",
                       "unclear": "partial", "restricted": "absent",
                       "unknown": "absent", "not-assessed": "not-assessed"}


def license_hint(license_text):
    key = (license_text or "").strip().upper().replace("_", "-")
    for name, hint in LICENSE_HINTS.items():
        if name.upper() in key:
            return hint
    return None


# ----------------------------------------------------------------------
# 3. Fixity: did we verify the bits, or only fingerprint our own copy?
# ----------------------------------------------------------------------
def fixity_status(sheet, files):
    """supported    : computed checksum equals one PUBLISHED by the source
       partial      : we computed a checksum, the source publishes none
       not-assessed : no file inspected"""
    if not files:
        return "not-assessed", []
    published = {k: v.lower() for k, v in sheet.get("published_checksums", {}).items()}
    rows, all_match, any_published = [], True, False
    for f in files:
        digest = R.sha256_file(f)
        pub = published.get(Path(f).name)
        any_published |= pub is not None
        all_match &= (pub == digest)
        rows.append({"file": Path(f).name, "sha256": digest,
                     "published": pub, "match": pub == digest if pub else None})
    if any_published and all_match:
        return "supported", rows
    return "partial", rows


# ----------------------------------------------------------------------
# 4. Turn the sheet into a readiness row and a record
# ----------------------------------------------------------------------
def enforce_evidence(sheet):
    """'supported' needs a pointer to its evidence; otherwise downgrade."""
    warnings = []

    def check(item, label):
        if item.get("status") == "supported" and not item.get("evidence"):
            item["status"] = "partial"
            warnings.append(f"{label}: 'supported' without evidence -> 'partial'")

    for label in ("identity", "version"):
        check(sheet[label], label)
    check(sheet["rights"]["license"], "rights.license")
    for label in ("training_use", "redistribution"):
        item = sheet["rights"][label]
        if item["value"] in ("permitted", "permitted-with-conditions") and (
                not item.get("evidence") or item.get("needs_review")):
            item["value"] = "unclear"
            warnings.append(f"rights.{label}: unsupported/unreviewed permission downgraded to unclear")
    for aspect, item in sheet["macro"].items():
        check(item, f"macro.{aspect}")
    check(sheet["domain_extension"], "domain_extension")
    return warnings


def readiness_row(sheet, fixity):
    macro = sheet["macro"]
    n_sup = sum(1 for a in V.MACRO_ASPECTS if macro[a]["status"] == "supported")
    n_par = sum(1 for a in V.MACRO_ASPECTS if macro[a]["status"] == "partial")
    n_assessed = sum(1 for a in V.MACRO_ASPECTS if macro[a]["status"] != "not-assessed")
    rights = sheet["rights"]
    ev = sheet["evidence"]
    return {
        "repository": sheet["repository"],
        "record_id": sheet["record_id"],
        "case": sheet.get("case", "lightweight"),
        "data_origin": macro["data_origin"].get("value"),
        "cells": {
            "identity": sheet["identity"]["status"],
            "version": sheet["version"]["status"],
            "terms_stated": rights["license"].get("status", "absent"),
            "training_use": RIGHTS_TO_READINESS[rights["training_use"]["value"]],
            "redistribution": RIGHTS_TO_READINESS[rights["redistribution"]["value"]],
            "domain_extension": sheet["domain_extension"]["status"],
            "relations": ("supported" if sheet.get("relations")
                          else sheet.get("relations_status", "absent")),
            "fixity": fixity,
            "run_identity": V.evidence_to_readiness(ev["run_identity"]),
            "reproducibility": V.evidence_to_readiness(ev["reproducibility"]),
        },
        "evidence_values": {"run_identity": ev["run_identity"],
                            "reproducibility": ev["reproducibility"]},
        "macro_coverage": {"supported": n_sup, "partial": n_par,
                           "assessed": n_assessed, "total": len(V.MACRO_ASPECTS)},
    }


def build_record(sheet, fixity_rows):
    origin = sheet["macro"]["data_origin"].get("value")
    rec = R.new_record(sheet["record_id"], sheet.get("asset_type", "dataset"),
                       sheet.get("title") or sheet["record_id"],
                       data_origin=origin if origin in V.DATA_ORIGINS else None,
                       repository=sheet["repository"],
                       sourceURL=sheet.get("source_urls", []),
                       identity=sheet["identity"], version=sheet["version"],
                       rights=sheet["rights"],
                       macro={a: sheet["macro"][a] for a in V.MACRO_ASPECTS},
                       domainExtension=sheet["domain_extension"],
                       fixity=fixity_rows)
    for rel in sheet.get("relations", []):
        R.add_relation(rec, rel["role"], rel["target"], rel.get("resolution", "local"),
                       rel.get("note"))
    ev = sheet["evidence"]
    if "not-assessed" not in (ev["run_identity"], ev["reproducibility"]):
        R.set_evidence(rec, ev["run_identity"], ev["reproducibility"],
                       ev.get("kind", "experiment"), ev.get("note"))
    return rec


def write_report(path, sheet, row, warnings, changes, unknown, fixity_rows):
    sym = V.READINESS_SYMBOL
    L = [f"# Record audit: {sheet['repository']}", "",
         f"Record: `{sheet['record_id']}`  ", f"Case: {row['case']}  ",
         f"Sources: {', '.join(sheet.get('source_urls', [])) or '(none listed)'}", "",
         "## Readiness row (Figure 3)", "", "| Row | State |", "|---|---|"]
    for k, v in row["cells"].items():
        L.append(f"| {k} | {sym.get(v, v)} {v} |")
    mc = row["macro_coverage"]
    L += [f"| macro coverage | {mc['supported']} supported + {mc['partial']} partial "
          f"of {mc['total']} ({mc['assessed']} assessed) |", "",
          "## Macro aspects and evidence", "", "| Aspect | State | Evidence |", "|---|---|---|"]
    for a in V.MACRO_ASPECTS:
        it = sheet["macro"][a]
        L.append(f"| {a} | {it['status']} | {it.get('evidence') or '-'} |")
    L += ["", "## Rights (reading aid, not a legal opinion)", ""]
    for k in ("license", "training_use", "redistribution"):
        it = sheet["rights"][k]
        L.append(f"- {k}: {it.get('value')}  ({it.get('evidence') or 'no evidence given'})")
    L += ["", "## Fixity", ""]
    L += [f"- {r['file']}: sha256 {r['sha256']}  published: {r['published'] or 'none'}"
          for r in fixity_rows] or ["- no file inspected"]
    if changes:
        L += ["", "## Pre-filled from the file header", ""] + [f"- {c}" for c in changes]
    if unknown:
        L += ["", "## Header keys not mapped (check the key map)", "",
              ", ".join(unknown)]
    if warnings:
        L += ["", "## Warnings", ""] + [f"- {w}" for w in warnings]
    Path(path).write_text("\n".join(L) + "\n", encoding="utf-8")


# ----------------------------------------------------------------------
# 5. Main
# ----------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sheet", required=True, help="evidence sheet (JSON)")
    ap.add_argument("--esm-ascii", help="ESM waveform ASCII file to pre-fill from")
    ap.add_argument("--files", nargs="*", default=[], help="local files for fixity")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    sheet = json.loads(Path(args.sheet).read_text(encoding="utf-8"))
    sheet = copy.deepcopy({k: v for k, v in sheet.items() if not k.startswith("_")})
    changes, unknown = [], []
    if args.esm_ascii:
        header = parse_esm_header(args.esm_ascii)
        print(f"ESM header: {len(header)} keys read")
        changes, unknown = prefill_from_esm(sheet, header, args.esm_ascii)

    hint = license_hint(sheet["rights"]["license"].get("value"))
    for i, k in enumerate(("training_use", "redistribution")):
        it = sheet["rights"][k]
        if hint and it["value"] == "not-assessed":
            it["value"] = hint[i]
            it["evidence"] = f"suggested from licence '{sheet['rights']['license']['value']}'; review"
            it["needs_review"] = True
            changes.append(f"rights.{k} (licence hint, review)")

    warnings = enforce_evidence(sheet)
    fixity, fixity_rows = fixity_status(sheet, args.files)
    row = readiness_row(sheet, fixity)
    rec = build_record(sheet, fixity_rows)

    slug = re.sub(r"[^A-Za-z0-9]+", "_", sheet["repository"]).strip("_").lower()
    out = Path(args.out or f"outputs/step02/{slug}")
    R.write_json(out / "record.jsonld", rec)
    R.write_json(out / "readiness_row.json", row)
    R.write_json(out / "filled_sheet.json", sheet)
    write_report(out / "audit_report.md", sheet, row, warnings, changes, unknown, fixity_rows)

    print(f"readiness: " + "  ".join(f"{k}={V.READINESS_SYMBOL.get(v, v)}"
                                       for k, v in row["cells"].items()))
    mc = row["macro_coverage"]
    print(f"macro coverage: {mc['supported']} supported + {mc['partial']} partial / {mc['total']}")
    for w in warnings:
        print("WARNING:", w)
    if unknown:
        print(f"{len(unknown)} header keys not mapped (see audit_report.md)")
    print(f"wrote {out}/record.jsonld, readiness_row.json, audit_report.md")


if __name__ == "__main__":
    main()
