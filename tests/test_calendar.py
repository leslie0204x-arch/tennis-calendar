import unittest, sys, datetime as dt
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import update
class Tests(unittest.TestCase):
    def row(self):
        return {'matchId':123,'startTime':'2027-01-17T08:30:00Z','startTimeStatus':'scheduled','tournament':{'name':'Australian Open'},'round':{'name':'Final'},'player1':{'name':'A'},'player2':{'name':'B'}}
    def test_match(self):
        uid,stamp,title=update.parse_match(self.row(),'atp')
        self.assertEqual(uid,'atp-123@personal-tennis-calendar')
        self.assertEqual(stamp.hour,8)
        self.assertIn('决赛',title)
    def test_tba(self):
        self.assertIsNone(update.parse_match({**self.row(),'startTimeStatus':'not_scheduled'},'atp'))
    def test_reschedule(self):
        uid,stamp,title=update.parse_match(self.row(),'atp')
        old=update.match_event(uid,stamp,title)
        same=update.match_event(uid,stamp,title,old)
        self.assertEqual(same.to_ical(),old.to_ical())
        new=update.match_event(uid,stamp+dt.timedelta(hours=2),title,old)
        self.assertEqual(str(new['UID']),str(old['UID']))
        self.assertEqual(int(new['SEQUENCE']),1)
    def test_pagination_cap(self):
        with patch.object(update,'fetch',return_value=b'{"data":[{}],"hasNextPage":true}') as f:
            with self.assertRaises(ValueError):
                list(update.fixtures('test','atp'))
            self.assertEqual(f.call_count,2)
    def test_empty(self):
        with patch.object(update,'fetch',return_value=b'{"data":[],"hasNextPage":false}'):
            self.assertEqual(list(update.fixtures('test','wta')),[])
    def test_invalid_time(self):
        with self.assertRaises(ValueError):
            update.parse_match({**self.row(),'startTime':'2027-01-17T08:30:00'},'atp')
if __name__=='__main__': unittest.main()
