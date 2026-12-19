import os, re, hashlib, json, datetime as dt, urllib.request, urllib.parse
from copy import deepcopy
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
SLAM_ALIASES={
    'australian-open':'australian-open',
    'roland-garros':'roland-garros','french-open':'roland-garros',
    'wimbledon':'wimbledon','us-open':'us-open',
}
def slam_key(event):
    # Match known upstream tournament IDs only, never a generic title or a match event.
    uid=str(event.get('UID',''))
    match=re.fullmatch(r'tournament-(\d{4})-(?:wta-)?([a-z-]+)@tennisdata\.io',uid)
    if not match or match.group(2) not in SLAM_ALIASES:
        return None
    start=event.decoded('DTSTART')
    end=event.decoded('DTEND') if event.get('DTEND') else None
    if type(start) is not dt.date or type(end) is not dt.date or start>=end:
        return None
    return (match.group(1),SLAM_ALIASES[match.group(2)],start,end,str(event.get('LOCATION','')).strip().casefold())

def deduplicate_slams(calendar):
    groups={}
    for event in calendar.walk('VEVENT'):
        key=slam_key(event)
        if key:
            groups.setdefault(key,[]).append(event)
    removed=set()
    for events in groups.values():
        if len(events)<2:
            continue
        # Prefer the original ATP UID, so an existing subscription updates in place.
        ordered=sorted(events,key=lambda event:('-wta-' in str(event['UID']),str(event['UID'])))
        keep=ordered[0]
        men=next((e for e in ordered if '-wta-' not in str(e['UID'])),None)
        women=next((e for e in ordered if '-wta-' in str(e['UID'])),None)
        if men is not None and women is not None:
            notes=[]
            for label,event in [('男子赛事',men),('女子赛事',women)]:
                description=str(event.get('DESCRIPTION','')).strip()
                url=str(event.get('URL','')).strip()
                notes.append(label+'：\n'+description+('\n'+url if url and url not in description else ''))
            if keep.get('DESCRIPTION') is not None:
                del keep['DESCRIPTION']
            keep.add('description','四大满贯｜男女赛事合并展示\n\n'+'\n\n'.join(notes))
        removed.update(id(e) for e in ordered[1:])
    calendar.subcomponents=[e for e in calendar.subcomponents if id(e) not in removed]
    return len(removed)

def legacy_slam_calendar(calendar):
    # V0.1 used /slam.ics and hashed tournament IDs; keep those subscribers current.
    clone=deepcopy(calendar)
    names={'australian-open':'Australian Open','roland-garros':'Roland-Garros','wimbledon':'Wimbledon','us-open':'US Open'}
    groups={}
    for event in clone.walk('VEVENT'):
        key=slam_key(event)
        if key:
            groups.setdefault(key[:2],[]).append(event)
    for (year,slug),events in groups.items():
        # Conflicting dates are not merged or assigned the same ID.
        if len(events)==1:
            uid=hashlib.sha256(f'{year}|slam|{names[slug]}'.encode()).hexdigest()[:32]+'@tennis-calendar'
            del events[0]['UID']
            events[0].add('uid',uid)
    return clone

def update_tournaments():
    pending={}
    for key,slug in SOURCES.items():
        c=Calendar.from_ical(fetch('https://tennisdata.io/calendar/'+slug+'.ics'))
        events=c.walk('VEVENT')
        if not events or any(not e.get('UID') or not e.get('DTSTART') for e in events): raise ValueError('Invalid or empty feed: '+key)
        c['X-WR-CALNAME']=NAMES[key]
        for e in events:
            if e.get('SUMMARY'): e['SUMMARY']=translate(str(e['SUMMARY']))
        removed=deduplicate_slams(c)
        print(f'{key}: removed {removed} duplicate Grand Slam events')
        pending[key]=c
    pending['slam']=legacy_slam_calendar(pending['grand-slams'])
    for key,c in pending.items():
        write(key,c)
def label(obj):
    return str(obj.get('name') or '') if isinstance(obj,dict) else str(obj or '')

ROUND_NAMES={'Final':'决赛','1/2':'半决赛','Semifinal':'半决赛','1/4':'四分之一决赛','Quarterfinal':'四分之一决赛','1/8':'十六强'}
HOST='tennis-api-atp-wta-itf.p.rapidapi.com'
MAX_PAGES_PER_TOUR=2
PAGE_SIZE=500

