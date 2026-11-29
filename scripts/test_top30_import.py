import json, unittest, tempfile, subprocess, sys
from pathlib import Path
from market_history import merge
class ImportTest(unittest.TestCase):
 def test_actual_ranking(self):
  p=Path(__file__).parent/'fixtures/top30-2026-11-29.json'
  d=json.loads(p.read_text())
  self.assertEqual(len(d['cards']),30)
  self.assertEqual(len({c['number'] for c in d['cards']}),30)
  self.assertEqual(merge(d,{}),{})
  self.assertTrue(all(type(c['weeklyTrades']) is int for c in d['cards']))
  with tempfile.TemporaryDirectory() as t:
   h=Path(t)/'history.json'
   subprocess.run([sys.executable,str(Path(__file__).parent/'market_history.py'),str(p),str(h),'--write'],check=True)
   self.assertEqual(json.loads(h.read_text()),{})
if __name__=='__main__': unittest.main()
