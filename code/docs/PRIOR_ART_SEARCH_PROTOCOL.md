# Prior-art search protocol (updated 5 December 2026)

Supersedes `manuscript/prior_art_search_protocol.txt` (18 September 2026).

## Question

Which existing specifications natively represent, or can represent through their
extension mechanisms, the capabilities a scientific reuse decision in CSE needs:
physical regime, numerical and experimental fidelity, training-data lineage,
evaluation and benchmark lineage, regime-specific validation evidence, explicit
unknowns, task-specific discovery and cross-provider resolution?

## Sources inspected (public text) and what was checked

| Specification | Version and date checked | Inspected |
|---|---|---|
| PROV-O / PROV-DM | W3C Recommendation, 30 April 2013 | Specification text |
| Workflow Run RO-Crate | Process Run Crate 0.5; Leo et al., PLOS ONE 19(9) e0309210 (2024) | Profile pages; exported and parsed a crate with ro-crate-py 0.13.0 |
| Croissant | 1.1, published 29 January 2026 | Specification page; MLCommons release note (PROV-O provenance, usage policies) |
| FAIR4ML | 0.0.1 draft (4 June 2024); 0.1.0 released 27 October 2024 (Zenodo 28 October 2024, 10.5281/zenodo.14002310) | release files of 0.1.0 and 0.0.1 (`fair4ml.jsonld`, changelog), re-inspected 7 December 2026: trainedOn, validatedOn, testedOn, evaluatedOn, fineTunedFrom; 0.1.0 adds MLModelEvaluation (evaluation dataset, metrics, results). The v35 entry missed trainedOn |
| EngMeta | Schembera and Iglezakis (2020), IJMSO 14(1) | Article |
| MODA / OSMO | CWA 17284:2018; OSMO (FOIS 2021) | Agreement and ontology papers |
| NASA-STD-7009B | Approved 5 March 2024; NASA-HDBK-7009B (2025) | Standard PDF front matter and scope; handbook change log (guidance for AI models) |
| OPTIMADE | v1.2 (Evans et al., Digital Discovery 3, 1509-1533, 2024) | Article; filter grammar via optimade-python-tools 1.5.0 |
| ASSESS-ESMS | First edition, effective 5 February 2024 | Public summary only; full text is a NAFEMS member download |
| ISO/DTS 25270 | Draft Technical Specification, approval phase | Public scope only. ISO pages were inconsistent on 5 December 2026: the English page reports the approval phase; one language variant lists ISO/TS 25270 as under publication. Cited as a draft. |
| NAFEMS EDSWG Metadata Focus Team | Web page, December 2026 | Aim: a best-practices specification for surrogate-ready CAE datasets; no released specification found |
| SMRS (Semenova et al.) | Advances in Neural Information Processing Systems 38 (NeurIPS 2025), Position Paper Track; arXiv 2502.06753 v3 (23 October 2025) | Position paper: proposed reporting standard for surrogate models |

## Search terms

engineering simulation metadata; simulation data management; surrogate model metadata;
surrogate model reporting; machine-learning model metadata; training data lineage;
model validation evidence; credibility of models and simulations; workflow run
provenance; RO-Crate; Croissant provenance; FAIR4ML; OPTIMADE; federated query;
ISO 25270; ASSESS ESMS; NAFEMS metadata.

## Coding rule (Table 1)

N, native term in the inspected text; E, representable through the extension
mechanism; D, required as documentation by a process standard; dash, not established
in the inspected text. A dash is not a claim that the specification cannot represent
the capability. Cell values and their bases are in `code/prior_art_matrix.json`.

## Bounded result

Each capability is representable in at least one inspected specification. The
inspected texts do not jointly establish typed physical regime and fidelity,
training and evaluation lineage of trained models, regime-specific validation
evidence and explicit unknowns, queryable across providers. This is a bounded
result for the sources listed; it should be revised if a specification establishing
the combination is identified. ASSESS-ESMS and ISO/DTS 25270 could not be inspected
in full.
