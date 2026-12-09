import copy
import unittest
from jsonschema import Draft202012Validator
from fcaprofile.audit_gates import macro_schema, field_coverage
from fcaprofile import records as R, vocabulary as V

class AuditGateTests(unittest.TestCase):
    def setUp(self):
        self.macro={k:{'status':'unknown','value':None} for k in V.MACRO_ASPECTS}
        self.validator=Draft202012Validator(macro_schema())

    def test_explicit_unknown_allowed_but_absent_aspect_rejected(self):
        self.assertTrue(self.validator.is_valid(self.macro))
        del self.macro[next(iter(self.macro))]
        self.assertFalse(self.validator.is_valid(self.macro))
        self.assertFalse(self.validator.is_valid({}))

    def test_supported_requires_value_and_evidence(self):
        cell=self.macro[next(iter(self.macro))]
        cell.update(status='supported',value='physical quantity')
        self.assertFalse(self.validator.is_valid(self.macro))
        cell['evidence']='source.txt:line 1'
        self.assertTrue(self.validator.is_valid(self.macro))
        cell['value']=None
        self.assertFalse(self.validator.is_valid(self.macro))

    def test_readiness_recomputed_from_record(self):
        rec={'@id':'urn:test:field','eng:macro':self.macro}
        row={'macro_coverage':{'supported':0,'partial':0}}
        self.assertEqual(field_coverage(rec,row)['supported'],0)
        row['macro_coverage']['supported']=8
        with self.assertRaises(ValueError):field_coverage(rec,row)

    def test_impossible_evidence_combination(self):
        r=R.new_record('urn:test:run','workflow-run','run')
        R.set_evidence(r,'asserted','described',kind='experiment')
        self.assertEqual(R.validate_records([r]),[])
        r['eng:evidence']['eng:reproducibility']='replayable'
        self.assertTrue(R.validate_records([r]))

if __name__=='__main__':unittest.main()
