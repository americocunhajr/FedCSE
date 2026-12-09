#!/usr/bin/env python3
"""Structural, semantic, query-syntax and evidence reconciliation gates."""
import json,unittest,csv,io,subprocess,sys
from fcaprofile.audit_gates import macro_schema, field_coverage
from pathlib import Path
from jsonschema import Draft202012Validator
from optimade.filterparser import LarkParser
from fcaprofile import records as R,vocabulary as V
ROOT=Path(__file__).resolve().parent
def main():
    # Profile v0.8: JSON Schema generated from the vocabularies, then the five
    # conformance categories (fcaprofile/conformance.py).
    from fcaprofile.schema_v08 import build_schema
    from fcaprofile import conformance as C
    from fcaprofile.envelope import load_registry
    schema=build_schema()
    R.write_json(ROOT/f'engineering_asset_profile_v{V.PROFILE_VERSION[:3]}.schema.json',schema)
    records=R.load_records(ROOT/'outputs/step05/canonical_records')
    from prepare_frozen_queries import project_records, stale_copies
    projected,_=project_records(records)
    findings,summary=C.run_all(records,Draft202012Validator(schema),
                               roots=(ROOT,ROOT/'outputs/step01',ROOT/'audits/sources',ROOT.parent/'manuscript',ROOT.parent/'manuscript/audit/sources'),
                               registry=load_registry(),stale=stale_copies(projected,records))
    R.write_json(ROOT/'outputs/conformance_report.json',{'profileVersion':V.PROFILE_VERSION,'records':len(records),
        'summary':summary,'findings':findings,
        'note':'Passing one category does not imply passing another; no category certifies scientific '
               'accuracy, physical validity or legal permission.'})
    errors=[f"{f['level']}/{f['code']} {f['record']}: {f['message']}" for f in findings if f['status']=='fail']
    if not errors: errors=R.validate_records(records)
    wh_source=ROOT/'data/loader_cache/WienerHammerBenchMark/WienerHammerBenchMark.mat'
    wh_graph='rerun'
    if not errors and wh_source.is_file():
        from check_wh_graph import check as check_graph
        R.write_json(ROOT/'outputs/step01/graph_checks.json',check_graph(records))
    elif not errors:
        # Public supplement: the W-H measurement file is not redistributed; the
        # committed graph check stays and is compared with RELEASE_MANIFEST.json.
        wh_graph='skipped: W-H measurement file not present (not redistributed)'
        print('W-H graph check skipped:',wh_graph)
    if errors:
        R.write_json(ROOT/'outputs/validation.json',{'structural_semantic_errors':errors,'tests_passed':False})
        raise SystemExit('Invalid records: '+str(errors))
    # Always regenerate outcomes from the exact records just validated. Cached
    # flags and expected-output files are never an acceptance oracle.
    from prepare_frozen_queries import project_records
    candidates,_=project_records(records)
    R.save_records(candidates,ROOT/'outputs/step06/candidate_records')
    with (ROOT/'outputs/step06/standalone_validation.log').open('w') as log:
        subprocess.run([sys.executable,str(ROOT/'step06_three_valued_query.py'),
            '--records',str(ROOT/'outputs/step06/candidate_records'),
            '--queries',str(ROOT/'outputs/step06/frozen_queries.json'),
            '--out',str(ROOT/'outputs/step06')],check=True,stdout=log,cwd=ROOT)
    from check_optimade_backend import main as verify_backend
    verify_backend(ROOT/'outputs/step06/candidate_records')
    inputs=[ROOT/'outputs/step06/frozen_queries.json']+sorted((ROOT/'outputs/step05/canonical_records').glob('*.jsonld'))
    R.write_json(ROOT/'outputs/step06/validation_inputs.json',
        {'mode':'recomputed during standalone validation','inputs':[
            {'path':str(p.relative_to(ROOT)),'sha256':R.sha256_file(p)} for p in inputs]})
    queries=json.loads((ROOT/'outputs/step06/query_results.json').read_text());parser=LarkParser()
    official=json.loads((ROOT/'outputs/step06/official_backend_check.json').read_text())
    assert official['all_verified']
    for result in queries['results']:
        for k in ('definitely','possibly'):parser.parse(result[k])
    # Figure 3b is drawn from the canonical records; governance judgments must agree with fields.
    from readiness_from_records import consistency_issues, derive_rows
    issues=consistency_issues(records)
    if issues: raise SystemExit('readiness judgments disagree with record fields: '+'; '.join(issues))
    field_rows=[json.loads((ROOT/f'outputs/step02/{x}/readiness_row.json').read_text()) for x in ('esm','realvibrations')]
    index={r['@id']:r for r in records}
    coverage=[field_coverage(index[row['record_id']],row) for row in field_rows]
    R.write_json(ROOT/'outputs/step11/field_coverage_check.json',coverage)
    rows=derive_rows(records)
    output=io.StringIO();writer=csv.writer(output);writer.writerow(['Column','Row','Status','Record'])
    for row in rows:
        for key,value in row['cells'].items():writer.writerow([row['label'],key,value,row['record']])
    (ROOT/'outputs/step11/readiness_reconciliation.csv').write_text(output.getvalue())
    B=next(x for x in rows if x['label']=='BistableX')
    assert B['cells']['Domain extension']==B['cells']['Reproducibility']=='P'
    R.write_json(ROOT/'outputs/step11/readiness_rows.json',rows)
    suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'))
    result=unittest.TextTestRunner(verbosity=1).run(suite)
    R.write_json(ROOT/'outputs/validation.json',{'records':len(records),'structural_semantic_errors':errors,'conformance':summary,'tests_run':result.testsRun,'tests_skipped':len(result.skipped),'tests_passed':result.wasSuccessful(),'filter_strings_parsed':len(queries['results'])*2,'wh_graph_check':wh_graph,'query_translation_verified':queries['all_translations_verified'],'bistablex_state':'audited v1.0.0 release'})
    R.write_json(ROOT/f'level1_interface_spec_v{V.INTERFACE_VERSION[:3]}.json',{'interfaceVersion':V.INTERFACE_VERSION,'profileVersion':V.PROFILE_VERSION,'profile':V.PROFILE_IRI,'operations':['GET /capabilities','GET /assets/{id}','GET /assets?filter=...'],'queryLanguage':'OPTIMADE filter language','propertyPrefix':'_eng_','internalAST':'outputs/step06/frozen_queries.json; internal serialization, not a wire grammar','relationPolicy':'provider-side denormalization','supportKinds':['range','uncertain','declared','envelope-complete','envelope-partial'],'clauses':['eq','gte','within','overlaps','covers','envelope_covers','accuracy','exists','and','or','not'],'materializedProperties':{'_eng_acc_re_30_45_rl2_0p02':'empirical fraction of test samples with 30 <= Re <= 45 and relative L2 error <= 0.02, from the sample errors of the validation record; stamped in eng:denormalizedFrom'},'optimadeScope':'OPTIMADE filter syntax for a subset of clauses; parsed and translated with optimade-python-tools; agreement with the reference evaluator tested; not a conformant OPTIMADE API','execution':'local CLI','defaultWorld':'open','outcomes':['match','non-match','indeterminate'],'querySpecification':'outputs/step06/frozen_queries.json','canonicalRoles':[k for k,v in V.ROLES.items() if v.canonical],'numericNormalization':'Inherited quantity normalization plus representation-aware range/uncertain support; external references require summaries.','legacyInterface':'v0.3 retained in manuscript folder as v28 audit history; not the active entry point'})
    R.write_json(ROOT/'provider_registry.json',{'profileVersion':V.PROFILE_VERSION,'interfaceVersion':V.INTERFACE_VERSION,'scope':'local audit, not live provider registration','records':[{'id':r['@id'],'path':'outputs/step05/canonical_records/'+R.record_filename(r['@id'])} for r in records]})
    if errors or not result.wasSuccessful() or not queries['all_translations_verified']:raise SystemExit(1)
    print(f'Validation OK: {len(records)} records, schema and semantics, {result.testsRun} tests ({len(result.skipped)} skipped)')
if __name__=='__main__':main()
