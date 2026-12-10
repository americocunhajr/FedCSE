# Crosswalk from profile 0.8 elements to established vocabularies

Moved from Table 4 of the v34 manuscript and updated. A dash marks no corresponding
property in the inspected vocabulary; it does not mean the vocabulary cannot represent
the element through extension. The capability comparison used in the paper is
`code/prior_art_matrix.json` (Table 1).

| Profile element | DataCite 4.7 | schema.org, Croissant 1.1, model cards | PROV-O / Process Run Crate | Added by the profile |
|---|---|---|---|---|
| Identity | Identifier; RelatedIdentifier | identifier | entity IRI | Identity strength: direct PID, proxy or local annotation; audited unit |
| Version, lifecycle | Version; IsNewVersionOf | version | wasRevisionOf | Legacy-unversioned status naming its proxy |
| Steward | Creator; Contributor (DataCurator) | creator; maintainer | wasAttributedTo | - |
| Access and terms | Rights | license; Croissant 1.1 usage policies | - | Per-activity use assessment: status, conditions, interpretation status, evidence, archived source terms |
| Data origin | - | Croissant RAI collection fields (free text) | - | Controlled origin for source datasets; origin summary for derived assets |
| Macro block | Subject; Description; GeoLocation; Size; Format | variableMeasured; measurementTechnique; coverage | - | Ten required aspects with explicit unknowns and evidence origin |
| Fidelity statement | - | Croissant RAI limitations (free text) | - | Quantity, estimand, estimator, value, uncertainty type, method, sample size, author |
| Relations | IsDerivedFrom; IsNewVersionOf | isBasedOn; model-card training datasets; FAIR4ML trainedOn, validatedOn, testedOn | used; wasGeneratedBy; wasDerivedFrom; CreateAction object/result/instrument | Controlled training-data, evaluation-benchmark and validation-target roles stored on activities |
| Execution evidence | - | - | Activity; wasAssociatedWith | Run identity and reproducibility as two axes |
| Integrity | - | Croissant FileObject sha256 | - | Verification state that separates published from computed checksums |
| Training envelope | - | model-card intended use (free text) | - | Rule TE1 envelope from training records, with status |
| Validation evidence | - | FAIR4ML evaluatedOn (dataset link); FAIR4ML 0.1.0 MLModelEvaluation (dataset, metrics, results) | - | Regime evaluations with statistics, requirement and limitations |
| Query outcome | - | - | - | Match, non-match or indeterminate with reasons, as OPTIMADE filter pairs |

The Burgers v2 lineage was exported to a Process Run Crate (`code/export_rocrate.py`,
output in `code/outputs/rocrate/`). Inherited: CreateAction, object, result, instrument,
softwareRequirements, isBasedOn, conformsTo, hasPart, prov:wasRevisionOf. Profile
extensions: eng:trainingData, eng:validationTarget, eng:executionEnvironment,
eng:trainingEnvelope, eng:regimeEvaluation, eng:sha256.
