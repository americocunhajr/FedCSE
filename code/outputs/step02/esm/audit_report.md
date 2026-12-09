# Record audit: ESM

Record: `urn:fca:esm:IT-2012-0008:IT.NVL..HNE:ACC:MP`  
Case: record-audit  
Sources: https://esm-db.eu/esmws/eventdata/1/query?eventid=IT-2012-0008&station=NVL&format=ascii&processing-type=MP&data-type=ACC, https://esm-db.eu/esmws/credits/1/query?eventid=IT-2012-0008&network=IT&station=NVL&location=&instrument=HN&indent=true

## Readiness row (Figure 3)

| Row | State |
|---|---|
| identity | ◐ partial |
| version | ◐ partial |
| terms_stated | ● supported |
| training_use | ◐ partial |
| redistribution | ● supported |
| domain_extension | ● supported |
| relations | ○ absent |
| fixity | ◐ partial |
| run_identity | ◐ partial |
| reproducibility | ◐ partial |
| macro coverage | 8 supported + 2 partial of 10 (10 assessed) |

## Macro aspects and evidence

| Aspect | State | Evidence |
|---|---|---|
| data_origin | supported | audits/sources/IT.NVL..HNE.D.IT-2012-0008.ACC.MP.ASC header: EVENT_ID, event time, INSTRUMENT and original network creator |
| system | supported | ESM ASCII header of IT.NVL..HNE.D.IT-2012-0008.ACC.MP.ASC |
| domain_of_definition | supported | ESM ASCII header of IT.NVL..HNE.D.IT-2012-0008.ACC.MP.ASC |
| discretization_or_sampling | supported | ESM ASCII header of IT.NVL..HNE.D.IT-2012-0008.ACC.MP.ASC |
| forcing | supported | ESM ASCII header of IT.NVL..HNE.D.IT-2012-0008.ACC.MP.ASC |
| quantities | supported | ESM ASCII header of IT.NVL..HNE.D.IT-2012-0008.ACC.MP.ASC |
| fidelity_and_uncertainty | partial | audits/sources/IT.NVL..HNE.D.IT-2012-0008.ACC.MP.ASC header: listed processing keys; sensor calibration and quantitative uncertainty unstated |
| regime_or_validity_domain | supported | ESM ASCII header of IT.NVL..HNE.D.IT-2012-0008.ACC.MP.ASC |
| volume_and_format | supported | ESM ASCII header of IT.NVL..HNE.D.IT-2012-0008.ACC.MP.ASC |
| intended_tasks | partial | audits/sources/esm_credits.json:data_citation and waveform ACCELERATION representation; use is a curator inference |

## Rights (reading aid, not a legal opinion)

- license: CC-BY3_0-IT (http://creativecommons.org/licenses/by/3.0/deed.en)  (audits/sources/esm_credits.json:data_license,data_license_html; label suffix IT differs from linked Unported deed)
- training_use: unclear  (audits/sources/esm_credits.json supplies CC BY 3.0 terms; no training-specific assertion; jurisdiction label ambiguity requires review)
- redistribution: permitted-with-conditions  (audits/sources/esm_credits.json:data_license_html explicitly states Attribution 3.0 Unported; preserve original creator, mediator, attribution and license)

## Fixity

- IT.NVL..HNE.D.IT-2012-0008.ACC.MP.ASC: sha256 56b6dead61829a0d4c0036a960278f85d40ebeed382ef4ab9b2825f4f59fbcd2  published: none

## Pre-filled from the file header

- macro.system -> supported
- macro.domain_of_definition -> supported
- macro.discretization_or_sampling -> supported
- macro.forcing -> supported
- macro.quantities -> supported
- macro.regime_or_validity_domain -> supported
- macro.volume_and_format -> supported
- extension.moment_magnitude
- extension.epicentral_distance_km
- extension.vs30_m_per_s
- extension.site_class_ec8
- extension.instrument
- extension.filter_low_cut_hz
- extension.filter_high_cut_hz

## Header keys not mapped (check the key map)

BASELINE_CORRECTION, DATA_TIMESTAMP_YYYYMMDD_HHMMSS, DATE_TIME_FIRST_SAMPLE_PRECISION, EARTHQUAKE_BACKAZIMUTH_DEGREE, EVENT_DATE_YYYYMMDD, EVENT_NAME, EVENT_TIME_HHMMSS, FILTER_ORDER, FILTER_TYPE, FOCAL_MECHANISM, FULL_SCALE_G, HYPOCENTER_REFERENCE, INSTRUMENTAL_DAMPING, INSTRUMENTAL_FREQUENCY_HZ, INSTRUMENT_ANALOG/DIGITAL, LATE/NORMAL_TRIGGERED, LOCATION, MAGNITUDE_L, MAGNITUDE_L_REFERENCE, MAGNITUDE_W_REFERENCE, MORPHOLOGIC_CLASSIFICATION, N_BIT_DIGITAL_CONVERTER, ORIGINAL_DATA_CREATOR, ORIGINAL_DATA_CREATOR_CITATION, ORIGINAL_DATA_MEDIATOR, ORIGINAL_DATA_MEDIATOR_CITATION, PGA_CM/S^2, PROCESSING, SENSOR_DEPTH_M, STATION_ELEVATION_M, STATION_NAME, TIME_PGA_S, USER1, USER2, USER3, USER4, USER5
