# Three-valued query report

## World assumption: closed

### CQ1

match 1, indeterminate 0 (0%), non-match 28

| Outcome | Record | Deciding clauses |
|---|---|---|
| ✓ match | JHTDB channel flow | all clauses true |
| ✕ non-match | Burgers solver output (all samples) | eng:nx >= 2048: 1024 -> non-match |
| ✕ non-match | Burgers test split | eng:nx >= 2048: 1024 -> non-match |
| ✕ non-match | Burgers training split A | eng:nx >= 2048: 1024 -> non-match |
| ✕ non-match | Burgers training split B | eng:nx >= 2048: 1024 -> non-match |
| ✕ non-match | Python environment of the Burgers simulation and surrogate runs | eng:assetType='execution-environment' vs 'dataset': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v1 | eng:assetType='trained-model' vs 'dataset': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v2 | eng:assetType='trained-model' vs 'dataset': non-match |
| ✕ non-match | Burgers simulation campaign | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Training run of surrogate v1 | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Training run of surrogate v2 | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Validation run of surrogate v1 | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Validation run of surrogate v2 | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Validation of surrogate v1 on the independent test split | eng:assetType='validation-record' vs 'dataset': non-match |
| ✕ non-match | Validation of surrogate v2 on the independent test split | eng:assetType='validation-record' vs 'dataset': non-match |
| ✕ non-match | Processed east-component acceleration at Novellara, event IT-2012-0008 | eng:dataOrigin='field-monitoring' vs 'simulation': non-match |
| ✕ non-match | BistableX experimental component of v1.0.0 archive | eng:dataOrigin='experiment' vs 'simulation': non-match |
| ✕ non-match | TOP: Topology Optimization Process dataset | eng:nx >= 2048: 40 -> non-match |
| ✕ non-match | JHTDB separate channel-flow DNS at Re_tau ≈5185.897 | overlaps eng:frictionReynoldsNumber [900, 1100]: [5185.897, 5185.897] (uncertain) -> non-match |
| ✕ non-match | Ford Focus Diesel: hood, engine idling | eng:dataOrigin='field-monitoring' vs 'simulation': non-match |
| ✕ non-match | W-H benchmark: official split and free-run RMSE | eng:assetType='benchmark-definition' vs 'dataset': non-match |
| ✕ non-match | Test RMSE of the open LTI model | eng:assetType='benchmark-result' vs 'dataset': non-match; eng:dataOrigin='experiment' vs 'simulation': non-match |
| ✕ non-match | Published LTI baseline | eng:assetType='benchmark-result' vs 'dataset': non-match; eng:dataOrigin='experiment' vs 'simulation': non-match |
| ✕ non-match | Wiener-Hammerstein benchmark: measured input/output | eng:dataOrigin='experiment' vs 'simulation': non-match |
| ✕ non-match | Python environment of this training/evaluation run | eng:assetType='execution-environment' vs 'dataset': non-match |
| ✕ non-match | Evaluation run: free-run simulation on the test split | eng:assetType='workflow-run' vs 'dataset': non-match; eng:dataOrigin='experiment' vs 'simulation': non-match |
| ✕ non-match | Published LTI evaluation (MATLAB ssest, 6 states) | eng:assetType='workflow-run' vs 'dataset': non-match; eng:dataOrigin='experiment' vs 'simulation': non-match |
| ✕ non-match | Training run: output_error, order 6 | eng:assetType='workflow-run' vs 'dataset': non-match; eng:dataOrigin='experiment' vs 'simulation': non-match |
| ✕ non-match | LTI state-space model (order 6, output_error) | eng:assetType='trained-model' vs 'dataset': non-match; eng:dataOrigin='experiment' vs 'simulation': non-match |

OPTIMADE filters (two calls):

- DEFINITELY: `(_eng_assettype = "dataset" AND _eng_data_origin = "simulation" AND (((_eng_re_tau_min >= 900 AND _eng_re_tau_max <= 1100) OR (_eng_re_tau_kind = "range" AND ((_eng_re_tau_min >= 900 AND _eng_re_tau_min <= 1100) OR (_eng_re_tau_max >= 900 AND _eng_re_tau_max <= 1100)))) AND _eng_re_tau_unit = "UNITLESS") AND _eng_nx >= 2048)`
- POSSIBLY: `((_eng_assettype = "dataset" OR _eng_assettype IS UNKNOWN) AND (_eng_data_origin = "simulation" OR _eng_data_origin IS UNKNOWN) AND (((_eng_re_tau_min <= 1100 AND _eng_re_tau_max >= 900) OR (_eng_re_tau_min IS UNKNOWN OR _eng_re_tau_max IS UNKNOWN OR _eng_re_tau_kind IS UNKNOWN)) OR _eng_re_tau_unit IS UNKNOWN OR NOT _eng_re_tau_unit = "UNITLESS") AND (_eng_nx >= 2048 OR _eng_nx IS UNKNOWN))`
- Check against the evaluator: passed

### CQ2

match 5, indeterminate 0 (0%), non-match 24

| Outcome | Record | Deciding clauses |
|---|---|---|
| ✓ match | Burgers solver output (all samples) | all clauses true |
| ✓ match | Burgers test split | all clauses true |
| ✓ match | Burgers training split A | all clauses true |
| ✓ match | Burgers training split B | all clauses true |
| ✓ match | TOP: Topology Optimization Process dataset | all clauses true |
| ✕ non-match | Python environment of the Burgers simulation and surrogate runs | eng:assetType='execution-environment' vs 'dataset': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v1 | eng:assetType='trained-model' vs 'dataset': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v2 | eng:assetType='trained-model' vs 'dataset': non-match |
| ✕ non-match | Burgers simulation campaign | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Training run of surrogate v1 | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Training run of surrogate v2 | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Validation run of surrogate v1 | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Validation run of surrogate v2 | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Validation of surrogate v1 on the independent test split | eng:assetType='validation-record' vs 'dataset': non-match |
| ✕ non-match | Validation of surrogate v2 on the independent test split | eng:assetType='validation-record' vs 'dataset': non-match |
| ✕ non-match | Processed east-component acceleration at Novellara, event IT-2012-0008 | eng:evidenceKind='field-monitoring' vs 'simulation': non-match; eng:reproducibility='described' vs 'reconstructable': non-match; eng:reproducibility='described' vs 'replayable': non-match |
| ✕ non-match | BistableX experimental component of v1.0.0 archive | eng:evidenceKind='experiment' vs 'simulation': non-match; eng:reproducibility='described' vs 'reconstructable': non-match; eng:reproducibility='described' vs 'replayable': non-match |
| ✕ non-match | JHTDB channel flow | eng:reproducibility='none' vs 'reconstructable': non-match; eng:reproducibility='none' vs 'replayable': non-match |
| ✕ non-match | JHTDB separate channel-flow DNS at Re_tau ≈5185.897 | eng:reproducibility='none' vs 'reconstructable': non-match; eng:reproducibility='none' vs 'replayable': non-match |
| ✕ non-match | Ford Focus Diesel: hood, engine idling | eng:evidenceKind='field-monitoring' vs 'simulation': non-match; eng:reproducibility='described' vs 'reconstructable': non-match; eng:reproducibility='described' vs 'replayable': non-match |
| ✕ non-match | W-H benchmark: official split and free-run RMSE | eng:assetType='benchmark-definition' vs 'dataset': non-match |
| ✕ non-match | Test RMSE of the open LTI model | eng:assetType='benchmark-result' vs 'dataset': non-match |
| ✕ non-match | Published LTI baseline | eng:assetType='benchmark-result' vs 'dataset': non-match |
| ✕ non-match | Wiener-Hammerstein benchmark: measured input/output | eng:evidenceKind='experiment' vs 'simulation': non-match; eng:reproducibility='described' vs 'reconstructable': non-match; eng:reproducibility='described' vs 'replayable': non-match |
| ✕ non-match | Python environment of this training/evaluation run | eng:assetType='execution-environment' vs 'dataset': non-match |
| ✕ non-match | Evaluation run: free-run simulation on the test split | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Published LTI evaluation (MATLAB ssest, 6 states) | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Training run: output_error, order 6 | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | LTI state-space model (order 6, output_error) | eng:assetType='trained-model' vs 'dataset': non-match |

OPTIMADE filters (two calls):

- DEFINITELY: `(_eng_assettype = "dataset" AND _eng_evidencekind = "simulation" AND (_eng_reproducibility = "reconstructable" OR _eng_reproducibility = "replayable"))`
- POSSIBLY: `((_eng_assettype = "dataset" OR _eng_assettype IS UNKNOWN) AND (_eng_evidencekind = "simulation" OR _eng_evidencekind IS UNKNOWN) AND ((_eng_reproducibility = "reconstructable" OR _eng_reproducibility IS UNKNOWN) OR (_eng_reproducibility = "replayable" OR _eng_reproducibility IS UNKNOWN)))`
- Check against the evaluator: passed

