"""Reconstruct the two source-cited curator sheets from retained metadata."""
import json
from pathlib import Path
from step02_record_audit import parse_esm_header
from fcaprofile.records import write_json, sha256_file

B = Path(__file__).resolve().parent
S = B/'audits/sources'
waveform = S/'IT.NVL..HNE.D.IT-2012-0008.ACC.MP.ASC'
h = parse_esm_header(waveform)
credits = json.loads((S/'esm_credits.json').read_text())
def item(value, status, evidence):
    return dict(value=value, status=status, evidence=evidence)
esm = json.loads((B/'templates/esm_evidence_sheet.json').read_text())
esm.update(record_id='urn:fca:esm:IT-2012-0008:IT.NVL..HNE:ACC:MP',
           title='Processed east-component acceleration at Novellara, event IT-2012-0008',
           case='record-audit', source_urls=[
               'https://esm-db.eu/esmws/eventdata/1/query?eventid=IT-2012-0008&station=NVL&format=ascii&processing-type=MP&data-type=ACC',
               'https://esm-db.eu/esmws/credits/1/query?eventid=IT-2012-0008&network=IT&station=NVL&location=&instrument=HN&indent=true'])
eh = 'audits/sources/'+waveform.name+' header: '
esm['identity'] = item('IT-2012-0008 / IT.NVL..HNE / ACC / MP', 'partial', eh+'EVENT_ID, NETWORK, STATION_CODE, STREAM; file is retrievable, no waveform-specific PID stated')
esm['version'] = item({'database_citation': credits['data_citation'], 'export_timestamp': h['DATA_TIMESTAMP_YYYYMMDD_HHMMSS']}, 'partial', eh+'DATABASE_VERSION is empty and joined to HEADER_FORMAT; DATA_CITATION names ESM 3.0, export time is not a waveform version')
esm['rights']['license'] = item(credits['data_license'], 'supported', 'audits/sources/esm_credits.json:data_license,data_license_html; label suffix IT differs from linked Unported deed')
esm['rights']['training_use'] = item('unclear', 'partial', 'audits/sources/esm_credits.json supplies CC BY 3.0 terms; no training-specific assertion; jurisdiction label ambiguity requires review')
esm['rights']['redistribution'] = item('permitted-with-conditions', 'supported', 'audits/sources/esm_credits.json:data_license_html explicitly states Attribution 3.0 Unported; preserve original creator, mediator, attribution and license')
esm['macro']['data_origin'] = item('field-monitoring','supported', eh+'EVENT_ID, event time, INSTRUMENT and original network creator')
esm['macro']['fidelity_and_uncertainty'] = item({k:h[k] for k in ['PROCESSING','BASELINE_CORRECTION','FILTER_TYPE','FILTER_ORDER','LOW_CUT_FREQUENCY_HZ','HIGH_CUT_FREQUENCY_HZ']},'partial',eh+'listed processing keys; sensor calibration and quantitative uncertainty unstated')
esm['macro']['intended_tasks'] = item('Strong-motion/structural analysis; record-specific validation task unstated','partial','audits/sources/esm_credits.json:data_citation and waveform ACCELERATION representation; use is a curator inference')
esm['relations_status'] = 'absent'
esm['evidence'].update(run_identity='asserted',reproducibility='described',note='Event, station, time and processing label identify the acquisition context; no separately persistent processing/acquisition run or complete replay environment.')
write_json(B/'audits/esm_sheet.json',esm)

rv = json.loads((B/'templates/realvibrations_evidence_sheet.json').read_text())
url='https://realvibrations.nipslab.org/data/car/'
rv.update(record_id='urn:fca:realvibrations:rv-000145',title='Ford Focus Diesel: hood, engine idling',case='record-audit',
          source_urls=[url,'https://realvibrations.nipslab.org/data-acquisition-kits/','https://realvibrations.nipslab.org/info/','https://realvibrations.nipslab.org/policy/'])
rp='audits/sources/rv_car.html ('+url+')'
rv['identity']=item('rv-000145','partial',rp+': Record ID; no PID or persistence commitment stated')
rv['version']=item('Published 23/07/2010; version unstated','partial',rp+': Published')
rv['rights']['license']=item('NiPS use policy: nonprofit scientific use, attribution; modification/third-party distribution requires written authorization','supported','audits/sources/rv_policy.html: policy bullets 1–4')
rv['rights']['training_use']=item('unclear','partial','audits/sources/rv_policy.html: nonprofit scientific use and modification restriction; no express training determination')
rv['rights']['redistribution']=item('restricted','absent','audits/sources/rv_policy.html: prior written authorization required; none supplied for signal redistribution')
facts={
 'data_origin':('field-monitoring','supported',rp+': vehicle measurement'),
 'system':({'source':'Ford Focus Diesel','mounting':'hood','kit':'KIT-1','sensor':'Measurement Specialties 7132A','DAQ':'National Instruments USB-4432','PC':'ASUS Eee PC 1000H'},'supported',rp+' and audits/sources/rv_kits.html: Acquisition Kit 1'),
 'domain_of_definition':({'location':'hood','length_field':30,'length_unit':None,'date':'23/07/2010'},'partial',rp+': Length field has no explicit unit; site coordinates and calibrated mounting orientation unstated'),
 'discretization_or_sampling':({'sampling_rate_hz':20000,'axes':['X','Y','Z']},'supported',rp+': Sampling rate (Hz); audits/sources/rv_info.html: four columns time/X/Y/Z'),
 'forcing':('Engine at minimum regime, 700 rpm; force history unstated','partial',rp+': Status'),
 'quantities':({'quantity':'acceleration','unit':'g','coordinates':['X','Y','Z']},'supported','audits/sources/rv_info.html: acceleration units and columns, interpreted with '+rp),
 'fidelity_and_uncertainty':('Instrument chain named; calibration, noise and uncertainty not stated','partial','audits/sources/rv_kits.html: KIT-1; '+rp+': no trial-linked calibration'),
 'regime_or_validity_domain':({'operating_state':'engine idling','engine_speed_rpm':700,'vehicle':'Ford Focus Diesel'},'supported',rp+': model and status'),
 'volume_and_format':({'download_name':'car.zip','reported_size':'7.7 MB','format':'zipped tab-delimited ASCII, time/X/Y/Z'},'supported',rp+': Downloads; audits/sources/rv_info.html: Signal data format (declaration only)'),
 'intended_tasks':('Kinetic-energy-harvesting research at repository level; record-specific task unstated','partial','audits/sources/rv_info.html: citation title; not a per-record task statement'),
}
for key,(value,status,pointer) in facts.items():rv['macro'][key]=item(value,status,pointer)
rv['domain_extension'].update(status='supported',evidence=rp+' and audits/sources/rv_kits.html',fields={'device':'KIT-1','sensor':'Measurement Specialties 7132A','mounting_point':'hood','source_category':'Car','sampling_rate_hz':20000})
rv['relations_status']='absent'
rv['evidence'].update(run_identity='asserted',reproducibility='described',note='Record ID and acquisition kit link identify a described measurement; no trial calibration or repeatability evidence. Signal not downloaded, plotted or redistributed.')
write_json(B/'audits/rv_sheet.json',rv)
write_json(B/'audits/source_fixity.json',{'note':'Checksums of locally retained metadata and ESM waveform; no Real Vibrations signal file retrieved.',
 'files':[{'file':str(p.relative_to(B)),'sha256':sha256_file(p)} for p in sorted(S.iterdir()) if p.is_file()]})
print('Wrote ESM and Real Vibrations evidence sheets from reviewed source metadata')
