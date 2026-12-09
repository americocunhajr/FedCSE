"""
fcaprofile -- Federated Computational Asset profile, reference implementation
============================================================================

Small, dependency-light helpers shared by the step scripts of the
supplement of the paper

    "Federated computational assets as basic infrastructure for
     data-driven science and engineering"

Modules
-------
vocabulary : controlled terms (asset types, data origins, relation roles,
             evidence axes, macro aspects, readiness states)
records    : build, validate and save JSON-LD records; checksums;
             software-environment capture
logic      : three-valued (Kleene) logic and interval predicates
style      : one figure style shared by every plotting script

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : October 2026
"""

from . import vocabulary, records, logic  # noqa: F401  (style imports matplotlib lazily)

__all__ = ["vocabulary", "records", "logic"]
__version__ = vocabulary.PROFILE_VERSION
