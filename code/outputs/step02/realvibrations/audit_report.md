# Record audit: Real Vibrations

Record: `urn:fca:realvibrations:rv-000145`  
Case: record-audit  
Sources: https://realvibrations.nipslab.org/data/car/, https://realvibrations.nipslab.org/data-acquisition-kits/, https://realvibrations.nipslab.org/info/, https://realvibrations.nipslab.org/policy/

## Readiness row (Figure 3)

| Row | State |
|---|---|
| identity | ◐ partial |
| version | ◐ partial |
| terms_stated | ● supported |
| training_use | ◐ partial |
| redistribution | ○ absent |
| domain_extension | ● supported |
| relations | ○ absent |
| fixity | – not-assessed |
| run_identity | ◐ partial |
| reproducibility | ◐ partial |
| macro coverage | 6 supported + 4 partial of 10 (10 assessed) |

## Macro aspects and evidence

| Aspect | State | Evidence |
|---|---|---|
| data_origin | supported | audits/sources/rv_car.html (https://realvibrations.nipslab.org/data/car/): vehicle measurement |
| system | supported | audits/sources/rv_car.html (https://realvibrations.nipslab.org/data/car/) and audits/sources/rv_kits.html: Acquisition Kit 1 |
| domain_of_definition | partial | audits/sources/rv_car.html (https://realvibrations.nipslab.org/data/car/): Length field has no explicit unit; site coordinates and calibrated mounting orientation unstated |
| discretization_or_sampling | supported | audits/sources/rv_car.html (https://realvibrations.nipslab.org/data/car/): Sampling rate (Hz); audits/sources/rv_info.html: four columns time/X/Y/Z |
| forcing | partial | audits/sources/rv_car.html (https://realvibrations.nipslab.org/data/car/): Status |
| quantities | supported | audits/sources/rv_info.html: acceleration units and columns, interpreted with audits/sources/rv_car.html (https://realvibrations.nipslab.org/data/car/) |
| fidelity_and_uncertainty | partial | audits/sources/rv_kits.html: KIT-1; audits/sources/rv_car.html (https://realvibrations.nipslab.org/data/car/): no trial-linked calibration |
| regime_or_validity_domain | supported | audits/sources/rv_car.html (https://realvibrations.nipslab.org/data/car/): model and status |
| volume_and_format | supported | audits/sources/rv_car.html (https://realvibrations.nipslab.org/data/car/): Downloads; audits/sources/rv_info.html: Signal data format (declaration only) |
| intended_tasks | partial | audits/sources/rv_info.html: citation title; not a per-record task statement |

## Rights (reading aid, not a legal opinion)

- license: NiPS use policy: nonprofit scientific use, attribution; modification/third-party distribution requires written authorization  (audits/sources/rv_policy.html: policy bullets 1–4)
- training_use: unclear  (audits/sources/rv_policy.html: nonprofit scientific use and modification restriction; no express training determination)
- redistribution: restricted  (audits/sources/rv_policy.html: prior written authorization required; none supplied for signal redistribution)

## Fixity

- no file inspected