### CQ3

match 4, indeterminate 0 (0%), non-match 25

| Outcome | Record | Deciding clauses |
|---|---|---|
| ✓ match | BistableX experimental component of v1.0.0 archive | all clauses true |
| ✓ match | TOP: Topology Optimization Process dataset | all clauses true |
| ✓ match | Ford Focus Diesel: hood, engine idling | all clauses true |
| ✓ match | Wiener-Hammerstein benchmark: measured input/output | all clauses true |
| ✕ non-match | Burgers solver output (all samples) | eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Burgers test split | eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Burgers training split A | eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Burgers training split B | eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Python environment of the Burgers simulation and surrogate runs | eng:assetType='execution-environment' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v1 | eng:assetType='trained-model' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v2 | eng:assetType='trained-model' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Burgers simulation campaign | eng:assetType='workflow-run' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Training run of surrogate v1 | eng:assetType='workflow-run' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Training run of surrogate v2 | eng:assetType='workflow-run' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Validation run of surrogate v1 | eng:assetType='workflow-run' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Validation run of surrogate v2 | eng:assetType='workflow-run' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Validation of surrogate v1 on the independent test split | eng:assetType='validation-record' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Validation of surrogate v2 on the independent test split | eng:assetType='validation-record' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Processed east-component acceleration at Novellara, event IT-2012-0008 | eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | JHTDB channel flow | eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | JHTDB separate channel-flow DNS at Re_tau ≈5185.897 | eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | W-H benchmark: official split and free-run RMSE | eng:assetType='benchmark-definition' vs 'dataset': non-match; eng:trainingUse='not-applicable' vs 'undetermined': non-match |
| ✕ non-match | Test RMSE of the open LTI model | eng:assetType='benchmark-result' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Published LTI baseline | eng:assetType='benchmark-result' vs 'dataset': non-match |
| ✕ non-match | Python environment of this training/evaluation run | eng:assetType='execution-environment' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Evaluation run: free-run simulation on the test split | eng:assetType='workflow-run' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Published LTI evaluation (MATLAB ssest, 6 states) | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Training run: output_error, order 6 | eng:assetType='workflow-run' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | LTI state-space model (order 6, output_error) | eng:assetType='trained-model' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |

OPTIMADE filters (two calls):

- DEFINITELY: `(_eng_assettype = "dataset" AND _eng_traininguse = "undetermined")`
- POSSIBLY: `((_eng_assettype = "dataset" OR _eng_assettype IS UNKNOWN) AND (_eng_traininguse = "undetermined" OR _eng_traininguse IS UNKNOWN))`
- Check against the evaluator: passed

### CQ4

match 0, indeterminate 0 (0%), non-match 29

| Outcome | Record | Deciding clauses |
|---|---|---|
| ✕ non-match | Burgers solver output (all samples) | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:pde-surrogate:0.2' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | Burgers test split | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:pde-surrogate:0.2' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | Burgers training split A | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:pde-surrogate:0.2' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | Burgers training split B | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:pde-surrogate:0.2' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | Python environment of the Burgers simulation and surrogate runs | eng:assetType='execution-environment' vs 'trained-model': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v1 | eng:domainNamespace='urn:dce:domain-extension:pde-surrogate:0.2' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v2 | eng:domainNamespace='urn:dce:domain-extension:pde-surrogate:0.2' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | Burgers simulation campaign | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Training run of surrogate v1 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Training run of surrogate v2 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Validation run of surrogate v1 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Validation run of surrogate v2 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Validation of surrogate v1 on the independent test split | eng:assetType='validation-record' vs 'trained-model': non-match |
| ✕ non-match | Validation of surrogate v2 on the independent test split | eng:assetType='validation-record' vs 'trained-model': non-match |
| ✕ non-match | Processed east-component acceleration at Novellara, event IT-2012-0008 | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:strong-motion-seismology:0.1' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | BistableX experimental component of v1.0.0 archive | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:energy-harvesting:0.1' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | TOP: Topology Optimization Process dataset | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:topology-optimization:0.1' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | JHTDB channel flow | eng:assetType='dataset' vs 'trained-model': non-match |
| ✕ non-match | JHTDB separate channel-flow DNS at Re_tau ≈5185.897 | eng:assetType='dataset' vs 'trained-model': non-match |
| ✕ non-match | Ford Focus Diesel: hood, engine idling | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:field-vibration:0.1' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | W-H benchmark: official split and free-run RMSE | eng:assetType='benchmark-definition' vs 'trained-model': non-match |
| ✕ non-match | Test RMSE of the open LTI model | eng:assetType='benchmark-result' vs 'trained-model': non-match |
| ✕ non-match | Published LTI baseline | eng:assetType='benchmark-result' vs 'trained-model': non-match |
| ✕ non-match | Wiener-Hammerstein benchmark: measured input/output | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:nonlinear-system-identification:0.1' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | Python environment of this training/evaluation run | eng:assetType='execution-environment' vs 'trained-model': non-match |
| ✕ non-match | Evaluation run: free-run simulation on the test split | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Published LTI evaluation (MATLAB ssest, 6 states) | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Training run: output_error, order 6 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | LTI state-space model (order 6, output_error) | eng:domainNamespace='urn:dce:domain-extension:nonlinear-system-identification:0.1' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |

OPTIMADE filters (two calls):

- DEFINITELY: `(_eng_assettype = "trained-model" AND _eng_domainnamespace = "urn:dce:domain-extension:turbulence:0.1" AND ((_eng_envretau_status = "complete" OR _eng_envretau_status = "partial") AND (_eng_envretau_min <= 1000 AND _eng_envretau_max >= 1000) AND _eng_envretau_unit = "UNITLESS"))`
- POSSIBLY: `((_eng_assettype = "trained-model" OR _eng_assettype IS UNKNOWN) AND (_eng_domainnamespace = "urn:dce:domain-extension:turbulence:0.1" OR _eng_domainnamespace IS UNKNOWN) AND (((_eng_envretau_status = "complete" OR _eng_envretau_status = "partial") AND (_eng_envretau_min <= 1000 AND _eng_envretau_max >= 1000) AND _eng_envretau_unit = "UNITLESS") OR _eng_envretau_status IS UNKNOWN OR _eng_envretau_status = "partial" OR _eng_envretau_status = "unknown" OR _eng_envretau_status = "incompatible" OR _eng_envretau_unit IS UNKNOWN OR NOT _eng_envretau_unit = "UNITLESS"))`
- Check against the evaluator: passed

### CQ5

match 0, indeterminate 0 (0%), non-match 29

| Outcome | Record | Deciding clauses |
|---|---|---|
| ✕ non-match | Burgers solver output (all samples) | eng:assetType='dataset' vs 'benchmark-result': non-match; eng:generatingResolution='local' vs 'persistent': non-match |
| ✕ non-match | Burgers test split | eng:assetType='dataset' vs 'benchmark-result': non-match; eng:generatingResolution='local' vs 'persistent': non-match |
| ✕ non-match | Burgers training split A | eng:assetType='dataset' vs 'benchmark-result': non-match; eng:generatingResolution='local' vs 'persistent': non-match |
| ✕ non-match | Burgers training split B | eng:assetType='dataset' vs 'benchmark-result': non-match; eng:generatingResolution='local' vs 'persistent': non-match |
| ✕ non-match | Python environment of the Burgers simulation and surrogate runs | eng:assetType='execution-environment' vs 'benchmark-result': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v1 | eng:assetType='trained-model' vs 'benchmark-result': non-match; eng:generatingResolution='local' vs 'persistent': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v2 | eng:assetType='trained-model' vs 'benchmark-result': non-match; eng:generatingResolution='local' vs 'persistent': non-match |
| ✕ non-match | Burgers simulation campaign | eng:assetType='workflow-run' vs 'benchmark-result': non-match |
| ✕ non-match | Training run of surrogate v1 | eng:assetType='workflow-run' vs 'benchmark-result': non-match |
| ✕ non-match | Training run of surrogate v2 | eng:assetType='workflow-run' vs 'benchmark-result': non-match |
| ✕ non-match | Validation run of surrogate v1 | eng:assetType='workflow-run' vs 'benchmark-result': non-match |
| ✕ non-match | Validation run of surrogate v2 | eng:assetType='workflow-run' vs 'benchmark-result': non-match |
| ✕ non-match | Validation of surrogate v1 on the independent test split | eng:assetType='validation-record' vs 'benchmark-result': non-match; eng:generatingResolution='local' vs 'persistent': non-match |
| ✕ non-match | Validation of surrogate v2 on the independent test split | eng:assetType='validation-record' vs 'benchmark-result': non-match; eng:generatingResolution='local' vs 'persistent': non-match |
| ✕ non-match | Processed east-component acceleration at Novellara, event IT-2012-0008 | eng:assetType='dataset' vs 'benchmark-result': non-match |
| ✕ non-match | BistableX experimental component of v1.0.0 archive | eng:assetType='dataset' vs 'benchmark-result': non-match |
| ✕ non-match | TOP: Topology Optimization Process dataset | eng:assetType='dataset' vs 'benchmark-result': non-match |
| ✕ non-match | JHTDB channel flow | eng:assetType='dataset' vs 'benchmark-result': non-match |
| ✕ non-match | JHTDB separate channel-flow DNS at Re_tau ≈5185.897 | eng:assetType='dataset' vs 'benchmark-result': non-match |
| ✕ non-match | Ford Focus Diesel: hood, engine idling | eng:assetType='dataset' vs 'benchmark-result': non-match |
| ✕ non-match | W-H benchmark: official split and free-run RMSE | eng:assetType='benchmark-definition' vs 'benchmark-result': non-match |
| ✕ non-match | Test RMSE of the open LTI model | eng:benchmarkResolution='local' vs 'persistent': non-match; eng:generatingResolution='local' vs 'persistent': non-match |
| ✕ non-match | Published LTI baseline | eng:benchmarkResolution='local' vs 'persistent': non-match; eng:generatingResolution='local' vs 'persistent': non-match |
| ✕ non-match | Wiener-Hammerstein benchmark: measured input/output | eng:assetType='dataset' vs 'benchmark-result': non-match |
| ✕ non-match | Python environment of this training/evaluation run | eng:assetType='execution-environment' vs 'benchmark-result': non-match |
| ✕ non-match | Evaluation run: free-run simulation on the test split | eng:assetType='workflow-run' vs 'benchmark-result': non-match |
| ✕ non-match | Published LTI evaluation (MATLAB ssest, 6 states) | eng:assetType='workflow-run' vs 'benchmark-result': non-match |
| ✕ non-match | Training run: output_error, order 6 | eng:assetType='workflow-run' vs 'benchmark-result': non-match |
| ✕ non-match | LTI state-space model (order 6, output_error) | eng:assetType='trained-model' vs 'benchmark-result': non-match; eng:generatingResolution='local' vs 'persistent': non-match |

