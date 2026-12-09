#!/usr/bin/env python3
"""Migrate the audited records to profile v0.7, complete governance fields and store readiness evidence."""
import csv, json, copy
from pathlib import Path
from collections import Counter
from fcaprofile import records as R, vocabulary as V
from step04_evidence_axes import migrate_record, classify, DEMONSTRATOR_FACTS
from step05_canonical_relations import canonicalize

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / 'manuscript'
def read(p): return json.loads(p.read_text())

def main():
    metrics=read(ROOT/'outputs/step01/metrics.json')
    assert not metrics['isSyntheticDemo']
    table=['| Estimation slice (raw) | Method | Test RMSE (mV) | Difference to 43.4 mV |','|---|---|---|---|']
    for r in metrics['variants']:
        a,b=r['estimation_slice']
        table.append(f"| [{a}, {b}) | {r['method']} | {r['rmse_mV']:.2f} | {r['delta_vs_published_mV']:+.2f} |")
    (ROOT/'outputs/step01/summary.md').write_text('\n'.join(table)+'\n')
    recs=[]; migration=[]
    sources=[('jhtdb_channel_v0.6.jsonld','JHTDB channel DNS'),
             ('jhtdb_channel5200_v0.6.jsonld','JHTDB channel DNS'),
             ('topopt_v0.6.jsonld','TOP generation'),('bistablex_v0.6.jsonld','BistableX trial')]
    for filename,case in sources:
        r=read(OLD/filename); old=copy.deepcopy(r)
        r['@type']='eng:'+r['eng:assetType']; r['eng:title']=r.get('schema:name',filename)
        r['@context']=V.JSONLD_CONTEXT; r['dcterms:conformsTo']=V.PROFILE_IRI
        r['eng:profileVersion']=V.PROFILE_VERSION; r.pop('eng:profileTarget',None)
        r['eng:legacyExecutionEvidence']=copy.deepcopy(r.get('eng:executionEvidence'))
        r,review=migrate_record(r)
        identity,repro=classify(DEMONSTRATOR_FACTS[case])
        R.set_evidence(r,identity,repro,kind=DEMONSTRATOR_FACTS[case]['kind'],note=DEMONSTRATOR_FACTS[case]['source'])
        r.pop('eng:needsReview',None)
        for rel in r.get('eng:relations',[]):
            rel['eng:role']=rel['eng:role'].split('#')[-1]
            rel['eng:resolution']='unresolved'
        r.setdefault('eng:relations',[])
        q=r.get('eng:domainContext',{}).get('eng:parameters',{}).get('eng:frictionReynoldsNumber')
        if q:
            r['eng:system']='channel-flow';r['eng:fidelity']='DNS'
            r['eng:frictionReynoldsNumber']=[{k.removeprefix('eng:'):v for k,v in x.items()} for x in q['eng:representations']]
            for rep in r['eng:frictionReynoldsNumber']:
                if rep.get('form') in ('exact','summary'):rep['kind']='range'
                elif rep.get('form') in ('approximate','interval'):rep.setdefault('kind','uncertain')
        r['eng:sourceRecord']=filename
        migration.append({'record':r['@id'],'source':filename,'source_sha256':R.sha256_file(OLD/filename),'reviewed':True,'case':case,'identity':identity,'reproducibility':repro})
        recs.append(r)
    whold=read(OLD/'wiener_hammerstein_v0.6.jsonld')
    for r in R.load_records(ROOT/'outputs/step01/records'):
        r['@context']=V.JSONLD_CONTEXT;r['dcterms:conformsTo']=V.PROFILE_IRI
        r['eng:profileVersion']=V.PROFILE_VERSION
        r['eng:assetType']=R.asset_type_of(r)
        if r['eng:assetType']=='dataset':
            for k,v in whold.items():
                if k.startswith('eng:') and k not in r and k not in ('eng:profileTarget','eng:executionEvidence'):
                    r[k]=v
        recs.append(r)
    for name, directory in (('esm','esm'),('rv','realvibrations')):
        # Consume the parser-filled, evidence-reviewed output, never the input template.
        source = ROOT/f'outputs/step02/{directory}/record.jsonld'
        r=read(source)
        r['@context']=V.JSONLD_CONTEXT
        r['dcterms:conformsTo']=V.PROFILE_IRI
        r['eng:profileVersion']=V.PROFILE_VERSION
        r['eng:assetType']='dataset'
        r['eng:sourceEvidenceSheet']=f'outputs/step02/{directory}/filled_sheet.json'
        r['eng:sourceRecordChecksum']=R.sha256_file(source)
        r['eng:accessAndTerms']={'eng:termsStatus':'explicit-terms',
            'eng:source':r['eng:sourceURL'][-1], 'eng:auditedRights':r['eng:rights']}
        r['eng:versionLifecycle']={'eng:status':'unknown','eng:auditedVersion':r['eng:version']}
        recs.append(r)
    # Simulation-to-surrogate lineage produced in this work (surrogate_lineage.py)
    for r in R.load_records(ROOT/'outputs/surrogate/records'):
        r['eng:profileVersion']=V.PROFILE_VERSION
        recs.append(r)
    for r in recs:
        r.setdefault('eng:macro',{key:{'status':'unknown','value':None} for key in V.MACRO_ASPECTS})
        r.setdefault('eng:steward',{'status':'unknown'})
        r.setdefault('eng:versionLifecycle',{'eng:status':'unknown'})
        r.setdefault('eng:accessAndTerms',{'eng:termsStatus':'rights-unknown','eng:trainingUse':'unknown','eng:redistribution':'unknown'})
    # Complete mandatory governance fields from documented facts and store
    # the Figure 3 readiness judgments in the records under one set of rules.
    import governance
    audits={'esm':read(ROOT/'outputs/step02/esm/filled_sheet.json'),
            'esm_row':read(ROOT/'outputs/step02/esm/readiness_row.json'),
            'rv':read(ROOT/'outputs/step02/realvibrations/filled_sheet.json'),
            'rv_row':read(ROOT/'outputs/step02/realvibrations/readiness_row.json')}
    governance_log=governance.apply(recs,audits)
    R.write_json(ROOT/'outputs/step04/governance_log.json',{'changes':governance_log,'harmonized_readiness':governance.HARMONIZED_CHANGES,'rules':governance.READINESS_RULES})
    recs,log=canonicalize(recs)
    # Profile v0.8 migration (rules M1-M8 in migrate_v08.py)
    from migrate_v08 import migrate
    recs,migration_v08=migrate(recs)
    R.write_json(ROOT/'outputs/step04/migration_v08.json',migration_v08)
    issues=R.validate_records(recs)
    if issues: raise ValueError(issues)
    R.save_records(recs,ROOT/'outputs/step04/migrated_records')
    R.write_json(ROOT/'outputs/step04/migration_review.json',migration)
    R.write_json(ROOT/'outputs/step04/record_inventory.json',{'records':len(recs),'validationErrors':issues,'canonicalization':log,'isSyntheticDemo':False})
    rows=read(ROOT/'templates/readiness_rows_source.json')
    macro=list(csv.DictReader((OLD/'audit/macro_readiness.csv').open()))
    names={'JHTDB':'JHTDB','Topology optimization (TOP)':'Topology optimization','BistableX':'BistableX','nonlinearbenchmark.org (W-H)':'Wiener–Hammerstein'}
    for row in rows['rows']:
        if row['repository'] not in names: continue
        selected=[x for x in macro if x['Repository']==names[row['repository']]]
        if len(selected)!=10: raise ValueError((row['repository'],len(selected),sorted({x['Repository'] for x in macro})))
        counts=Counter(x['Evidence code'] for x in selected)
        row['macro_coverage']={'supported':counts['S'],'partial':counts['P'],'total':10,'assessed':True}
        row['macro_evidence']=selected
        if row['repository']=='BistableX': row['state']='BEFORE';row['note']='Audited v1.0.0 release; no projected upgrades.'
        if row['repository']=='nonlinearbenchmark.org (W-H)':
            row['cells']['relations']='supported';row['cells']['reproducibility']='supported'
            row['scope']='Dataset and open trained-model lineage; exact historical MATLAB run remains reconstructable.'
            row['change_evidence']=['outputs/step01/replay_checks.json','outputs/step05/canonical_records/']
    R.write_json(ROOT/'templates/readiness_rows.json',rows)
    src=ROOT/'audits/sources/main_results_fixed_freq.m'
    if src.exists():
        lines=src.read_text().splitlines()
        evidence=[{'line':i+1,'text':x.strip()} for i,x in enumerate(lines) if any(t in x for t in ('X2','X3','ss_velo ='))]
        assert any('ss_velo = v_vec./10' in x for x in lines)
        R.write_json(ROOT/'outputs/step03/code_conversion_audit.json',{'source':'https://github.com/americocunhajr/BistableX/blob/a6fa3f2a53e3bbc1b38dec8dd9dc0ba47154b353/DataExperimental/poincare_analysis/chaos_symmetric/main_results_fixed_freq.m','sha256':R.sha256_file(src),'lines':evidence,'code_divisor':10,'conditional_mm_per_s_per_V':1000/10,'condition':'If code output represents m/s and stored X3 represents V','status':'unconfirmed','calibration_verified':False})
    print('Migrated records:',len(recs),'validation: OK; BistableX audited release preserved')
if __name__=='__main__':main()
