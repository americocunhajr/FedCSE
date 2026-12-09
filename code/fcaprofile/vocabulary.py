"""
fcaprofile.vocabulary
=====================

Single source of truth for every controlled term used by the profile.

Why one file?  The same concept must carry one name in the text, the
tables and the figures.  Every script in
this kit imports its terms from here, so a renamed term changes everywhere
at once.

Changes with respect to profile v0.6
---------------------------------------------------------------
1. "software environment" -> "execution environment" (it also covers
   laboratory test setups, which are not software).
2. Execution evidence is split into two independent axes
   (run identity x reproducibility); see EVIDENCE_* below.
3. New role "validates" (shortcut) / "validation-target" (canonical),
   so the validation-record type can finally be linked.
4. Every relation has ONE canonical encoding; shortcuts written by
   annotators are rewritten by step05_canonical_relations.py.

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : October 2026
"""

from dataclasses import dataclass

# ----------------------------------------------------------------------
# 1. Profile identity
# ----------------------------------------------------------------------
PROFILE_VERSION = "0.8.0"
PREVIOUS_PROFILE_VERSIONS = ("0.7.0",)

# Placeholders: replace with persistent IRIs once the profile is minted
# (e.g. a w3id.org redirect pointing to the Zenodo record of the profile).
PROFILE_IRI = "urn:fca:profile:0.8.0"
INTERFACE_VERSION = "0.6.0"
TERMS_NAMESPACE = "urn:fca:terms:"

JSONLD_CONTEXT = {
    "eng": TERMS_NAMESPACE,
    "prov": "http://www.w3.org/ns/prov#",
    "dcterms": "http://purl.org/dc/terms/",
    "schema": "https://schema.org/",
    "qk": "http://qudt.org/vocab/quantitykind/",
    "unit": "http://qudt.org/vocab/unit/",
}

# ----------------------------------------------------------------------
# 2. Controlled asset types (seven, as in Table 1 of the manuscript)
# ----------------------------------------------------------------------
ASSET_TYPES = (
    "dataset",
    "workflow-run",            # simulation, acquisition, training, evaluation, validation
    "benchmark-definition",
    "benchmark-result",
    "trained-model",
    "execution-environment",   # renamed from "software environment"
    "validation-record",
)

# Kinds of workflow run (free text is allowed, these are the common ones)
RUN_KINDS = ("simulation", "acquisition", "training", "evaluation", "validation")

# ----------------------------------------------------------------------
# 3. Data origin (mandatory for datasets)
# ----------------------------------------------------------------------
DATA_ORIGINS = ("simulation", "experiment", "field-monitoring", "hybrid", "synthetic")


def combine_origins(origins):
    """Origin of an asset derived from several inputs (e.g. a model trained
    on simulated AND measured data).

    Rule proposed for the profile (origin propagation):
      * all inputs share one origin  -> that origin
      * inputs mix origins           -> "hybrid"
      * no input origin known        -> None (record it as unknown)
    """
    known = {o for o in origins if o not in (None, "unknown")}
    for origin in known:
        check_term(origin, DATA_ORIGINS, "input data origin")
    if not known:
        return None
    if len(known) == 1:
        return known.pop()
    return "hybrid"


# ----------------------------------------------------------------------
# 4. Relation roles
# ----------------------------------------------------------------------
@dataclass(frozen=True)
class Role:
    """One controlled relation role.

    name      : the term annotators write
    prov      : PROV-O mapping used when the record is exported
    sources   : asset types allowed at the tail of the arrow
    targets   : asset types allowed at the head of the arrow
    canonical : True if records are STORED with this role;
                False if it is an annotator shortcut that the canonicalizer
                rewrites (and that queries can still use as a derived view)
    meaning   : one sentence for the manuscript table
    """
    name: str
    prov: str
    sources: tuple
    targets: tuple
    canonical: bool
    meaning: str


_ANY_ASSET = ("dataset", "trained-model", "benchmark-result",
              "benchmark-definition", "validation-record", "execution-environment")

