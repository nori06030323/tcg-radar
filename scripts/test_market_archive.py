import json, unittest, tempfile, subprocess, sys
from pathlib import Path
from market_archive import archive

class ArchiveTest(unittest.TestCase):
    def batch(self):
        return {'date':'2026-01-01','cards':[{'name':'TEST','number':'TEST 001','grade':'PSA10'}]}
    def quote(self):
        return {'price':100,'url':'https://example.com/test','source':'fixture','checkedAt':'2026-01-01'}
    def sale(self):
        return dict(self.quote(),kind='sold_verified',verified=True,verificationMethod='direct_sale_record',saleId='test-1',grade='PSA10',cardNumber='TEST 001',soldAt='2026-01-01')
    def test_reference_and_sale_separate(self):
        b=self.batch(); c=b['cards'][0]
        c['snkr']=self.quote(); c['psa10Sold']=self.sale()
        h=archive(b)
        self.assertEqual([len(h[k]) for k in ('reference','asking','verified_sales')],[1,0,1])
        self.assertEqual(archive(b,h),h)
        self.assertEqual(archive(self.batch(),h),h)
    def test_median_is_reference(self):
        b=self.batch(); b['cards'][0]['psa10Sold']=dict(self.quote(),kind='sold_median')
        self.assertEqual(len(archive(b)['reference']),1)
    def test_unverified_rejected(self):
        b=self.batch(); b['cards'][0]['psa10Sold']=dict(self.sale(),verified=False)
        with self.assertRaises(ValueError): archive(b)
    def test_wrong_identity(self):
        b=self.batch(); b['cards'][0]['psa10Sold']=dict(self.sale(),cardNumber='OTHER')
        with self.assertRaises(ValueError): archive(b)
    def test_raw_condition(self):
        b=self.batch(); b['cards'][0]['raw']=dict(self.sale(),grade='raw',condition='B')
        with self.assertRaises(ValueError): archive(b)
    def test_direct_listing(self):
        b=self.batch(); b['cards'][0]['snkr']=dict(self.quote(),kind='asking',verified=True,verificationMethod='direct_listing',grade='PSA10',cardNumber='TEST 001')
        self.assertEqual(len(archive(b)['asking']),1)
    def test_actual_top30(self):
        p=Path(__file__).parent/'fixtures/top30-2026-11-29.json'
        b=json.loads(p.read_text()); self.assertEqual(len(b['cards']),30)
        self.assertEqual(sum(map(len,archive(b).values())),0)
        with tempfile.TemporaryDirectory() as t:
            dest=Path(t)/'archive.json'
            subprocess.run([sys.executable,str(Path(__file__).parent/'market_archive.py'),str(p),str(dest),'--write'],check=True)
            self.assertEqual(json.loads(dest.read_text()),archive(b))
if __name__=='__main__': unittest.main()
