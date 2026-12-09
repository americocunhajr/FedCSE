# Pilot protocol, version 0.5

Status: draft protocol; not registered. Draft date: 2026-12-07. Generated from `manuscript/pilot_statistics_plan.json` by `code/tables.py`; edit the JSON, not this file.

## Frozen artifacts

Profile 0.8.0, Level 1 interface 0.6.0, query set cq-v0.6 (`code/competency_queries_cq-v0.6.json`, SHA-256 `a6e3402261325ad9a5e1388d509c33a9ed5752d64918248d0b509324cd3998c9`). Profile, interface, competency queries, sampling frame and analysis rules are frozen at registration, before the first independent annotation. Freeze date: set at registration.

## Registration

Target: OSF Registries. Status: not registered. No registration date or persistent URL exists.

## Questions kept separate

- **agreement**: Do independent annotators produce the same records and query answers before adjudication?
- **interoperability**: Do independently written adapters, operated by different institutions, return the same answers and diagnostics as a central evaluation of the same records?
- **correctness**: Do annotations agree with reference annotations adjudicated from source evidence?
- **utility**: Does profile-assisted discovery improve reuse decisions over conventional repository search?
- **curationCost**: What effort does annotation require? Untested in this paper.

## Design

- At least 3 independent annotators per asset. Eligibility: Research or engineering experience in the CSE domain of the asset. Exclusion: Contributors to the profile, schema, competency queries or reference annotations.
- Independence: No communication between annotators about assets; asset order randomized per annotator.
- Sampling unit: the record of one asset. Frame: Frozen inventory of eligible public assets exposed by the participating repositories of one domain.
- Frames with fewer than 100 assets are annotated in full (census). Larger frames: stratified random sample of at least 100 assets, strata repository maturity, data origin.
- Sample size: For frames of at least 100 assets, the final sample size is justified before registration by simulation targeting a 95% interval half-width of at most 0.10 for Gwet's AC1 of conditional-field activation; minimum 100 assets.
- Replacement: Only assets found ineligible under the pre-specified eligibility rules are replaced; every replacement is documented.

## Primary endpoints (agreement before adjudication)

| ID | Endpoint | Statistic | Criterion | Denominator |
|---|---|---|---|---|
| E1 | Mandatory-field agreement | raw agreement | >= 0.95 | (asset, mandatory field) pairs; agreement when all annotators record the same presence status |
| E2 | Conditional-field activation | Gwet's AC1, lower 95% bound | >= 0.8 | (asset, conditional field) pairs |
| E3 | Quantity concordance | proportion concordant after unit normalization | >= 0.95 | (asset, quantity) pairs recorded by at least one annotator |
| E4 | Relation-role disagreement | proportion of disagreeing pairs | <= 0.1 | (asset, target) pairs for which at least one annotator records a typed relation, after canonicalization |
| E5 | Query-set agreement | mean pairwise Jaccard similarity of answer sets | >= 0.9 | (query, annotator pair, outcome class) triples with at least one non-empty set |

E2 details: complementary: ["Fleiss' kappa", 'Brennan-Prediger coefficient']; rareActivation: Fields activated in fewer than 10 pairs are reported descriptively with their prevalence and excluded from the acceptance decision.

E3 details: tolerances: {'exact': 'relative difference <= 1e-9 after unit normalization', 'approximate': 'difference within the declared precision of the source', 'interval': 'both bounds within relative 1e-6; closure identical', 'value-with-uncertainty': 'values within relative 1e-6 and identical uncertainty type'}

E5 details: emptyEmpty: Pairs in which both answer sets are empty are excluded from the mean and reported separately as counts.; outcomeClasses: ['match', 'non-match', 'indeterminate']

## Inference

- resampling: Bootstrap of complete assets within strata (10,000 replicates, percentile intervals).
- clustering: Sensitivity analysis with a two-stage bootstrap: repositories, then assets within repositories.
- annotatorEffects: Leave-one-annotator-out sensitivity analysis.
- dependence: All fields of an asset are resampled together; no field-level independence is assumed.

## Correctness (after the primary analysis)

- reference: After the primary agreement analysis, an adjudicator who did not contribute to the profile or queries builds reference annotations from source evidence.
- report: Accuracy of each annotator against the reference, separately for positive, negative and indeterminate query outcomes.
- separation: Agreement before adjudication is not evidence of correctness.

## Interoperability (proposed design; not conducted)

- adapters: At least two institutions that did not contribute to the profile each write an adapter for their own repository from the published interface specification alone and serve their records from their own infrastructure.
- queries: The frozen query set of the protocol.
- comparison: Answers and diagnostics returned through the registry are compared with a central evaluation of a snapshot of the same records, per adapter and per outcome class (match, non-match, indeterminate).
- crossInstitution: A record mirrored at several institutions must receive the same answer and diagnostic at each.
- criterion: The evaluation is deterministic: every disagreement counts as a defect and is traced to the adapter, the record or the specification before any correction.
- report: Number and proportion of disagreeing (record, query) pairs per adapter and per outcome class, with their causes.

## Practical utility (proposed design)

- Randomized crossover: each participant completes matched reuse-decision tasks with conventional repository search and with profile-assisted discovery, in counterbalanced order, on distinct task sets stratified by difficulty.
- Defined from adjudicated references before any participant session.
- Outcomes: decision correctness, time to decision, sources consulted

## Curation cost (untested research question)

- Recorded per asset: source-search time, active annotation time, sources consulted, unresolved fields, validation corrections, maintenance or update effort.
- Compactness is a structural property of the profile, not evidence of low curation cost.

## Changes

Any change after the freeze creates a new protocol version and requires a complete re-run.

## Revisions

- 0.5 (2026-12-07): Interoperability added: independently written adapters at different institutions and cross-institutional consistency of answers.
