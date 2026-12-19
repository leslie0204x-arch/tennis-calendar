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
        self.assertIn('决赛 / Final',title)
        self.assertIn('澳大利亚网球公开赛 / Australian Open',title)
        self.assertIn('男单 / Men’s singles',title)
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
    def test_tournament_temporary_outage_retry(self):
        error=update.urllib.error.HTTPError('https://example.com',503,'Unavailable',{},None)
        with patch.object(update,'fetch',side_effect=[error,error,b'calendar']) as fetch, patch.object(update.time,'sleep') as sleep:
            self.assertEqual(update.fetch_tournament_feed('atp'),b'calendar')
            self.assertEqual(fetch.call_count,3)
            self.assertEqual([call.args[0] for call in sleep.call_args_list],[5,15])
    def test_tournament_permanent_error_no_retry(self):
        error=update.urllib.error.HTTPError('https://example.com',404,'Not found',{},None)
        with patch.object(update,'fetch',side_effect=error) as fetch, patch.object(update.time,'sleep') as sleep:
            with self.assertRaises(update.urllib.error.HTTPError):
                update.fetch_tournament_feed('atp')
            self.assertEqual(fetch.call_count,1)
            sleep.assert_not_called()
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
    def test_bilingual_tournament(self):
        event=self.slam('australian-open')
        del event['DESCRIPTION']
        event.add('description','Grand Slam · Hard\nDefending champion: A\nDraw and results: https://example.com\nTennisData · Tennis by the numbers')
        uid=str(event['UID'])
        update.localize_tournament(event)
        self.assertEqual(str(event['SUMMARY']),'澳大利亚网球公开赛 / Australian Open 2027')
        self.assertEqual(str(event['UID']),uid)
        self.assertEqual(event.decoded('DTSTART'),dt.date(2027,1,17))
        self.assertEqual(event.decoded('DTEND'),dt.date(2027,2,1))
        notes=str(event['DESCRIPTION'])
        for value in ('2027-01-17 – 2027-01-31','墨尔本 / Melbourne','四大满贯 / Grand Slam','硬地 / Hard','卫冕冠军 / Defending champion: A','签表及赛果 / Draw and results: https://example.com','数据来源 / Source: TennisData'):
            self.assertIn(value,notes)
        self.assertEqual(update.translate('◎ New Sponsor Open 2027','Dubai'),'◎ 迪拜网球赛事 / New Sponsor Open 2027')
    def test_legacy_slam_uid(self):
        cal=update.base('Test')
        cal.add_component(self.slam('australian-open'))
        alias=update.legacy_slam_calendar(cal)
        self.assertEqual(str(alias.walk('VEVENT')[0]['UID']),'59c499768322e3743d90629b1d3eff08@tennis-calendar')
        self.assertEqual(str(cal.walk('VEVENT')[0]['UID']),'tournament-2027-australian-open@tennisdata.io')
if __name__=='__main__': unittest.main()
