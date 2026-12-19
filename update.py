import os, json, datetime as dt, urllib.request, urllib.parse
from pathlib import Path
from icalendar import Calendar, Event
OUT=Path('public'); OUT.mkdir(exist_ok=True)
SOURCES={'tour':'tour','atp':'atp','wta':'wta','grand-slams':'grand-slams'}
NAMES={'tour':'网球巡回赛','atp':'ATP 男子巡回赛','wta':'WTA 女子巡回赛','grand-slams':'四大满贯'}
TRANSLATIONS={'Australian Open':'澳大利亚网球公开赛','Roland Garros':'法国网球公开赛','French Open':'法国网球公开赛','Wimbledon':'温布尔登网球锦标赛','US Open':'美国网球公开赛'}
def fetch(url,headers=None):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'PersonalTennisCalendar/1.0',**(headers or {})}),timeout=45) as r: return r.read()
def translate(text):
    for en,zh in TRANSLATIONS.items(): text=text.replace(en,zh)
    return text
def write(name, cal):
    path=OUT/(name+'.ics'); tmp=path.with_suffix('.tmp'); tmp.write_bytes(cal.to_ical()); tmp.replace(path)
def base(name):
    c=Calendar(); c.add('prodid','-//Personal Tennis Calendar//ZH'); c.add('version','2.0'); c.add('x-wr-calname',name); return c
def update_tournaments():
    for key,slug in SOURCES.items():
        c=Calendar.from_ical(fetch('https://tennisdata.io/calendar/'+slug+'.ics'))
        events=c.walk('VEVENT')
        if not events or any(not e.get('UID') or not e.get('DTSTART') for e in events): raise ValueError('Invalid or empty feed: '+key)
        c['X-WR-CALNAME']=NAMES[key]
        for e in events:
            if e.get('SUMMARY'): e['SUMMARY']=translate(str(e['SUMMARY']))
        write(key,c)
def label(obj):
    return str(obj.get('name','')) if isinstance(obj,dict) else str(obj or '')
def update_matches():
    key=os.environ.get('RAPIDAPI_KEY')
    if not key: print('No RAPIDAPI_KEY: matches skipped'); return
    host='tennis-api-atp-wta-itf.p.rapidapi.com'; cal=base('网球单场比赛'); seen=set()
    for tour in ('atp','wta'):
        page=1
        while True:
            query=urllib.parse.urlencode({'include':'round,tournament,tournament.rank','filter':'PlayerGroup:singles;TourRank:2,3,4','pageSize':100,'pageNo':page})
            data=json.loads(fetch(f'https://{host}/tennis/v2/{tour}/fixtures?{query}',{'X-RapidAPI-Host':host,'X-RapidAPI-Key':key}))
            for row in data['data']:
                start=row.get('startTime') or row.get('date'); mid=row.get('matchId') or row.get('id')
                if not start or not mid: continue
                uid=f'{tour}-{mid}@personal-tennis-calendar';
                if uid in seen: continue
                seen.add(uid); stamp=dt.datetime.fromisoformat(start.replace('Z','+00:00'))
                if stamp.tzinfo is None: raise ValueError('Missing time zone')
                e=Event(); e.add('uid',uid); e.add('dtstamp',dt.datetime.now(dt.timezone.utc)); e.add('dtstart',stamp.astimezone(dt.timezone.utc)); e.add('summary',f"🎾 {translate(label(row.get('tournament')))} {label(row.get('round'))} | {label(row.get('player1')) or '待定'} vs {label(row.get('player2')) or '待定'}"); e.add('description','计划开赛时间；可能因前序比赛或天气变化。结束时间未确定。'); cal.add_component(e)
            if not data.get('hasNextPage'): break
            page+=1
            if page>100: raise ValueError('Pagination limit exceeded')
    write('matches',cal)
if __name__=='__main__':
    import sys
    if '--matches-only' in sys.argv: update_matches()
    else: update_tournaments(); update_matches()
