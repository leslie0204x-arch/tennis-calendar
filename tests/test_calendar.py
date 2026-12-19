import unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import update
class Tests(unittest.TestCase):
    def test_fold(self):
        s='SUMMARY:'+ '网球'*60
        f=update.fold(s); self.assertTrue(all(len(x.encode())<=75 for x in f.split('\r\n'))); self.assertEqual(f.replace('\r\n ',''),s)
    def test_seed(self):
        self.assertGreaterEqual(len(update.seed()),115)
        self.assertGreaterEqual(sum(e["cat"]=="slam" for e in update.seed().values()),4)
    def test_end(self):
        e=next(e for e in update.seed().values() if '澳网' in e['title']); e.update(stamp='20261219T000000Z',seq=0)
        self.assertIn('DTEND;VALUE=DATE:20270201',update.event('test',e))
    def test_match(self):
        m={'id':'1','date':'2027-01-17T08:00:00Z','timeValid':True,'competitors':[{'athlete':{'displayName':'A'}},{'athlete':{'displayName':'B'}}]}
        p={'events':[{'name':'Australian Open','groupings':[{'name':'Mens Singles','competitions':[m]}]}]}
        a=update.parse(p,'atp'); self.assertEqual(len(a),1); m['timeValid']=False; self.assertFalse(update.parse(p,'atp'))
    def test_files(self):
        for p in update.OUT.glob('*.ics'):
            b=p.read_bytes(); self.assertTrue(b.startswith(b'BEGIN:VCALENDAR\r\n')); self.assertTrue(b.endswith(b'END:VCALENDAR\r\n')); self.assertTrue(all(len(l)<=75 for l in b.split(b'\r\n')))