OPTIMADE filters (two calls):

- DEFINITELY: `(_eng_assettype = "benchmark-result" AND _eng_benchmarkresolution = "persistent" AND _eng_generatingresolution = "persistent")`
- POSSIBLY: `((_eng_assettype = "benchmark-result" OR _eng_assettype IS UNKNOWN) AND (_eng_benchmarkresolution = "persistent" OR _eng_benchmarkresolution IS UNKNOWN) AND (_eng_generatingresolution = "persistent" OR _eng_generatingresolution IS UNKNOWN))`
- Check against the evaluator: passed

### CQ6

match 5, indeterminate 1 (3%), non-match 23

| Outcome | Record | Deciding clauses |
|---|---|---|
| ✓ match | Processed east-component acceleration at Novellara, event IT-2012-0008 | all clauses true |
| ✓ match | TOP: Topology Optimization Process dataset | all clauses true |
| ✓ match | JHTDB channel flow | all clauses true |
| ✓ match | JHTDB separate channel-flow DNS at Re_tau ≈5185.897 | all clauses true |
| ✓ match | Wiener-Hammerstein benchmark: measured input/output | all clauses true |
| ? indeterminate | Ford Focus Diesel: hood, engine idling | eng:integrity='unknown' vs 'institutional-host-no-checksum': indeterminate; eng:integrity='unknown' vs 'third-party-host-no-checksum': indeterminate; eng:integrity='unknown' vs 'mutable-no-checksum': indeterminate; eng:integrity='unknown' vs 'checksum-published-not-recomputed': indeterminate; eng:integrity='unknown' vs 'verification-failed': indeterminate |
| ✕ non-match | Burgers solver output (all samples) | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match; eng:integrity='checksum-verified' vs 'institutional-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'third-party-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'mutable-no-checksum': non-match; eng:integrity='checksum-verified' vs 'checksum-published-not-recomputed': non-match; eng:integrity='checksum-verified' vs 'verification-failed': non-match |
| ✕ non-match | Burgers test split | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match; eng:integrity='checksum-verified' vs 'institutional-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'third-party-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'mutable-no-checksum': non-match; eng:integrity='checksum-verified' vs 'checksum-published-not-recomputed': non-match; eng:integrity='checksum-verified' vs 'verification-failed': non-match |
| ✕ non-match | Burgers training split A | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match; eng:integrity='checksum-verified' vs 'institutional-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'third-party-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'mutable-no-checksum': non-match; eng:integrity='checksum-verified' vs 'checksum-published-not-recomputed': non-match; eng:integrity='checksum-verified' vs 'verification-failed': non-match |
| ✕ non-match | Burgers training split B | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match; eng:integrity='checksum-verified' vs 'institutional-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'third-party-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'mutable-no-checksum': non-match; eng:integrity='checksum-verified' vs 'checksum-published-not-recomputed': non-match; eng:integrity='checksum-verified' vs 'verification-failed': non-match |
| ✕ non-match | Python environment of the Burgers simulation and surrogate runs | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v1 | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match; eng:integrity='checksum-verified' vs 'institutional-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'third-party-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'mutable-no-checksum': non-match; eng:integrity='checksum-verified' vs 'checksum-published-not-recomputed': non-match; eng:integrity='checksum-verified' vs 'verification-failed': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v2 | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match; eng:integrity='checksum-verified' vs 'institutional-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'third-party-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'mutable-no-checksum': non-match; eng:integrity='checksum-verified' vs 'checksum-published-not-recomputed': non-match; eng:integrity='checksum-verified' vs 'verification-failed': non-match |
| ✕ non-match | Burgers simulation campaign | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | Training run of surrogate v1 | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | Training run of surrogate v2 | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | Validation run of surrogate v1 | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | Validation run of surrogate v2 | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | Validation of surrogate v1 on the independent test split | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | Validation of surrogate v2 on the independent test split | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | BistableX experimental component of v1.0.0 archive | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='direct' vs 'proxy': non-match; eng:integrity='checksum-verified' vs 'institutional-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'third-party-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'mutable-no-checksum': non-match; eng:integrity='checksum-verified' vs 'checksum-published-not-recomputed': non-match; eng:integrity='checksum-verified' vs 'verification-failed': non-match |
| ✕ non-match | W-H benchmark: official split and free-run RMSE | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match |
| ✕ non-match | Test RMSE of the open LTI model | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | Published LTI baseline | eng:integrity='not-applicable' vs 'institutional-host-no-checksum': non-match; eng:integrity='not-applicable' vs 'third-party-host-no-checksum': non-match; eng:integrity='not-applicable' vs 'mutable-no-checksum': non-match; eng:integrity='not-applicable' vs 'checksum-published-not-recomputed': non-match; eng:integrity='not-applicable' vs 'verification-failed': non-match |
| ✕ non-match | Python environment of this training/evaluation run | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | Evaluation run: free-run simulation on the test split | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | Published LTI evaluation (MATLAB ssest, 6 states) | eng:integrity='not-applicable' vs 'institutional-host-no-checksum': non-match; eng:integrity='not-applicable' vs 'third-party-host-no-checksum': non-match; eng:integrity='not-applicable' vs 'mutable-no-checksum': non-match; eng:integrity='not-applicable' vs 'checksum-published-not-recomputed': non-match; eng:integrity='not-applicable' vs 'verification-failed': non-match |
| ✕ non-match | Training run: output_error, order 6 | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | LTI state-space model (order 6, output_error) | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match; eng:integrity='checksum-verified' vs 'institutional-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'third-party-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'mutable-no-checksum': non-match; eng:integrity='checksum-verified' vs 'checksum-published-not-recomputed': non-match; eng:integrity='checksum-verified' vs 'verification-failed': non-match |

OPTIMADE filters (two calls):

- DEFINITELY: `(_eng_lifecycle = "legacy-unversioned" AND _eng_identitystrength = "proxy" AND (_eng_integrity = "institutional-host-no-checksum" OR _eng_integrity = "third-party-host-no-checksum" OR _eng_integrity = "mutable-no-checksum" OR _eng_integrity = "checksum-published-not-recomputed" OR _eng_integrity = "verification-failed"))`
- POSSIBLY: `((_eng_lifecycle = "legacy-unversioned" OR _eng_lifecycle IS UNKNOWN) AND (_eng_identitystrength = "proxy" OR _eng_identitystrength IS UNKNOWN) AND ((_eng_integrity = "institutional-host-no-checksum" OR _eng_integrity IS UNKNOWN) OR (_eng_integrity = "third-party-host-no-checksum" OR _eng_integrity IS UNKNOWN) OR (_eng_integrity = "mutable-no-checksum" OR _eng_integrity IS UNKNOWN) OR (_eng_integrity = "checksum-published-not-recomputed" OR _eng_integrity IS UNKNOWN) OR (_eng_integrity = "verification-failed" OR _eng_integrity IS UNKNOWN)))`
- Check against the evaluator: passed

