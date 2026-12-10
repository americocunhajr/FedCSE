# Readiness rubric for Figure 3b (profile 0.8)

Moved from Appendix D of the manuscript (v34) and revised. Every cell of Figure 3b is
stored in the canonical record of its case under `eng:readinessEvidence` with its
grade, reason, sources and evidence origin. `code/readiness_from_records.py` derives the
figure from the records and checks the governance grades against the record fields.

## Evidence grades (all rows except the two permission rows)

| Row | Supported | Partial | Absent |
|---|---|---|---|
| Macro aspect (each) | Stated for the audited unit, with values and units where they apply | Stated in part: for the collection only, qualitatively or without units | Not stated |
| Fidelity and uncertainty | Uncertainty of the stored data quantified for the reuse task | Resolution, noise, processing or comparisons documented; uncertainty not quantified or limited to one statistic | Not stated |
| Identity | Persistent identifier resolves to the audited unit | Proxy publication, repository identifier or identifier of an enclosing archive | No identifier |
| Version | Versioned release covering the unit | Version of an enclosing database, or a dated unversioned source | None |
| Terms stated | Licence or terms identified | - | None found |
| Domain extension | Every extension field filled | Extension with unknown fields | No extension |
| Relations | A source relation resolves | A source relation is named but unresolved | None |
| Fixity | Bytes match a checksum published by the source | Checksum computed by the audit, or covering part of the asset | None (dash: bytes not retrieved) |
| Run identity | Resolvable | Asserted | None |
| Reproducibility | Replayable, repeatable or reprocessable | Reconstructable or described | None |

A dash means not assessed.

## Permission rows (model training, redistribution)

These rows show the stored use status of the activity, not an evidence grade:
filled, explicit permission; half, conditional permission; `?`, undetermined; cross,
prohibition; dash, not applicable. Prohibition is not inferred from silence
alone, and missing information does not establish permission: both are undetermined. Status, conditions, interpretation status and evidence are stored in
`eng:accessAndTerms.eng:useAssessments`; the source terms and an archived copy in
`eng:accessAndTerms.eng:sourceTerms`.

## Evidence origin and figure marks

| Origin | Meaning | Mark |
|---|---|---|
| source-reported | Stated by the source for the unit | none |
| curator-extracted | Read by the curator from source documents or files | none; `i` on a permission read from a general licence |
| curator-computed | Computed by the curator from source data (e.g. checksums, observed ranges) | `c` |
| newly-generated | Produced by the open lineage of this work | dagger |
| none | No evidence (absent or undetermined) | none |

## Audited units

| Case | Unit |
|---|---|
| JHTDB | dataset (channel flow at Re_tau about 1000) |
| TOP | collection (generator commit; deposit not retrieved) |
| BistableX | component of a versioned release (experimental component of v1.0.0 and one trial) |
| W-H | dataset (one measurement file selected by the official loader) |
| ESM | individual waveform |
| Real Vibrations | individual recording |

ESM macro aspects are supported when every header key that documents the aspect is
present; the key lists are in `code/outputs/step02/esm/`.
