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
    def slam(self,slug,start=dt.date(2027,1,17),end=dt.date(2027,2,1),location='Melbourne'):
        event=update.Event()
        event.add('uid',f'tournament-2027-{slug}@tennisdata.io')
        event.add('dtstart',start)
        event.add('dtend',end)
        event.add('dtstamp',dt.datetime(2026,12,19,tzinfo=dt.timezone.utc))
        event.add('summary','Australian Open 2027')
        event.add('location',location)
        event.add('description',slug)
        return event
    def test_slam_dedup(self):
        cal=update.base('Test')
        cal.add_component(self.slam('wta-australian-open'))
        cal.add_component(self.slam('australian-open'))
        self.assertEqual(update.deduplicate_slams(cal),1)
        items=cal.walk('VEVENT')
        self.assertEqual(len(items),1)
        self.assertEqual(str(items[0]['UID']),'tournament-2027-australian-open@tennisdata.io')
        self.assertIn('女子赛事',str(items[0]['DESCRIPTION']))
        self.assertEqual(update.deduplicate_slams(cal),0)
        self.assertEqual(len(update.Calendar.from_ical(cal.to_ical()).walk('VEVENT')),1)
    def test_non_slam_and_conflict_preserved(self):
        cal=update.base('Test')
        cal.add_component(self.slam('australian-open'))
        cal.add_component(self.slam('wta-australian-open',end=dt.date(2027,2,2)))
        cal.add_component(self.slam('indian-wells'))
        cal.add_component(self.slam('wta-indian-wells'))
        self.assertEqual(update.deduplicate_slams(cal),0)
        self.assertEqual(len(cal.walk('VEVENT')),4)
    def test_french_alias(self):
        cal=update.base('Test')
        cal.add_component(self.slam('roland-garros'))
        cal.add_component(self.slam('wta-french-open'))
        self.assertEqual(update.deduplicate_slams(cal),1)
    def test_legacy_slam_uid(self):
        cal=update.base('Test')
        cal.add_component(self.slam('australian-open'))
        alias=update.legacy_slam_calendar(cal)
        self.assertEqual(str(alias.walk('VEVENT')[0]['UID']),'59c499768322e3743d90629b1d3eff08@tennis-calendar')
        self.assertEqual(str(cal.walk('VEVENT')[0]['UID']),'tournament-2027-australian-open@tennisdata.io')
if __name__=='__main__': unittest.main()