### CQ7

match 1, indeterminate 0 (0%), non-match 28

| Outcome | Record | Deciding clauses |
|---|---|---|
| ✓ match | Burgers kernel-ridge surrogate v2 | all clauses true |
| ✕ non-match | Burgers solver output (all samples) | eng:assetType='dataset' vs 'trained-model': non-match |
| ✕ non-match | Burgers test split | eng:assetType='dataset' vs 'trained-model': non-match |
| ✕ non-match | Burgers training split A | eng:assetType='dataset' vs 'trained-model': non-match |
| ✕ non-match | Burgers training split B | eng:assetType='dataset' vs 'trained-model': non-match |
| ✕ non-match | Python environment of the Burgers simulation and surrogate runs | eng:assetType='execution-environment' vs 'trained-model': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v1 | envelope_covers eng:envelopeRe [30.0, 45.0]: [10.057617281538382, 24.958876423662893] (envelope-complete) -> non-match |
| ✕ non-match | Burgers simulation campaign | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Training run of surrogate v1 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Training run of surrogate v2 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Validation run of surrogate v1 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Validation run of surrogate v2 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Validation of surrogate v1 on the independent test split | eng:assetType='validation-record' vs 'trained-model': non-match |
| ✕ non-match | Validation of surrogate v2 on the independent test split | eng:assetType='validation-record' vs 'trained-model': non-match |
| ✕ non-match | Processed east-component acceleration at Novellara, event IT-2012-0008 | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:strong-motion-seismology:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | BistableX experimental component of v1.0.0 archive | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:energy-harvesting:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | TOP: Topology Optimization Process dataset | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:topology-optimization:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | JHTDB channel flow | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:turbulence:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | JHTDB separate channel-flow DNS at Re_tau ≈5185.897 | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:turbulence:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | Ford Focus Diesel: hood, engine idling | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:field-vibration:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | W-H benchmark: official split and free-run RMSE | eng:assetType='benchmark-definition' vs 'trained-model': non-match |
| ✕ non-match | Test RMSE of the open LTI model | eng:assetType='benchmark-result' vs 'trained-model': non-match |
| ✕ non-match | Published LTI baseline | eng:assetType='benchmark-result' vs 'trained-model': non-match |
| ✕ non-match | Wiener-Hammerstein benchmark: measured input/output | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:nonlinear-system-identification:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | Python environment of this training/evaluation run | eng:assetType='execution-environment' vs 'trained-model': non-match |
| ✕ non-match | Evaluation run: free-run simulation on the test split | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Published LTI evaluation (MATLAB ssest, 6 states) | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Training run: output_error, order 6 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | LTI state-space model (order 6, output_error) | eng:domainNamespace='urn:dce:domain-extension:nonlinear-system-identification:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |

OPTIMADE filters (two calls):

- DEFINITELY: `(_eng_assettype = "trained-model" AND _eng_domainnamespace = "urn:dce:domain-extension:pde-surrogate:0.2" AND ((_eng_envre_status = "complete" OR _eng_envre_status = "partial") AND (_eng_envre_min <= 30.0 AND _eng_envre_max >= 45.0) AND _eng_envre_unit = "UNITLESS"))`
- POSSIBLY: `((_eng_assettype = "trained-model" OR _eng_assettype IS UNKNOWN) AND (_eng_domainnamespace = "urn:dce:domain-extension:pde-surrogate:0.2" OR _eng_domainnamespace IS UNKNOWN) AND (((_eng_envre_status = "complete" OR _eng_envre_status = "partial") AND (_eng_envre_min <= 30.0 AND _eng_envre_max >= 45.0) AND _eng_envre_unit = "UNITLESS") OR _eng_envre_status IS UNKNOWN OR _eng_envre_status = "partial" OR _eng_envre_status = "unknown" OR _eng_envre_status = "incompatible" OR _eng_envre_unit IS UNKNOWN OR NOT _eng_envre_unit = "UNITLESS"))`
- Check against the evaluator: passed

### CQ8

match 0, indeterminate 0 (0%), non-match 29

| Outcome | Record | Deciding clauses |
|---|---|---|
| ✕ non-match | Burgers solver output (all samples) | eng:assetType='dataset' vs 'trained-model': non-match |
| ✕ non-match | Burgers test split | eng:assetType='dataset' vs 'trained-model': non-match |
| ✕ non-match | Burgers training split A | eng:assetType='dataset' vs 'trained-model': non-match |
| ✕ non-match | Burgers training split B | eng:assetType='dataset' vs 'trained-model': non-match |
| ✕ non-match | Python environment of the Burgers simulation and surrogate runs | eng:assetType='execution-environment' vs 'trained-model': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v1 | envelope_covers eng:envelopeRe [30.0, 45.0]: [10.057617281538382, 24.958876423662893] (envelope-complete) -> non-match; accuracy [30.0, 45.0] (error <= 0.02 for >= 90%): fraction within 0.02: 0.0109 (n = 92) -> non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v2 | accuracy [30.0, 45.0] (error <= 0.02 for >= 90%): fraction within 0.02: 0.4565 (n = 92) -> non-match |
| ✕ non-match | Burgers simulation campaign | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Training run of surrogate v1 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Training run of surrogate v2 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Validation run of surrogate v1 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Validation run of surrogate v2 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Validation of surrogate v1 on the independent test split | eng:assetType='validation-record' vs 'trained-model': non-match |
| ✕ non-match | Validation of surrogate v2 on the independent test split | eng:assetType='validation-record' vs 'trained-model': non-match |
| ✕ non-match | Processed east-component acceleration at Novellara, event IT-2012-0008 | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:strong-motion-seismology:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | BistableX experimental component of v1.0.0 archive | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:energy-harvesting:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | TOP: Topology Optimization Process dataset | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:topology-optimization:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | JHTDB channel flow | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:turbulence:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | JHTDB separate channel-flow DNS at Re_tau ≈5185.897 | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:turbulence:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | Ford Focus Diesel: hood, engine idling | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:field-vibration:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | W-H benchmark: official split and free-run RMSE | eng:assetType='benchmark-definition' vs 'trained-model': non-match |
| ✕ non-match | Test RMSE of the open LTI model | eng:assetType='benchmark-result' vs 'trained-model': non-match |
| ✕ non-match | Published LTI baseline | eng:assetType='benchmark-result' vs 'trained-model': non-match |
| ✕ non-match | Wiener-Hammerstein benchmark: measured input/output | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:nonlinear-system-identification:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | Python environment of this training/evaluation run | eng:assetType='execution-environment' vs 'trained-model': non-match |
| ✕ non-match | Evaluation run: free-run simulation on the test split | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Published LTI evaluation (MATLAB ssest, 6 states) | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Training run: output_error, order 6 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | LTI state-space model (order 6, output_error) | eng:domainNamespace='urn:dce:domain-extension:nonlinear-system-identification:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |

OPTIMADE filters (two calls):

- DEFINITELY: `(_eng_assettype = "trained-model" AND _eng_domainnamespace = "urn:dce:domain-extension:pde-surrogate:0.2" AND ((_eng_envre_status = "complete" OR _eng_envre_status = "partial") AND (_eng_envre_min <= 30.0 AND _eng_envre_max >= 45.0) AND _eng_envre_unit = "UNITLESS") AND _eng_acc_re_30_45_rl2_0p02 >= 0.9)`
- POSSIBLY: `((_eng_assettype = "trained-model" OR _eng_assettype IS UNKNOWN) AND (_eng_domainnamespace = "urn:dce:domain-extension:pde-surrogate:0.2" OR _eng_domainnamespace IS UNKNOWN) AND (((_eng_envre_status = "complete" OR _eng_envre_status = "partial") AND (_eng_envre_min <= 30.0 AND _eng_envre_max >= 45.0) AND _eng_envre_unit = "UNITLESS") OR _eng_envre_status IS UNKNOWN OR _eng_envre_status = "partial" OR _eng_envre_status = "unknown" OR _eng_envre_status = "incompatible" OR _eng_envre_unit IS UNKNOWN OR NOT _eng_envre_unit = "UNITLESS") AND (_eng_acc_re_30_45_rl2_0p02 >= 0.9 OR _eng_acc_re_30_45_rl2_0p02 IS UNKNOWN))`
- Check against the evaluator: passed

## World assumption: open

### CQ1

match 1, indeterminate 0 (0%), non-match 28

