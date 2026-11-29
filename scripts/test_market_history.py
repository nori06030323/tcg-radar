import unittest
from market_history import merge
class Test(unittest.TestCase):
 def batch(self):
  return {'date':'2026-01-01','cards':[{'name':'TEST','number':'TEST 001','raw':{'price':100,'url':'https://example.com','source':'test fixture','kind':'sold_reference','checkedAt':'2026-01-01'}}]}
 def test_preserve(self):
  b=self.batch(); h=merge(b,{}); b['cards'][0]['raw']=None; self.assertEqual(merge(b,h),h)
 def test_repeat(self):
  b=self.batch(); h=merge(b,{}); self.assertEqual(merge(b,h),h)
 def test_invalid(self):
  b=self.batch(); b['cards'][0]['raw']['price']=-1
  with self.assertRaises(AssertionError): merge(b,{})
 def test_duplicate(self):
  b=self.batch(); b['cards']*=2
  with self.assertRaises(AssertionError): merge(b,{})
 def test_wrong_kind(self):
  b=self.batch(); b['cards'][0]['snkr']=b['cards'][0]['raw']
  with self.assertRaises(AssertionError): merge(b,{})
if __name__=='__main__': unittest.main()
