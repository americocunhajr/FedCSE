import unittest, copy, itertools, math
from fcaprofile import records as R, vocabulary as V
from fcaprofile.logic import TV, Interval, within, overlaps, tv_and, tv_or, tv_not, best_support
from step04_evidence_axes import migrate_record
from step05_canonical_relations import canonicalize, infer_views
from step06_three_valued_query import evaluate, translate, denormalize, run_filter

class RevisionTests(unittest.TestCase):
    def test_kleene(self):
        for a,b in itertools.product(TV,repeat=2):
            self.assertEqual(tv_not(tv_and(a,b)),tv_or(tv_not(a),tv_not(b)))
        self.assertEqual(tv_not(TV.UNKNOWN),TV.UNKNOWN)
    def test_numeric(self):
        self.assertEqual(within((Interval(950,1050),"range"),Interval(900,1100)),TV.TRUE)
        self.assertEqual(within((Interval(5200,5200),"range"),Interval(900,1100)),TV.FALSE)
        self.assertEqual(within(None,Interval(900,1100)),TV.UNKNOWN)
        self.assertEqual(within((Interval(990,1010),"uncertain"),Interval(1000,1100)),TV.UNKNOWN)
        with self.assertRaises(ValueError):Interval(float('nan'),1)
        with self.assertRaises(ValueError):best_support([{'form':'exact','value':1},{'form':'exact','value':2}])
    def test_external_reference(self):
        self.assertIsNone(best_support([{'form':'time-series-reference','reference':'https://invalid.example/never-fetch'}]))
    def test_world_and_unresolved(self):
        r=R.new_record('urn:test:d','dataset','test','simulation')
        q={'exists':{'role':'generated-by','where':{'eq':['eng:runIdentity','resolvable']}}}
        self.assertEqual(evaluate(q,r,{},'open')[0],TV.UNKNOWN)
        self.assertEqual(evaluate(q,r,{},'closed')[0],TV.FALSE)
        R.add_relation(r,'generated-by','urn:missing',resolution='unresolved')
        for world in ('open','closed'):self.assertEqual(evaluate(q,r,{},world)[0],TV.UNKNOWN)
    def test_exists_scans_every_target(self):
        run=R.new_record('urn:run','workflow-run','run')
        d=R.new_record('urn:d','dataset','d','experiment')
        R.add_relation(run,'input','urn:missing',resolution='unresolved');R.add_relation(run,'input','urn:d')
        q={'exists':{'role':'input','where':{'eq':['eng:dataOrigin','experiment']}}}
        self.assertEqual(evaluate(q,run,{'urn:d':d},'open')[0],TV.TRUE)
    def test_canonical_missing_run(self):
        m=R.new_record('urn:m','trained-model','m');d=R.new_record('urn:d','dataset','d','experiment')
        R.set_evidence(d,'asserted','described',kind='experiment')  # Table 4 conditional rule
        R.add_relation(m,'training-data@model','urn:d')
        rows,_=canonicalize([m,d]); rows2,_=canonicalize(rows)
        self.assertEqual(rows,rows2);self.assertEqual(R.validate_records(rows),[])
        self.assertIn(('urn:m','trainedOn','urn:d'),infer_views(rows))
    def test_invalid_records(self):
        self.assertTrue(R.validate_records([{'@id':'urn:bad','@type':[]}]))
        r=R.new_record('urn:r','dataset','r','simulation')
        self.assertTrue(R.validate_records([r,r]))
        R.add_relation(r,'generated-by','urn:r')
        self.assertTrue(R.validate_records([r]))
    def test_no_identity_upgrade(self):
        r,_=migrate_record({'eng:executionEvidence':'execution-replayable'})
        self.assertNotEqual(r['eng:evidence']['eng:runIdentity'],'resolvable')
    def test_origins(self):
        self.assertIsNone(V.combine_origins([None,'unknown']))
        self.assertEqual(V.combine_origins(['experiment','experiment']),'experiment')
        self.assertEqual(V.combine_origins(['simulation','experiment']),'hybrid')
    def test_filter_logic_cases(self):
        atoms=[{'eq':['eng:dataOrigin','experiment']},{'within':['eng:frictionReynoldsNumber',[900,1100]]}]
        for origin,rep in itertools.product((None,'experiment','simulation'),(None,[{'form':'exact','value':1000}],[{'form':'exact','value':5200}])):
            r=R.new_record('urn:t','dataset','t',origin);r['eng:frictionReynoldsNumber']=rep
            for q in atoms+[{'not':a} for a in atoms]+[{'and':atoms},{'or':atoms}]:
                d,p=translate(q,'open');flat=denormalize(r,{})
                got=TV.TRUE if run_filter(d,flat) else TV.UNKNOWN if run_filter(p,flat) else TV.FALSE
                self.assertEqual(got,evaluate(q,r,{},'open')[0])
if __name__=='__main__':unittest.main()