| Outcome | Record | Deciding clauses |
|---|---|---|
| ✓ match | JHTDB channel flow | all clauses true |
| ✕ non-match | Burgers solver output (all samples) | eng:nx >= 2048: 1024 -> non-match |
| ✕ non-match | Burgers test split | eng:nx >= 2048: 1024 -> non-match |
| ✕ non-match | Burgers training split A | eng:nx >= 2048: 1024 -> non-match |
| ✕ non-match | Burgers training split B | eng:nx >= 2048: 1024 -> non-match |
| ✕ non-match | Python environment of the Burgers simulation and surrogate runs | eng:assetType='execution-environment' vs 'dataset': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v1 | eng:assetType='trained-model' vs 'dataset': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v2 | eng:assetType='trained-model' vs 'dataset': non-match |
| ✕ non-match | Burgers simulation campaign | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Training run of surrogate v1 | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Training run of surrogate v2 | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Validation run of surrogate v1 | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Validation run of surrogate v2 | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Validation of surrogate v1 on the independent test split | eng:assetType='validation-record' vs 'dataset': non-match |
| ✕ non-match | Validation of surrogate v2 on the independent test split | eng:assetType='validation-record' vs 'dataset': non-match |
| ✕ non-match | Processed east-component acceleration at Novellara, event IT-2012-0008 | eng:dataOrigin='field-monitoring' vs 'simulation': non-match |
| ✕ non-match | BistableX experimental component of v1.0.0 archive | eng:dataOrigin='experiment' vs 'simulation': non-match |
| ✕ non-match | TOP: Topology Optimization Process dataset | eng:nx >= 2048: 40 -> non-match |
| ✕ non-match | JHTDB separate channel-flow DNS at Re_tau ≈5185.897 | overlaps eng:frictionReynoldsNumber [900, 1100]: [5185.897, 5185.897] (uncertain) -> non-match |
| ✕ non-match | Ford Focus Diesel: hood, engine idling | eng:dataOrigin='field-monitoring' vs 'simulation': non-match |
| ✕ non-match | W-H benchmark: official split and free-run RMSE | eng:assetType='benchmark-definition' vs 'dataset': non-match |
| ✕ non-match | Test RMSE of the open LTI model | eng:assetType='benchmark-result' vs 'dataset': non-match; eng:dataOrigin='experiment' vs 'simulation': non-match |
| ✕ non-match | Published LTI baseline | eng:assetType='benchmark-result' vs 'dataset': non-match; eng:dataOrigin='experiment' vs 'simulation': non-match |
| ✕ non-match | Wiener-Hammerstein benchmark: measured input/output | eng:dataOrigin='experiment' vs 'simulation': non-match |
| ✕ non-match | Python environment of this training/evaluation run | eng:assetType='execution-environment' vs 'dataset': non-match |
| ✕ non-match | Evaluation run: free-run simulation on the test split | eng:assetType='workflow-run' vs 'dataset': non-match; eng:dataOrigin='experiment' vs 'simulation': non-match |
| ✕ non-match | Published LTI evaluation (MATLAB ssest, 6 states) | eng:assetType='workflow-run' vs 'dataset': non-match; eng:dataOrigin='experiment' vs 'simulation': non-match |
| ✕ non-match | Training run: output_error, order 6 | eng:assetType='workflow-run' vs 'dataset': non-match; eng:dataOrigin='experiment' vs 'simulation': non-match |
| ✕ non-match | LTI state-space model (order 6, output_error) | eng:assetType='trained-model' vs 'dataset': non-match; eng:dataOrigin='experiment' vs 'simulation': non-match |

OPTIMADE filters (two calls):

- DEFINITELY: `(_eng_assettype = "dataset" AND _eng_data_origin = "simulation" AND (((_eng_re_tau_min >= 900 AND _eng_re_tau_max <= 1100) OR (_eng_re_tau_kind = "range" AND ((_eng_re_tau_min >= 900 AND _eng_re_tau_min <= 1100) OR (_eng_re_tau_max >= 900 AND _eng_re_tau_max <= 1100)))) AND _eng_re_tau_unit = "UNITLESS") AND _eng_nx >= 2048)`
- POSSIBLY: `((_eng_assettype = "dataset" OR _eng_assettype IS UNKNOWN) AND (_eng_data_origin = "simulation" OR _eng_data_origin IS UNKNOWN) AND (((_eng_re_tau_min <= 1100 AND _eng_re_tau_max >= 900) OR (_eng_re_tau_min IS UNKNOWN OR _eng_re_tau_max IS UNKNOWN OR _eng_re_tau_kind IS UNKNOWN)) OR _eng_re_tau_unit IS UNKNOWN OR NOT _eng_re_tau_unit = "UNITLESS") AND (_eng_nx >= 2048 OR _eng_nx IS UNKNOWN))`
- Check against the evaluator: passed

### CQ2

match 5, indeterminate 0 (0%), non-match 24

| Outcome | Record | Deciding clauses |
|---|---|---|
| ✓ match | Burgers solver output (all samples) | all clauses true |
| ✓ match | Burgers test split | all clauses true |
| ✓ match | Burgers training split A | all clauses true |
| ✓ match | Burgers training split B | all clauses true |
| ✓ match | TOP: Topology Optimization Process dataset | all clauses true |
| ✕ non-match | Python environment of the Burgers simulation and surrogate runs | eng:assetType='execution-environment' vs 'dataset': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v1 | eng:assetType='trained-model' vs 'dataset': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v2 | eng:assetType='trained-model' vs 'dataset': non-match |
| ✕ non-match | Burgers simulation campaign | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Training run of surrogate v1 | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Training run of surrogate v2 | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Validation run of surrogate v1 | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Validation run of surrogate v2 | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Validation of surrogate v1 on the independent test split | eng:assetType='validation-record' vs 'dataset': non-match |
| ✕ non-match | Validation of surrogate v2 on the independent test split | eng:assetType='validation-record' vs 'dataset': non-match |
| ✕ non-match | Processed east-component acceleration at Novellara, event IT-2012-0008 | eng:evidenceKind='field-monitoring' vs 'simulation': non-match; eng:reproducibility='described' vs 'reconstructable': non-match; eng:reproducibility='described' vs 'replayable': non-match |
| ✕ non-match | BistableX experimental component of v1.0.0 archive | eng:evidenceKind='experiment' vs 'simulation': non-match; eng:reproducibility='described' vs 'reconstructable': non-match; eng:reproducibility='described' vs 'replayable': non-match |
| ✕ non-match | JHTDB channel flow | eng:reproducibility='none' vs 'reconstructable': non-match; eng:reproducibility='none' vs 'replayable': non-match |
| ✕ non-match | JHTDB separate channel-flow DNS at Re_tau ≈5185.897 | eng:reproducibility='none' vs 'reconstructable': non-match; eng:reproducibility='none' vs 'replayable': non-match |
| ✕ non-match | Ford Focus Diesel: hood, engine idling | eng:evidenceKind='field-monitoring' vs 'simulation': non-match; eng:reproducibility='described' vs 'reconstructable': non-match; eng:reproducibility='described' vs 'replayable': non-match |
| ✕ non-match | W-H benchmark: official split and free-run RMSE | eng:assetType='benchmark-definition' vs 'dataset': non-match |
| ✕ non-match | Test RMSE of the open LTI model | eng:assetType='benchmark-result' vs 'dataset': non-match |
| ✕ non-match | Published LTI baseline | eng:assetType='benchmark-result' vs 'dataset': non-match |
| ✕ non-match | Wiener-Hammerstein benchmark: measured input/output | eng:evidenceKind='experiment' vs 'simulation': non-match; eng:reproducibility='described' vs 'reconstructable': non-match; eng:reproducibility='described' vs 'replayable': non-match |
| ✕ non-match | Python environment of this training/evaluation run | eng:assetType='execution-environment' vs 'dataset': non-match |
| ✕ non-match | Evaluation run: free-run simulation on the test split | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Published LTI evaluation (MATLAB ssest, 6 states) | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Training run: output_error, order 6 | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | LTI state-space model (order 6, output_error) | eng:assetType='trained-model' vs 'dataset': non-match |

OPTIMADE filters (two calls):

- DEFINITELY: `(_eng_assettype = "dataset" AND _eng_evidencekind = "simulation" AND (_eng_reproducibility = "reconstructable" OR _eng_reproducibility = "replayable"))`
- POSSIBLY: `((_eng_assettype = "dataset" OR _eng_assettype IS UNKNOWN) AND (_eng_evidencekind = "simulation" OR _eng_evidencekind IS UNKNOWN) AND ((_eng_reproducibility = "reconstructable" OR _eng_reproducibility IS UNKNOWN) OR (_eng_reproducibility = "replayable" OR _eng_reproducibility IS UNKNOWN)))`
- Check against the evaluator: passed

### CQ3

match 4, indeterminate 0 (0%), non-match 25

