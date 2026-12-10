# Changelog: engineering asset profile, Level 1 interface and competency queries

Identifiers used below are local URNs (`urn:fca:...`, `urn:dce:domain-extension:...`).
They are not externally resolvable. No persistent public identifier has been
minted for the profile or its vocabularies; doing so requires a deposit that
the author has not made.

## Versioning decision

| Artifact | Previous | Current | Reason for the increment |
|---|---|---|---|
| Manuscript | v36 | v37 | Corrections (FAIR4ML capabilities, periodic-coordinate envelope rule, scope of the filter-translation check, W-H initialization, pilot interoperability); profile, interface and query set versions unchanged |
| Manuscript | v39 | v40 | Editorial and semantic corrections, no change of profile, interface or query-set version: the training-envelope rule is renamed TE1 (formerly E1) so that it no longer shares an identifier with pilot endpoint E1; the curator's illustrative ±50 discovery tolerance is removed from the JHTDB record (migration rule M10), because an `approximate` tolerance states a bound on the value; CQ8 is documented as a combined coverage-and-validation request |
| Engineering profile | 0.7.0 | 0.8.0 | Breaking changes to field names and to the semantics of model envelopes and rights |
| Level 1 interface | 0.5.0 | 0.6.0 | New representation kinds and clauses; changed query behaviour |
| Competency queries | CQ1-CQ7 without a set identifier, mapped to profile 0.7 | cq-v0.6 (CQ1-CQ8) | CQ1-CQ4 and CQ6 revised; CQ8 added; the set now carries an identifier |
| Domain extensions | unversioned names | `pde-surrogate:0.2`, `turbulence:0.1`, `nonlinear-system-identification:0.1`, `strong-motion-seismology:0.1`, `field-vibration:0.1` | Typed parameters need versioned definitions |

The profile stays below 1.0 because no independent annotation has tested it.

## Profile 0.7.0 -> 0.8.0

### Renamed fields (breaking)

| 0.7 | 0.8 |
|---|---|
| macro key `regime_or_validity_domain` | `regime_and_parameter_domain` |
| readiness key `eng:validityRegime` | `eng:regimeParameterDomain` |
| model `eng:validityDomain` | `eng:trainingEnvelope` (the 0.7 value is kept under `eng:legacy`) |
| rights flags `eng:trainingUse`, `eng:redistribution` with values permitted / restricted / unknown | `eng:useAssessments` per activity; compact flags keep the 0.8 status vocabulary |

### Revised semantics (breaking)

- **Training envelope (rule E1 replaces rule V1; renamed TE1 in manuscript v40, identifier only).** The envelope is the per-parameter
  bounding box of the parameter values recorded in the training-data records reached
  through the generating run. It is stored with a status: `complete`, `partial`
  (some training relations unresolved), `unknown`, `incompatible` (units or definitions
  disagree) or `complete-with-unknown-parameters`. For an interval parameter a partial
  envelope is contained in the true envelope, so partial containment of a band decides
  TRUE and non-containment stays UNKNOWN. Periodic parameters use the shortest covering
  arc, for which this nesting fails (an added record can move the arc); COVERS on a
  partial arc is UNKNOWN unless the arc spans the full period (erratum of 7 December 2026,
  `envelope.covers`; no flat Level 1 property exposes a periodic envelope). Units are
  normalized with the conversions of the versioned domain extension.
  The envelope does not establish joint coverage, convex-hull membership,
  interpolation accuracy or scientific validity.
- **Training envelope, evaluation domain and applicability domain are distinct.**
  The evaluation domain is the set of conditions covered by validation records;
  the applicability domain is declared by a steward with a band, a requirement and the
  identifiers of the supporting evidence. Extrapolation beyond the envelope is
  representable.
- **Rights.** Each use assessment separates the source-declared terms (with an archived
  copy), the activity (`model-training`, `redistribution`), the conditions, the status
  (`explicit-permission`, `conditional-permission`, `prohibition`, `undetermined`,
  `not-applicable`), the interpretation status (`source-statement`,
  `curator-interpretation`, `not-assessed`) and the evidence. A missing permission is
  `undetermined`, never `prohibition`.
- **Data origin of derived assets.** Source datasets keep `eng:dataOrigin`. Derived
  assets carry `eng:originSummary` with class `single`, `multiple`, `incomplete`,
  `unknown` or `not-applicable`; the lineage graph remains the authoritative description.

### New fields and states

- `eng:validationEvidence` on validation records: intended task, model, evaluation run,
  reference, metric, evaluated conditions, regime evaluations (n, median, p90, max,
  fraction within a threshold with Wilson interval, per-sample errors), illustrative
  acceptance requirement, uncertainty scope, absence of guarantee, limitations.
- `eng:evidenceOrigin` on every readiness judgment: `source-reported`,
  `curator-extracted`, `curator-computed`, `newly-generated`, `none`.
- `eng:auditedUnit` on audited records: dataset, collection, versioned release,
  individual waveform, individual recording.
- Integrity state `verification-failed`; a `checksum-verified` state names its
  verification evidence.
- Fidelity statement of the JHTDB `Re_tau` mean: estimand, sample variance, truncation
  lag and a convergence flag of the autocorrelation-time estimate.

### Query behaviour

- Representation kinds: `range` (finite-sample extrema), `uncertain`, `declared`
  (continuous domain), `envelope-complete`, `envelope-partial`.
- Clauses: `within` (all values), `overlaps` (some value; witness rule for ranges),
  `covers`, `envelope_covers`, `accuracy` (evidence clause), with `eq`, `gte`,
  `exists`, `and`, `or`, `not`. A missing or different unit gives UNKNOWN.
- A training envelope is not a value: `within` and `overlaps` on an envelope raise an error.
- CQ8 reads a materialized property `_eng_acc_re_30_45_rl2_0p02` stamped with the
  identifier and version of its source validation record.

### Conformance

Five levels: structural, semantic, referential, integrity, scientific. The first four
are automated; scientific conformance is never automated and is reported as incomplete.

### Compatibility

- 0.7 records are migrated by `code/migrate_v08.py` (rules M1-M10, logged per record in
  `outputs/step04/migration_v08.json`). The migration is idempotent.
- Identifiers of source assets are unchanged.
- M10 corrects statements that the archived source does not support; each correction
  is logged with the old and new text and its evidence.
- Consumers of 0.7 `eng:validityDomain` can read `eng:trainingEnvelope.eng:legacy`.