def parse_match(row,tour):
    start=row.get('startTime') or row.get('date')
    if row.get('startTimeStatus')=='not_scheduled' or not start:
        return None
    mid=row.get('matchId') or row.get('id')
    tournament=label(row.get('tournament'))
    p1,p2=label(row.get('player1')),label(row.get('player2'))
    if not all((mid,tournament,p1,p2)):
        raise ValueError('Scheduled match is missing required fields')
    stamp=dt.datetime.fromisoformat(start.replace('Z','+00:00'))
    if stamp.tzinfo is None:
        raise ValueError('Missing match time zone')
    round_name=label(row.get('round'))
    round_name=ROUND_NAMES.get(round_name,round_name)
    uid=f'{tour}-{mid}@personal-tennis-calendar'
    return uid,stamp.astimezone(dt.timezone.utc),f"🎾 {translate(tournament)}｜{'男单' if tour=='atp' else '女单'} {round_name}｜{p1} vs {p2}"

def fixtures(key,tour):
    for page in range(1,MAX_PAGES_PER_TOUR+1):
        query=urllib.parse.urlencode({'include':'round,tournament,tournament.rank','filter':'PlayerGroup:singles;TourRank:2,3,4,7','pageSize':PAGE_SIZE,'pageNo':page})
        payload=json.loads(fetch(f'https://{HOST}/tennis/v2/{tour}/fixtures?{query}',{'X-RapidAPI-Host':HOST,'X-RapidAPI-Key':key}))
        if not isinstance(payload.get('data'),list) or not isinstance(payload.get('hasNextPage'),bool):
            raise ValueError('Unexpected fixtures response envelope')
        yield from payload['data']
        if not payload['hasNextPage'] or not payload['data']:
            return
    raise ValueError('Fixtures pagination exceeded safe per-run request limit; existing calendar retained')

def match_event(uid,stamp,title,old=None,now=None):
    now=now or dt.datetime.now(dt.timezone.utc)
    description='计划开赛时间；可能因前序比赛或天气变化。结束时间未确定。数据源：Tennis API'
    if old is not None and old.decoded('DTSTART')==stamp and str(old.get('SUMMARY'))==title and str(old.get('DESCRIPTION'))==description:
        return deepcopy(old)
    event=Event()
    event.add('uid',uid)
    event.add('dtstamp',now)
    event.add('dtstart',stamp)
    event.add('sequence',int(old.get('SEQUENCE',0))+1 if old is not None else 0)
    event.add('summary',title)
    event.add('description',description)
    return event

def previous_matches():
    path=OUT/'matches.ics'
    if not path.exists():
        return {}
    old=Calendar.from_ical(path.read_bytes())
    return {str(e['UID']):e for e in old.walk('VEVENT') if e.get('UID') and e.get('DTSTART')}

def update_matches():
    key=os.environ.get('RAPIDAPI_KEY')
    if not key:
        print('No RAPIDAPI_KEY: matches skipped')
        return
    publish=os.environ.get('PUBLISH_MATCHES','').lower()=='true'
    cal=base('网球单场比赛')
    seen=set()
    old=previous_matches() if publish else {}
    total_rows=0
    now=dt.datetime.now(dt.timezone.utc)
    for tour in ('atp','wta'):
        total,scheduled,unscheduled=0,0,0
        for row in fixtures(key,tour):
            total+=1
            total_rows+=1
            match=parse_match(row,tour)
            if match is None:
                unscheduled+=1
                continue
            uid,stamp,title=match
            if uid in seen:
                continue
            seen.add(uid)
            scheduled+=1
            cal.add_component(match_event(uid,stamp,title,old.get(uid),now))
        print(f'{tour.upper()} API OK: rows={total}, scheduled={scheduled}, time_tba={unscheduled}')
    # This serializes the calendar even in validation mode, without publishing or logging match data.
    Calendar.from_ical(cal.to_ical())
    if publish:
        if total_rows==0 and old and any(isinstance(e.decoded('DTSTART'),dt.datetime) and e.decoded('DTSTART')>=now for e in old.values()):
            print('Empty upstream snapshot with future matches present; existing calendar retained')
            return
        # Retain recently started entries for review; never invent results.
        for uid,event in old.items():
            if uid not in seen:
                stamp=event.decoded('DTSTART')
                if isinstance(stamp,dt.datetime) and now-dt.timedelta(days=7)<=stamp<now:
                    cal.add_component(event)
        write('matches',cal)
        print(f'Match calendar written: {len(seen)} scheduled events plus recent entries')
    else:
        print(f'Validation only: {len(seen)} timed events; match data not published')

if __name__=='__main__':
    import sys
    if '--matches-only' in sys.argv: update_matches()
    elif '--tournaments-only' in sys.argv: update_tournaments()
    else: update_tournaments(); update_matches()