| Outcome | Record | Deciding clauses |
|---|---|---|
| ✓ match | BistableX experimental component of v1.0.0 archive | all clauses true |
| ✓ match | TOP: Topology Optimization Process dataset | all clauses true |
| ✓ match | Ford Focus Diesel: hood, engine idling | all clauses true |
| ✓ match | Wiener-Hammerstein benchmark: measured input/output | all clauses true |
| ✕ non-match | Burgers solver output (all samples) | eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Burgers test split | eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Burgers training split A | eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Burgers training split B | eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Python environment of the Burgers simulation and surrogate runs | eng:assetType='execution-environment' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v1 | eng:assetType='trained-model' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v2 | eng:assetType='trained-model' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Burgers simulation campaign | eng:assetType='workflow-run' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Training run of surrogate v1 | eng:assetType='workflow-run' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Training run of surrogate v2 | eng:assetType='workflow-run' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Validation run of surrogate v1 | eng:assetType='workflow-run' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Validation run of surrogate v2 | eng:assetType='workflow-run' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Validation of surrogate v1 on the independent test split | eng:assetType='validation-record' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Validation of surrogate v2 on the independent test split | eng:assetType='validation-record' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Processed east-component acceleration at Novellara, event IT-2012-0008 | eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | JHTDB channel flow | eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | JHTDB separate channel-flow DNS at Re_tau ≈5185.897 | eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | W-H benchmark: official split and free-run RMSE | eng:assetType='benchmark-definition' vs 'dataset': non-match; eng:trainingUse='not-applicable' vs 'undetermined': non-match |
| ✕ non-match | Test RMSE of the open LTI model | eng:assetType='benchmark-result' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Published LTI baseline | eng:assetType='benchmark-result' vs 'dataset': non-match |
| ✕ non-match | Python environment of this training/evaluation run | eng:assetType='execution-environment' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Evaluation run: free-run simulation on the test split | eng:assetType='workflow-run' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | Published LTI evaluation (MATLAB ssest, 6 states) | eng:assetType='workflow-run' vs 'dataset': non-match |
| ✕ non-match | Training run: output_error, order 6 | eng:assetType='workflow-run' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |
| ✕ non-match | LTI state-space model (order 6, output_error) | eng:assetType='trained-model' vs 'dataset': non-match; eng:trainingUse='conditional-permission' vs 'undetermined': non-match |

OPTIMADE filters (two calls):

- DEFINITELY: `(_eng_assettype = "dataset" AND _eng_traininguse = "undetermined")`
- POSSIBLY: `((_eng_assettype = "dataset" OR _eng_assettype IS UNKNOWN) AND (_eng_traininguse = "undetermined" OR _eng_traininguse IS UNKNOWN))`
- Check against the evaluator: passed

### CQ4

match 0, indeterminate 0 (0%), non-match 29

| Outcome | Record | Deciding clauses |
|---|---|---|
| ✕ non-match | Burgers solver output (all samples) | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:pde-surrogate:0.2' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | Burgers test split | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:pde-surrogate:0.2' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | Burgers training split A | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:pde-surrogate:0.2' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | Burgers training split B | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:pde-surrogate:0.2' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | Python environment of the Burgers simulation and surrogate runs | eng:assetType='execution-environment' vs 'trained-model': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v1 | eng:domainNamespace='urn:dce:domain-extension:pde-surrogate:0.2' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v2 | eng:domainNamespace='urn:dce:domain-extension:pde-surrogate:0.2' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | Burgers simulation campaign | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Training run of surrogate v1 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Training run of surrogate v2 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Validation run of surrogate v1 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Validation run of surrogate v2 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Validation of surrogate v1 on the independent test split | eng:assetType='validation-record' vs 'trained-model': non-match |
| ✕ non-match | Validation of surrogate v2 on the independent test split | eng:assetType='validation-record' vs 'trained-model': non-match |
| ✕ non-match | Processed east-component acceleration at Novellara, event IT-2012-0008 | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:strong-motion-seismology:0.1' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | BistableX experimental component of v1.0.0 archive | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:energy-harvesting:0.1' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | TOP: Topology Optimization Process dataset | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:topology-optimization:0.1' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | JHTDB channel flow | eng:assetType='dataset' vs 'trained-model': non-match |
| ✕ non-match | JHTDB separate channel-flow DNS at Re_tau ≈5185.897 | eng:assetType='dataset' vs 'trained-model': non-match |
| ✕ non-match | Ford Focus Diesel: hood, engine idling | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:field-vibration:0.1' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | W-H benchmark: official split and free-run RMSE | eng:assetType='benchmark-definition' vs 'trained-model': non-match |
| ✕ non-match | Test RMSE of the open LTI model | eng:assetType='benchmark-result' vs 'trained-model': non-match |
| ✕ non-match | Published LTI baseline | eng:assetType='benchmark-result' vs 'trained-model': non-match |
| ✕ non-match | Wiener-Hammerstein benchmark: measured input/output | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:nonlinear-system-identification:0.1' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |
| ✕ non-match | Python environment of this training/evaluation run | eng:assetType='execution-environment' vs 'trained-model': non-match |
| ✕ non-match | Evaluation run: free-run simulation on the test split | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Published LTI evaluation (MATLAB ssest, 6 states) | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Training run: output_error, order 6 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | LTI state-space model (order 6, output_error) | eng:domainNamespace='urn:dce:domain-extension:nonlinear-system-identification:0.1' vs 'urn:dce:domain-extension:turbulence:0.1': non-match |

OPTIMADE filters (two calls):

- DEFINITELY: `(_eng_assettype = "trained-model" AND _eng_domainnamespace = "urn:dce:domain-extension:turbulence:0.1" AND ((_eng_envretau_status = "complete" OR _eng_envretau_status = "partial") AND (_eng_envretau_min <= 1000 AND _eng_envretau_max >= 1000) AND _eng_envretau_unit = "UNITLESS"))`
- POSSIBLY: `((_eng_assettype = "trained-model" OR _eng_assettype IS UNKNOWN) AND (_eng_domainnamespace = "urn:dce:domain-extension:turbulence:0.1" OR _eng_domainnamespace IS UNKNOWN) AND (((_eng_envretau_status = "complete" OR _eng_envretau_status = "partial") AND (_eng_envretau_min <= 1000 AND _eng_envretau_max >= 1000) AND _eng_envretau_unit = "UNITLESS") OR _eng_envretau_status IS UNKNOWN OR _eng_envretau_status = "partial" OR _eng_envretau_status = "unknown" OR _eng_envretau_status = "incompatible" OR _eng_envretau_unit IS UNKNOWN OR NOT _eng_envretau_unit = "UNITLESS"))`
- Check against the evaluator: passed

### CQ5

match 0, indeterminate 0 (0%), non-match 29

| Outcome | Record | Deciding clauses |
|---|---|---|
| ✕ non-match | Burgers solver output (all samples) | eng:assetType='dataset' vs 'benchmark-result': non-match; eng:generatingResolution='local' vs 'persistent': non-match |
| ✕ non-match | Burgers test split | eng:assetType='dataset' vs 'benchmark-result': non-match; eng:generatingResolution='local' vs 'persistent': non-match |
| ✕ non-match | Burgers training split A | eng:assetType='dataset' vs 'benchmark-result': non-match; eng:generatingResolution='local' vs 'persistent': non-match |
| ✕ non-match | Burgers training split B | eng:assetType='dataset' vs 'benchmark-result': non-match; eng:generatingResolution='local' vs 'persistent': non-match |
| ✕ non-match | Python environment of the Burgers simulation and surrogate runs | eng:assetType='execution-environment' vs 'benchmark-result': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v1 | eng:assetType='trained-model' vs 'benchmark-result': non-match; eng:generatingResolution='local' vs 'persistent': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v2 | eng:assetType='trained-model' vs 'benchmark-result': non-match; eng:generatingResolution='local' vs 'persistent': non-match |
| ✕ non-match | Burgers simulation campaign | eng:assetType='workflow-run' vs 'benchmark-result': non-match |
| ✕ non-match | Training run of surrogate v1 | eng:assetType='workflow-run' vs 'benchmark-result': non-match |
| ✕ non-match | Training run of surrogate v2 | eng:assetType='workflow-run' vs 'benchmark-result': non-match |
| ✕ non-match | Validation run of surrogate v1 | eng:assetType='workflow-run' vs 'benchmark-result': non-match |
| ✕ non-match | Validation run of surrogate v2 | eng:assetType='workflow-run' vs 'benchmark-result': non-match |
| ✕ non-match | Validation of surrogate v1 on the independent test split | eng:assetType='validation-record' vs 'benchmark-result': non-match; eng:generatingResolution='local' vs 'persistent': non-match |
| ✕ non-match | Validation of surrogate v2 on the independent test split | eng:assetType='validation-record' vs 'benchmark-result': non-match; eng:generatingResolution='local' vs 'persistent': non-match |
| ✕ non-match | Processed east-component acceleration at Novellara, event IT-2012-0008 | eng:assetType='dataset' vs 'benchmark-result': non-match |
| ✕ non-match | BistableX experimental component of v1.0.0 archive | eng:assetType='dataset' vs 'benchmark-result': non-match |
| ✕ non-match | TOP: Topology Optimization Process dataset | eng:assetType='dataset' vs 'benchmark-result': non-match |
| ✕ non-match | JHTDB channel flow | eng:assetType='dataset' vs 'benchmark-result': non-match |
| ✕ non-match | JHTDB separate channel-flow DNS at Re_tau ≈5185.897 | eng:assetType='dataset' vs 'benchmark-result': non-match |
| ✕ non-match | Ford Focus Diesel: hood, engine idling | eng:assetType='dataset' vs 'benchmark-result': non-match |
| ✕ non-match | W-H benchmark: official split and free-run RMSE | eng:assetType='benchmark-definition' vs 'benchmark-result': non-match |
| ✕ non-match | Test RMSE of the open LTI model | eng:benchmarkResolution='local' vs 'persistent': non-match; eng:generatingResolution='local' vs 'persistent': non-match |
| ✕ non-match | Published LTI baseline | eng:benchmarkResolution='local' vs 'persistent': non-match; eng:generatingResolution='local' vs 'persistent': non-match |
| ✕ non-match | Wiener-Hammerstein benchmark: measured input/output | eng:assetType='dataset' vs 'benchmark-result': non-match |
| ✕ non-match | Python environment of this training/evaluation run | eng:assetType='execution-environment' vs 'benchmark-result': non-match |
| ✕ non-match | Evaluation run: free-run simulation on the test split | eng:assetType='workflow-run' vs 'benchmark-result': non-match |
| ✕ non-match | Published LTI evaluation (MATLAB ssest, 6 states) | eng:assetType='workflow-run' vs 'benchmark-result': non-match |
| ✕ non-match | Training run: output_error, order 6 | eng:assetType='workflow-run' vs 'benchmark-result': non-match |
| ✕ non-match | LTI state-space model (order 6, output_error) | eng:assetType='trained-model' vs 'benchmark-result': non-match; eng:generatingResolution='local' vs 'persistent': non-match |

