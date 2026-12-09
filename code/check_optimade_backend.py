#!/usr/bin/env python3
"""Independent translation check: official OPTIMADE parser/transformer + mongomock.

This exercises real candidate records locally. No remote provider is claimed.
Expected outcomes are recomputed by the evaluator; no supplied result file
provides expected answers to this check.
"""
import json
from pathlib import Path
from importlib.metadata import version
import mongomock
from optimade.filterparser import LarkParser
from optimade.filtertransformers.mongo import MongoTransformer
from fcaprofile import records as R
from step06_three_valued_query import PROP,translate,render,denormalize,evaluate
ROOT=Path(__file__).resolve().parent
def main(records_dir=None):
    spec=json.loads((ROOT/'outputs/step06/frozen_queries.json').read_text());PROP.update(spec['properties'])
    recs=R.load_records(records_dir or ROOT/'outputs/step06/candidate_records');index={r['@id']:r for r in recs}
    db=mongomock.MongoClient().db.records
    db.insert_many([dict(denormalize(r,index),_id=r['@id']) for r in recs])
    parser=LarkParser();transformer=MongoTransformer();rows=[]
    for world in ('open','closed'):
        for name,q in spec['queries'].items():
            filters=[transformer.transform(parser.parse(render(f))) for f in translate(q,world)]
            definite,possible=[{d['_id'] for d in db.find(f)} for f in filters]
            mismatches=[]
            for r in recs:
                calculated=evaluate(q,r,index,world)[0].outcome
                got='match' if r['@id'] in definite else 'indeterminate' if r['@id'] in possible else 'non-match'
                if calculated!=got:mismatches.append({'id':r['@id'],'evaluator':calculated,'backend':got})
            rows.append({'world':world,'query':name,'mismatches':mismatches,'definite_subset_possible':definite<=possible,'mongo_filters':filters})
    okay=all(not x['mismatches'] and x['definite_subset_possible'] for x in rows)
    R.write_json(ROOT/'outputs/step06/official_backend_check.json',{'isSyntheticDemo':False,'records':len(recs),'queries':len(spec['queries']),'outcome_comparisons':len(recs)*len(rows),'all_verified':okay,'optimade_version':version('optimade'),'mongomock_version':version('mongomock'),'scope':'official parser and Mongo transformer, local mongomock execution; no remote provider','checks':rows})
    print('Official OPTIMADE transformer and local Mongo backend agree:',okay)
    if not okay:raise SystemExit(1)
if __name__=='__main__':main()
