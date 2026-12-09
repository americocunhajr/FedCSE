import unittest,itertools
from fcaprofile.logic import TV,Interval,within,overlaps,best_support,support_from_representation
from fcaprofile import records as R
from step06_three_valued_query import evaluate,translate,denormalize,run_filter
class V30Tests(unittest.TestCase):
 def test_observed_range_and_uncertainty(self):
  iv=Interval(997.7561,1000.669);b=Interval(1000,1100)
  self.assertEqual(within((iv,'range'),b),TV.FALSE)
  self.assertEqual(within((iv,'uncertain'),b),TV.UNKNOWN)
  self.assertEqual(overlaps((iv,'range'),b),TV.TRUE)
  self.assertEqual(overlaps((iv,'uncertain'),b),TV.UNKNOWN)
  self.assertEqual(within((Interval(950,1050),'uncertain'),Interval(1001,1100)),TV.UNKNOWN)
 def test_filter_kind_equivalence(self):
  for kind,op,band in itertools.product(('range','uncertain'),('within','overlaps'),([900,1100],[1000,1100],[1001,1100])):
   r=R.new_record('urn:kind:test','dataset','test','simulation');r['eng:frictionReynoldsNumber']=[{'form':'interval','lower':997.7561,'upper':1000.669,'kind':kind}]
   q={op:['eng:frictionReynoldsNumber',band]};d,p=translate(q,'open');flat=denormalize(r,{})
   got=TV.TRUE if run_filter(d,flat) else TV.UNKNOWN if run_filter(p,flat) else TV.FALSE
   self.assertEqual(got,evaluate(q,r,{},'open')[0])
 def test_range_is_not_clipped(self):
  iv,kind=best_support([{'form':'summary','min':997,'max':1001},{'form':'approximate','value':1000,'tolerance':1}])
  self.assertEqual((iv.lo,iv.hi,kind),(997,1001,'range'))
 def test_invalid_kind(self):
  with self.assertRaises(ValueError):support_from_representation({'form':'interval','lower':1,'upper':2,'kind':'guess'})