OPTIMADE filters (two calls):

- DEFINITELY: `(_eng_assettype = "benchmark-result" AND _eng_benchmarkresolution = "persistent" AND _eng_generatingresolution = "persistent")`
- POSSIBLY: `((_eng_assettype = "benchmark-result" OR _eng_assettype IS UNKNOWN) AND (_eng_benchmarkresolution = "persistent" OR _eng_benchmarkresolution IS UNKNOWN) AND (_eng_generatingresolution = "persistent" OR _eng_generatingresolution IS UNKNOWN))`
- Check against the evaluator: passed

### CQ6

match 5, indeterminate 1 (3%), non-match 23

| Outcome | Record | Deciding clauses |
|---|---|---|
| ✓ match | Processed east-component acceleration at Novellara, event IT-2012-0008 | all clauses true |
| ✓ match | TOP: Topology Optimization Process dataset | all clauses true |
| ✓ match | JHTDB channel flow | all clauses true |
| ✓ match | JHTDB separate channel-flow DNS at Re_tau ≈5185.897 | all clauses true |
| ✓ match | Wiener-Hammerstein benchmark: measured input/output | all clauses true |
| ? indeterminate | Ford Focus Diesel: hood, engine idling | eng:integrity='unknown' vs 'institutional-host-no-checksum': indeterminate; eng:integrity='unknown' vs 'third-party-host-no-checksum': indeterminate; eng:integrity='unknown' vs 'mutable-no-checksum': indeterminate; eng:integrity='unknown' vs 'checksum-published-not-recomputed': indeterminate; eng:integrity='unknown' vs 'verification-failed': indeterminate |
| ✕ non-match | Burgers solver output (all samples) | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match; eng:integrity='checksum-verified' vs 'institutional-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'third-party-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'mutable-no-checksum': non-match; eng:integrity='checksum-verified' vs 'checksum-published-not-recomputed': non-match; eng:integrity='checksum-verified' vs 'verification-failed': non-match |
| ✕ non-match | Burgers test split | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match; eng:integrity='checksum-verified' vs 'institutional-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'third-party-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'mutable-no-checksum': non-match; eng:integrity='checksum-verified' vs 'checksum-published-not-recomputed': non-match; eng:integrity='checksum-verified' vs 'verification-failed': non-match |
| ✕ non-match | Burgers training split A | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match; eng:integrity='checksum-verified' vs 'institutional-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'third-party-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'mutable-no-checksum': non-match; eng:integrity='checksum-verified' vs 'checksum-published-not-recomputed': non-match; eng:integrity='checksum-verified' vs 'verification-failed': non-match |
| ✕ non-match | Burgers training split B | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match; eng:integrity='checksum-verified' vs 'institutional-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'third-party-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'mutable-no-checksum': non-match; eng:integrity='checksum-verified' vs 'checksum-published-not-recomputed': non-match; eng:integrity='checksum-verified' vs 'verification-failed': non-match |
| ✕ non-match | Python environment of the Burgers simulation and surrogate runs | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v1 | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match; eng:integrity='checksum-verified' vs 'institutional-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'third-party-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'mutable-no-checksum': non-match; eng:integrity='checksum-verified' vs 'checksum-published-not-recomputed': non-match; eng:integrity='checksum-verified' vs 'verification-failed': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v2 | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match; eng:integrity='checksum-verified' vs 'institutional-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'third-party-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'mutable-no-checksum': non-match; eng:integrity='checksum-verified' vs 'checksum-published-not-recomputed': non-match; eng:integrity='checksum-verified' vs 'verification-failed': non-match |
| ✕ non-match | Burgers simulation campaign | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | Training run of surrogate v1 | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | Training run of surrogate v2 | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | Validation run of surrogate v1 | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | Validation run of surrogate v2 | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | Validation of surrogate v1 on the independent test split | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | Validation of surrogate v2 on the independent test split | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | BistableX experimental component of v1.0.0 archive | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='direct' vs 'proxy': non-match; eng:integrity='checksum-verified' vs 'institutional-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'third-party-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'mutable-no-checksum': non-match; eng:integrity='checksum-verified' vs 'checksum-published-not-recomputed': non-match; eng:integrity='checksum-verified' vs 'verification-failed': non-match |
| ✕ non-match | W-H benchmark: official split and free-run RMSE | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match |
| ✕ non-match | Test RMSE of the open LTI model | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | Published LTI baseline | eng:integrity='not-applicable' vs 'institutional-host-no-checksum': non-match; eng:integrity='not-applicable' vs 'third-party-host-no-checksum': non-match; eng:integrity='not-applicable' vs 'mutable-no-checksum': non-match; eng:integrity='not-applicable' vs 'checksum-published-not-recomputed': non-match; eng:integrity='not-applicable' vs 'verification-failed': non-match |
| ✕ non-match | Python environment of this training/evaluation run | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | Evaluation run: free-run simulation on the test split | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | Published LTI evaluation (MATLAB ssest, 6 states) | eng:integrity='not-applicable' vs 'institutional-host-no-checksum': non-match; eng:integrity='not-applicable' vs 'third-party-host-no-checksum': non-match; eng:integrity='not-applicable' vs 'mutable-no-checksum': non-match; eng:integrity='not-applicable' vs 'checksum-published-not-recomputed': non-match; eng:integrity='not-applicable' vs 'verification-failed': non-match |
| ✕ non-match | Training run: output_error, order 6 | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match |
| ✕ non-match | LTI state-space model (order 6, output_error) | eng:lifecycle='versioned-active' vs 'legacy-unversioned': non-match; eng:identityStrength='annotation' vs 'proxy': non-match; eng:integrity='checksum-verified' vs 'institutional-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'third-party-host-no-checksum': non-match; eng:integrity='checksum-verified' vs 'mutable-no-checksum': non-match; eng:integrity='checksum-verified' vs 'checksum-published-not-recomputed': non-match; eng:integrity='checksum-verified' vs 'verification-failed': non-match |

OPTIMADE filters (two calls):

- DEFINITELY: `(_eng_lifecycle = "legacy-unversioned" AND _eng_identitystrength = "proxy" AND (_eng_integrity = "institutional-host-no-checksum" OR _eng_integrity = "third-party-host-no-checksum" OR _eng_integrity = "mutable-no-checksum" OR _eng_integrity = "checksum-published-not-recomputed" OR _eng_integrity = "verification-failed"))`
- POSSIBLY: `((_eng_lifecycle = "legacy-unversioned" OR _eng_lifecycle IS UNKNOWN) AND (_eng_identitystrength = "proxy" OR _eng_identitystrength IS UNKNOWN) AND ((_eng_integrity = "institutional-host-no-checksum" OR _eng_integrity IS UNKNOWN) OR (_eng_integrity = "third-party-host-no-checksum" OR _eng_integrity IS UNKNOWN) OR (_eng_integrity = "mutable-no-checksum" OR _eng_integrity IS UNKNOWN) OR (_eng_integrity = "checksum-published-not-recomputed" OR _eng_integrity IS UNKNOWN) OR (_eng_integrity = "verification-failed" OR _eng_integrity IS UNKNOWN)))`
- Check against the evaluator: passed