ROLES = {
    # --- asset -> activity -------------------------------------------
    "generated-by": Role(
        "generated-by", "prov:wasGeneratedBy",
        ("dataset", "trained-model", "benchmark-result", "validation-record"),
        ("workflow-run",), True,
        "The named run produced this asset."),
    # --- activity -> asset (all are qualified prov:Usage) -------------
    "input": Role(
        "input", "prov:used",
        ("workflow-run",), ("dataset", "trained-model"), True,
        "The run used this asset (e.g. an evaluation run uses a model and test data)."),
    "training-data": Role(
        "training-data", "prov:qualifiedUsage[prov:hadRole eng:TrainingData]",
        ("workflow-run",), ("dataset",), True,
        "The training run learned parameters from this dataset."),
    "execution-environment": Role(
        "execution-environment", "prov:qualifiedUsage[prov:hadRole eng:ExecutionEnvironment]",
        ("workflow-run",), ("execution-environment",), True,
        "Software, hardware, instruments or test setup used by the run."),
    "evaluation-benchmark": Role(
        "evaluation-benchmark", "prov:qualifiedUsage[prov:hadRole eng:BenchmarkDefinition]",
        ("workflow-run",), ("benchmark-definition",), True,
        "Task, split and metric followed by the evaluation run."),
    "validation-target": Role(
        "validation-target", "prov:qualifiedUsage[prov:hadRole eng:ValidatedAsset]",
        ("workflow-run",), _ANY_ASSET, True,
        "The validation run checked this asset."),
    # --- asset -> asset ----------------------------------------------
    "derived-from": Role(
        "derived-from", "prov:wasDerivedFrom",
        _ANY_ASSET, _ANY_ASSET, True,
        "This asset was derived from the target asset."),
    "revision-of": Role(
        "revision-of", "prov:wasRevisionOf",
        _ANY_ASSET, _ANY_ASSET, True,
        "This asset is a newer version of the target asset."),
    # --- annotator shortcuts (rewritten through the generating run) ---
    "training-data@model": Role(
        "training-data@model", "(shortcut)",
        ("trained-model",), ("dataset",), False,
        "Shortcut: model trained on dataset; stored on the training run."),
    "evaluation-benchmark@result": Role(
        "evaluation-benchmark@result", "(shortcut)",
        ("benchmark-result",), ("benchmark-definition",), False,
        "Shortcut: result follows a benchmark; stored on the evaluation run."),
    "validates": Role(
        "validates", "prov:wasInfluencedBy (shortcut)",
        ("validation-record",), _ANY_ASSET, False,
        "Shortcut: record validates an asset; stored on the validation run."),
}

# Names the v0.6 manuscript used, mapped to v0.7 names
ROLE_ALIASES_V06 = {"software-environment": "execution-environment"}

# ----------------------------------------------------------------------
# 5. Execution / acquisition evidence: TWO independent axes
# ----------------------------------------------------------------------
# Axis 1 -- can the specific run be identified?
EVIDENCE_RUN_IDENTITY = (
    "resolvable",     # a persistent identifier resolves to this run
    "asserted",       # a publication or file names the run, nothing resolves
    "none",           # the run is not identified at all
    "not-assessed",
)
# Axis 2 -- can the result be produced again?
EVIDENCE_REPRODUCIBILITY_SIMULATION = (
    "replayable",       # inputs + code + environment suffice to rerun THIS run
    "reconstructable",  # the method can be rebuilt; exact replay impossible
    "none",
    "not-assessed",
)
EVIDENCE_REPRODUCIBILITY_EXPERIMENT = (
    "repeatable",   # setup, calibration and excitation support a repeated test
    "described",    # method described, not enough to repeat the test
    "none",
    "not-assessed",
)
# Field monitoring records events that cannot be repeated (an earthquake, a
# vehicle on the road).  The strongest evidence is that the processed record
# can be regenerated from the published raw record and processing parameters.
EVIDENCE_REPRODUCIBILITY_FIELD = (
    "reprocessable",  # raw record + processing parameters regenerate the record
    "described",      # acquisition and processing described only
    "none",
    "not-assessed",
)
EVIDENCE_KINDS = {"simulation": EVIDENCE_REPRODUCIBILITY_SIMULATION,
                  "experiment": EVIDENCE_REPRODUCIBILITY_EXPERIMENT,
                  "field-monitoring": EVIDENCE_REPRODUCIBILITY_FIELD}


