"""
fcaprofile/schema_v08.py
========================

JSON Schema (draft 2020-12) of profile v0.8, generated from the controlled
vocabularies so that the schema and the code cannot drift.  It covers the
structural category; semantic rules that need several fields or several
records are in conformance.py.

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : December 2026
"""

from . import records as R
from . import vocabulary as V
from .audit_gates import macro_schema

NONEMPTY = {"type": "string", "minLength": 1, "pattern": r"\S"}


def build_schema():
    relation = {"type": "object", "required": ["eng:role", "eng:target", "eng:resolution"],
                "properties": {"eng:role": {"enum": [k for k, v in V.ROLES.items() if v.canonical]},
                               "eng:target": NONEMPTY, "eng:resolution": {"enum": list(R.RESOLUTIONS)},
                               "eng:targetVersion": {"type": "string"}}}
    use = {"type": "object", "required": ["eng:activity", "eng:status", "eng:interpretation"],
           "properties": {"eng:activity": {"enum": list(V.USE_ACTIVITIES)},
                          "eng:status": {"enum": list(V.USE_STATUS)},
                          "eng:conditions": {"type": "array", "items": {"type": "string"}},
                          "eng:interpretation": {"type": "object", "required": ["eng:status"],
                                                 "properties": {"eng:status": {"enum": list(V.INTERPRETATION_STATUS)}}}}}
    integrity = {"type": "object", "required": ["eng:status"],
                 "properties": {"eng:status": {"enum": list(V.INTEGRITY_STATES)},
                                "eng:checksumAlgorithm": {"enum": ["SHA-256", "MD5"]}},
                 "allOf": [{"if": {"properties": {"eng:status": {"const": "checksum-verified"}}},
                            "then": {"required": ["eng:checksumAlgorithm", "eng:checksumValue"]}}]}
    envelope_param = {"type": "object", "required": ["eng:status"],
                      "properties": {"eng:status": {"enum": ["complete", "partial", "unknown", "incompatible"]},
                                     "eng:min": {"type": "number"}, "eng:max": {"type": "number"}}}
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "urn:fca:schema:" + V.PROFILE_VERSION,
        "title": f"Engineering asset profile {V.PROFILE_VERSION}",
        "type": "object",
        "required": ["@context", "@id", "@type", "eng:title", "eng:profileVersion", "dcterms:conformsTo",
                     "eng:relations", "eng:macro", "eng:steward", "eng:accessAndTerms", "eng:versionLifecycle",
                     "eng:identity"],
        "properties": {
            "@context": {"type": ["object", "array"]},
            "@id": {**NONEMPTY, "pattern": r"^[A-Za-z][A-Za-z0-9+.\-]*:[^\s]+$"},
            "@type": {"enum": ["eng:" + x for x in V.ASSET_TYPES]},
            "eng:title": NONEMPTY,
            "eng:profileVersion": {"const": V.PROFILE_VERSION},
            "dcterms:conformsTo": {"const": V.PROFILE_IRI},
            "eng:relations": {"type": "array", "items": relation},
            "eng:macro": macro_schema(),
            "eng:evidence": {"type": "object", "required": ["eng:kind", "eng:runIdentity", "eng:reproducibility"],
                             "properties": {"eng:kind": {"enum": list(V.EVIDENCE_KINDS)},
                                            "eng:runIdentity": {"enum": list(V.EVIDENCE_RUN_IDENTITY)},
                                            "eng:reproducibility": {"type": "string"}}},
            "eng:accessAndTerms": {"type": "object",
                                   "required": ["eng:visibility", "eng:termsStatus", "eng:trainingUse",
                                                "eng:redistribution", "eng:useAssessments", "eng:sourceTerms"],
                                   "properties": {
                                       "eng:visibility": {"enum": ["public", "authenticated", "restricted", "non-public"]},
                                       "eng:termsStatus": {"enum": ["explicit-license", "rights-unknown",
                                                                    "restricted-terms", "non-reusable", "explicit-terms"]},
                                       "eng:trainingUse": {"enum": list(V.USE_STATUS)},
                                       "eng:redistribution": {"enum": list(V.USE_STATUS)},
                                       "eng:useAssessments": {"type": "array", "minItems": 2, "items": use}}},
            "eng:versionLifecycle": {"type": "object", "required": ["eng:status"],
                                     "properties": {"eng:status": {"enum": ["versioned-active", "versioned-deprecated",
                                                                            "versioned-superseded", "withdrawn",
                                                                            "legacy-unversioned", "unknown"]}},
                                     "allOf": [{"if": {"properties": {"eng:status": {"const": "legacy-unversioned"}}},
                                                "then": {"required": ["eng:legacyProxy"]}},
                                               {"if": {"properties": {"eng:status": {"const": "versioned-active"}}},
                                                "then": {"required": ["eng:version"]}}]},
            "eng:identity": {"type": "object", "required": ["eng:mode", "eng:assetUri", "eng:strength"],
                             "properties": {"eng:mode": {"enum": ["direct-pid", "proxy-publication", "local-annotation"]},
                                            "eng:strength": {"enum": ["direct", "proxy", "annotation"]},
                                            "eng:assetUri": NONEMPTY}},
            "eng:integrity": integrity,
            "eng:steward": {"type": "array", "minItems": 1,
                            "items": {"type": "object", "required": ["schema:name"],
                                      "properties": {"schema:name": NONEMPTY}}},
            "eng:originSummary": {"type": "object", "required": ["eng:class", "eng:origins"],
                                  "properties": {"eng:class": {"enum": list(V.ORIGIN_CLASSES)},
                                                 "eng:origins": {"type": "array",
                                                                 "items": {"enum": list(V.DATA_ORIGINS)}}}},
            "eng:dataOrigin": {"enum": list(V.DATA_ORIGINS)},
            "eng:trainingEnvelope": {"type": "object", "required": ["eng:basis", "eng:status", "eng:parameters"],
                                     "properties": {"eng:status": {"enum": ["complete", "partial", "unknown",
                                                                            "complete-with-unknown-parameters"]},
                                                    "eng:parameters": {"type": "object",
                                                                       "additionalProperties": envelope_param}}},
            "eng:applicabilityDomain": {"type": "object", "required": ["eng:band", "eng:requirement", "eng:evidence"],
                                        "properties": {"eng:evidence": {"type": "array", "minItems": 1,
                                                                        "items": NONEMPTY}}},
        },
    }
    return schema