### CQ7

match 1, indeterminate 0 (0%), non-match 28

| Outcome | Record | Deciding clauses |
|---|---|---|
| ✓ match | Burgers kernel-ridge surrogate v2 | all clauses true |
| ✕ non-match | Burgers solver output (all samples) | eng:assetType='dataset' vs 'trained-model': non-match |
| ✕ non-match | Burgers test split | eng:assetType='dataset' vs 'trained-model': non-match |
| ✕ non-match | Burgers training split A | eng:assetType='dataset' vs 'trained-model': non-match |
| ✕ non-match | Burgers training split B | eng:assetType='dataset' vs 'trained-model': non-match |
| ✕ non-match | Python environment of the Burgers simulation and surrogate runs | eng:assetType='execution-environment' vs 'trained-model': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v1 | envelope_covers eng:envelopeRe [30.0, 45.0]: [10.057617281538382, 24.958876423662893] (envelope-complete) -> non-match |
| ✕ non-match | Burgers simulation campaign | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Training run of surrogate v1 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Training run of surrogate v2 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Validation run of surrogate v1 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Validation run of surrogate v2 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Validation of surrogate v1 on the independent test split | eng:assetType='validation-record' vs 'trained-model': non-match |
| ✕ non-match | Validation of surrogate v2 on the independent test split | eng:assetType='validation-record' vs 'trained-model': non-match |
| ✕ non-match | Processed east-component acceleration at Novellara, event IT-2012-0008 | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:strong-motion-seismology:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | BistableX experimental component of v1.0.0 archive | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:energy-harvesting:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | TOP: Topology Optimization Process dataset | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:topology-optimization:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | JHTDB channel flow | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:turbulence:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | JHTDB separate channel-flow DNS at Re_tau ≈5185.897 | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:turbulence:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | Ford Focus Diesel: hood, engine idling | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:field-vibration:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | W-H benchmark: official split and free-run RMSE | eng:assetType='benchmark-definition' vs 'trained-model': non-match |
| ✕ non-match | Test RMSE of the open LTI model | eng:assetType='benchmark-result' vs 'trained-model': non-match |
| ✕ non-match | Published LTI baseline | eng:assetType='benchmark-result' vs 'trained-model': non-match |
| ✕ non-match | Wiener-Hammerstein benchmark: measured input/output | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:nonlinear-system-identification:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | Python environment of this training/evaluation run | eng:assetType='execution-environment' vs 'trained-model': non-match |
| ✕ non-match | Evaluation run: free-run simulation on the test split | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Published LTI evaluation (MATLAB ssest, 6 states) | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Training run: output_error, order 6 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | LTI state-space model (order 6, output_error) | eng:domainNamespace='urn:dce:domain-extension:nonlinear-system-identification:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |

OPTIMADE filters (two calls):

- DEFINITELY: `(_eng_assettype = "trained-model" AND _eng_domainnamespace = "urn:dce:domain-extension:pde-surrogate:0.2" AND ((_eng_envre_status = "complete" OR _eng_envre_status = "partial") AND (_eng_envre_min <= 30.0 AND _eng_envre_max >= 45.0) AND _eng_envre_unit = "UNITLESS"))`
- POSSIBLY: `((_eng_assettype = "trained-model" OR _eng_assettype IS UNKNOWN) AND (_eng_domainnamespace = "urn:dce:domain-extension:pde-surrogate:0.2" OR _eng_domainnamespace IS UNKNOWN) AND (((_eng_envre_status = "complete" OR _eng_envre_status = "partial") AND (_eng_envre_min <= 30.0 AND _eng_envre_max >= 45.0) AND _eng_envre_unit = "UNITLESS") OR _eng_envre_status IS UNKNOWN OR _eng_envre_status = "partial" OR _eng_envre_status = "unknown" OR _eng_envre_status = "incompatible" OR _eng_envre_unit IS UNKNOWN OR NOT _eng_envre_unit = "UNITLESS"))`
- Check against the evaluator: passed

### CQ8

match 0, indeterminate 0 (0%), non-match 29

| Outcome | Record | Deciding clauses |
|---|---|---|
| ✕ non-match | Burgers solver output (all samples) | eng:assetType='dataset' vs 'trained-model': non-match |
| ✕ non-match | Burgers test split | eng:assetType='dataset' vs 'trained-model': non-match |
| ✕ non-match | Burgers training split A | eng:assetType='dataset' vs 'trained-model': non-match |
| ✕ non-match | Burgers training split B | eng:assetType='dataset' vs 'trained-model': non-match |
| ✕ non-match | Python environment of the Burgers simulation and surrogate runs | eng:assetType='execution-environment' vs 'trained-model': non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v1 | envelope_covers eng:envelopeRe [30.0, 45.0]: [10.057617281538382, 24.958876423662893] (envelope-complete) -> non-match; accuracy [30.0, 45.0] (error <= 0.02 for >= 90%): fraction within 0.02: 0.0109 (n = 92) -> non-match |
| ✕ non-match | Burgers kernel-ridge surrogate v2 | accuracy [30.0, 45.0] (error <= 0.02 for >= 90%): fraction within 0.02: 0.4565 (n = 92) -> non-match |
| ✕ non-match | Burgers simulation campaign | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Training run of surrogate v1 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Training run of surrogate v2 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Validation run of surrogate v1 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Validation run of surrogate v2 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Validation of surrogate v1 on the independent test split | eng:assetType='validation-record' vs 'trained-model': non-match |
| ✕ non-match | Validation of surrogate v2 on the independent test split | eng:assetType='validation-record' vs 'trained-model': non-match |
| ✕ non-match | Processed east-component acceleration at Novellara, event IT-2012-0008 | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:strong-motion-seismology:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | BistableX experimental component of v1.0.0 archive | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:energy-harvesting:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | TOP: Topology Optimization Process dataset | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:topology-optimization:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | JHTDB channel flow | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:turbulence:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | JHTDB separate channel-flow DNS at Re_tau ≈5185.897 | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:turbulence:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | Ford Focus Diesel: hood, engine idling | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:field-vibration:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | W-H benchmark: official split and free-run RMSE | eng:assetType='benchmark-definition' vs 'trained-model': non-match |
| ✕ non-match | Test RMSE of the open LTI model | eng:assetType='benchmark-result' vs 'trained-model': non-match |
| ✕ non-match | Published LTI baseline | eng:assetType='benchmark-result' vs 'trained-model': non-match |
| ✕ non-match | Wiener-Hammerstein benchmark: measured input/output | eng:assetType='dataset' vs 'trained-model': non-match; eng:domainNamespace='urn:dce:domain-extension:nonlinear-system-identification:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |
| ✕ non-match | Python environment of this training/evaluation run | eng:assetType='execution-environment' vs 'trained-model': non-match |
| ✕ non-match | Evaluation run: free-run simulation on the test split | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Published LTI evaluation (MATLAB ssest, 6 states) | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | Training run: output_error, order 6 | eng:assetType='workflow-run' vs 'trained-model': non-match |
| ✕ non-match | LTI state-space model (order 6, output_error) | eng:domainNamespace='urn:dce:domain-extension:nonlinear-system-identification:0.1' vs 'urn:dce:domain-extension:pde-surrogate:0.2': non-match |

OPTIMADE filters (two calls):

- DEFINITELY: `(_eng_assettype = "trained-model" AND _eng_domainnamespace = "urn:dce:domain-extension:pde-surrogate:0.2" AND ((_eng_envre_status = "complete" OR _eng_envre_status = "partial") AND (_eng_envre_min <= 30.0 AND _eng_envre_max >= 45.0) AND _eng_envre_unit = "UNITLESS") AND _eng_acc_re_30_45_rl2_0p02 >= 0.9)`
- POSSIBLY: `((_eng_assettype = "trained-model" OR _eng_assettype IS UNKNOWN) AND (_eng_domainnamespace = "urn:dce:domain-extension:pde-surrogate:0.2" OR _eng_domainnamespace IS UNKNOWN) AND (((_eng_envre_status = "complete" OR _eng_envre_status = "partial") AND (_eng_envre_min <= 30.0 AND _eng_envre_max >= 45.0) AND _eng_envre_unit = "UNITLESS") OR _eng_envre_status IS UNKNOWN OR _eng_envre_status = "partial" OR _eng_envre_status = "unknown" OR _eng_envre_status = "incompatible" OR _eng_envre_unit IS UNKNOWN OR NOT _eng_envre_unit = "UNITLESS") AND (_eng_acc_re_30_45_rl2_0p02 >= 0.9 OR _eng_acc_re_30_45_rl2_0p02 IS UNKNOWN))`
- Check against the evaluator: passed