def evidence_to_readiness(value):
    """Map an evidence-axis value to a Figure 3 readiness state.

    Strongest level -> supported, middle level -> partial, none -> absent.
    """
    return {"resolvable": "supported", "replayable": "supported", "repeatable": "supported",
            "reprocessable": "supported",
            "asserted": "partial", "reconstructable": "partial", "described": "partial",
            "none": "absent", "not-assessed": "not-assessed"}[value]


# ----------------------------------------------------------------------
# 6. Universal macro block (Table 3 of the manuscript), in display order
# ----------------------------------------------------------------------
MACRO_ASPECTS = {
    "data_origin": "Was it simulated, measured, field-monitored, hybrid or synthetic?",
    "system": "What governing model or physical test setup produced it?",
    "domain_of_definition": "Which space, time interval, parameters and dimensionality?",
    "discretization_or_sampling": "Which mesh/time step or sampling rate, sensors and locations?",
    "forcing": "Which initial/boundary conditions, loads or excitation signal?",
    "quantities": "Which variables, quantity kinds and physical units?",
    "fidelity_and_uncertainty": "Which resolution, noise, calibration and V&V evidence?",
    "regime_and_parameter_domain": "Which physical regime, dimensionless groups and parameter ranges do the data cover?",
    "volume_and_format": "How large is it, and how is it represented?",
    "intended_tasks": "Can it support identification, surrogate training or validation?",
}

# ----------------------------------------------------------------------
# 7. Readiness states (Figure 3) -- black shapes, never colour
# ----------------------------------------------------------------------
READINESS_STATES = ("supported", "partial", "absent", "not-assessed")
READINESS_SYMBOL = {"supported": "●", "partial": "◐",
                    "absent": "○", "not-assessed": "–"}

# Rows of the readiness matrix, in display order
READINESS_ROWS = (
    "identity", "version", "terms_stated", "training_use", "redistribution",
    "macro_coverage", "domain_extension", "relations", "fixity",
    "run_identity", "reproducibility",
)

# ----------------------------------------------------------------------
# 8. Rights flags (kept separate: "terms stated" is not "use permitted")
# ----------------------------------------------------------------------
RIGHTS_VALUES = ("permitted", "permitted-with-conditions", "restricted",
                 "unclear", "unknown")          # v0.7 flags, kept for migration only

# v0.8: a use assessment separates the source-declared terms, the proposed
# reuse activity, its conditions, the interpretation status and its evidence.
USE_STATUS = ("explicit-permission", "conditional-permission", "prohibition",
              "undetermined", "not-applicable")
USE_ACTIVITIES = ("model-training", "redistribution")
INTERPRETATION_STATUS = ("source-statement", "curator-interpretation", "not-assessed")

# v0.8 renamed macro key (v0.7 name -> v0.8 name)
LEGACY_MACRO_KEYS = {"regime_or_validity_domain": "regime_and_parameter_domain"}

# v0.8 origin summary of derived assets; the lineage graph stays authoritative
ORIGIN_CLASSES = ("single", "multiple", "incomplete", "unknown", "not-applicable")

# v0.8 provenance of each readiness judgment (Figure 3b)
EVIDENCE_ORIGINS = ("source-reported", "curator-extracted", "curator-computed",
                    "newly-generated", "none")

# v0.8 integrity states (bytes exist but are not verified: the four middle ones)
INTEGRITY_STATES = ("checksum-verified", "checksum-published-not-recomputed",
                    "institutional-host-no-checksum", "third-party-host-no-checksum",
                    "mutable-no-checksum", "verification-failed", "not-applicable", "unknown")

# v0.8 conformance categories; passing one never implies passing another
CONFORMANCE_LEVELS = ("structural", "semantic", "referential", "integrity", "scientific")


def check_term(value, allowed, what):
    """Raise a clear error if `value` is not a controlled term."""
    if value not in allowed:
        raise ValueError(f"{what}: '{value}' is not one of {allowed}")
    return value
