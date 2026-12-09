"""Tamper real-record copies only; never overwrite scientific artifacts."""
import copy
import unittest
from check_wh_graph import check, ROOT, PREFIX
from fcaprofile import records as R

WH_SOURCE=ROOT/'data/loader_cache/WienerHammerBenchMark/WienerHammerBenchMark.mat'


@unittest.skipUnless(WH_SOURCE.is_file(), 'W-H measurement file not present (not redistributed in the supplement)')
class BenchmarkGraphTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original=R.load_records(ROOT/'outputs/step05/canonical_records')

    def setUp(self):
        self.records=copy.deepcopy(self.original)
        self.index={r['@id']:r for r in self.records}

    def test_model_checksum_tampering(self):
        self.index[PREFIX+'trained-model']['eng:parameterSha256']='0'*64
        with self.assertRaisesRegex(ValueError,'Model checksum'):
            check(self.records)

    def test_execution_script_tampering(self):
        self.index[PREFIX+'environment']['eng:scriptSha256']='0'*64
        with self.assertRaisesRegex(ValueError,'script checksum'):
            check(self.records)

    def test_result_value_tampering(self):
        self.index[PREFIX+'benchmark-result']['eng:value']=0
        with self.assertRaisesRegex(ValueError,'Result differs'):
            check(self.records)

    def test_wrong_model_input_edge(self):
        run=self.index[PREFIX+'run:evaluation']
        run['eng:relations']=[e for e in run['eng:relations']
                             if e['eng:target']!=PREFIX+'trained-model']
        with self.assertRaisesRegex(ValueError,'lineage link missing'):
            check(self.records)

if __name__=='__main__':unittest.main()
