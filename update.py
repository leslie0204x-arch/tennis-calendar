import os, re, hashlib, json, datetime as dt, urllib.request, urllib.parse, urllib.error, time, unicodedata
from copy import deepcopy
from pathlib import Path
from icalendar import Calendar, Event, Alarm
OUT=Path('public'); OUT.mkdir(exist_ok=True)
SOURCES={'tour':'tour','atp':'atp','wta':'wta','grand-slams':'grand-slams'}
NAMES={'tour':'网球巡回赛','atp':'ATP 男子巡回赛','wta':'WTA 女子巡回赛','grand-slams':'四大满贯'}
TRANSLATIONS={"australian open":"澳大利亚网球公开赛","roland garros":"法国网球公开赛","roland-garros":"法国网球公开赛","french open":"法国网球公开赛","wimbledon":"温布尔登网球锦标赛","us open":"美国网球公开赛","u.s. open":"美国网球公开赛","wta finals":"WTA 年终总决赛","nitto atp finals":"ATP 年终总决赛","atp finals":"ATP 年终总决赛","next gen atp finals":"ATP 新生代总决赛","bnp paribas fortis european open":"欧洲网球公开赛","grand prix auvergne-rhone-alpes":"奥弗涅-罗讷-阿尔卑斯大奖赛","erste bank open":"维也纳公开赛","swiss indoors basel":"巴塞尔室内网球赛","rolex paris masters":"巴黎大师赛","indian wells":"印第安维尔斯公开赛","indian wells open":"印第安维尔斯公开赛","miami":"迈阿密公开赛","miami open":"迈阿密公开赛","monte-carlo masters":"蒙特卡洛大师赛","madrid":"马德里公开赛","madrid open":"马德里公开赛","rome":"罗马公开赛","italian open":"意大利网球公开赛","national bank open":"加拿大网球公开赛","cincinnati":"辛辛那提公开赛","cincinnati open":"辛辛那提公开赛","rolex shanghai masters":"上海大师赛","china open":"中国网球公开赛","kinoshita group japan open tennis championships":"日本网球公开赛","queen's club championships":"女王俱乐部网球锦标赛","halle open":"哈雷公开赛","hong kong tennis open":"香港网球公开赛","argentina open":"阿根廷网球公开赛","chile open":"智利网球公开赛","mexican open":"墨西哥网球公开赛","qatar open":"卡塔尔网球公开赛","u.s. men's clay court championship":"美国男子红土网球锦标赛","bmw open":"慕尼黑宝马公开赛","grand prix hassan ii":"哈桑二世网球大奖赛","nordea open":"瑞典网球公开赛","mubadala dc open":"华盛顿网球公开赛","asb classic":"奥克兰经典赛","open occitanie":"奥克西塔尼公开赛","tiriac open":"布加勒斯特网球公开赛","libéma open":"利贝马公开赛","generali open":"基茨比厄尔公开赛","almaty open":"阿拉木图公开赛","bybit stockholm open":"斯德哥尔摩公开赛","brisbane international":"布里斯班国际赛","adelaide international":"阿德莱德国际赛","dallas open":"达拉斯公开赛","rotterdam open":"鹿特丹公开赛","delray beach open":"德尔雷海滩公开赛","rio open":"里约公开赛","dubai tennis championships":"迪拜网球锦标赛","barcelona open":"巴塞罗那公开赛","geneva open":"日内瓦公开赛","hamburg open":"汉堡公开赛","stuttgart open":"斯图加特公开赛","vanda pharmaceuticals mallorca championships":"马略卡网球锦标赛","lexus eastbourne open":"伊斯特本公开赛","efg swiss open gstaad":"格施塔德瑞士公开赛","plava laguna croatia open umag":"乌马格克罗地亚公开赛","millennium estoril open":"埃斯托里尔公开赛","mifel tennis open by telcel oppo":"洛斯卡沃斯网球公开赛","winston-salem open":"温斯顿-塞勒姆公开赛","aito hangzhou open":"杭州公开赛","chengdu open":"成都公开赛"}
CITIES={"almaty":"阿拉木图","brussels":"布鲁塞尔","ningbo":"宁波","osaka":"大阪","lyon":"里昂","vienna":"维也纳","guangzhou":"广州","basel":"巴塞尔","tokyo":"东京","chennai":"金奈","hong kong":"香港","paris":"巴黎","stockholm":"斯德哥尔摩","indian wells":"印第安维尔斯","turin":"都灵","reggio calabria":"雷焦卡拉布里亚","brisbane":"布里斯班","auckland":"奥克兰","adelaide":"阿德莱德","hobart":"霍巴特","melbourne":"墨尔本","abu dhabi":"阿布扎比","cluj-napoca":"克卢日-纳波卡","ostrava":"俄斯特拉发","montpellier":"蒙彼利埃","doha":"多哈","buenos aires":"布宜诺斯艾利斯","dallas":"达拉斯","rotterdam":"鹿特丹","dubai":"迪拜","delray beach":"德尔雷海滩","rio de janeiro":"里约热内卢","austin":"奥斯汀","santiago":"圣地亚哥","mérida":"梅里达","merida":"梅里达","acapulco":"阿卡普尔科","miami":"迈阿密","bogota":"波哥大","charleston":"查尔斯顿","marrakech":"马拉喀什","bucharest":"布加勒斯特","houston":"休斯敦","monte-carlo":"蒙特卡洛","linz":"林茨","munich":"慕尼黑","barcelona":"巴塞罗那","rouen":"鲁昂","stuttgart":"斯图加特","madrid":"马德里","rabat":"拉巴特","rome":"罗马","geneva":"日内瓦","hamburg":"汉堡","strasbourg":"斯特拉斯堡","'s-hertogenbosch":"斯海尔托亨博斯","london":"伦敦","berlin":"柏林","halle":"哈雷","nottingham":"诺丁汉","bad homburg":"巴特洪堡","mallorca":"马略卡","eastbourne":"伊斯特本","athens":"雅典","gstaad":"格施塔德","bastad":"巴斯塔德","umag":"乌马格","kitzbuhel":"基茨比厄尔","iasi":"雅西","estoril":"埃斯托里尔","prague":"布拉格","memphis":"孟菲斯","los cabos":"洛斯卡沃斯","washington":"华盛顿","washington dc":"华盛顿","montreal":"蒙特利尔","toronto":"多伦多","cincinnati":"辛辛那提","monterrey":"蒙特雷","winston-salem":"温斯顿-塞勒姆","new york":"纽约","guadalajara":"瓜达拉哈拉","sao paulo":"圣保罗","seoul":"首尔","singapore":"新加坡","hangzhou":"杭州","chengdu":"成都","beijing":"北京","shanghai":"上海","wuhan":"武汉","manila":"马尼拉","charlotte":"夏洛特"}
SURFACES={'Hard':'硬地','Clay':'红土','Grass':'草地','Indoor':'室内','Carpet':'地毯'}
def fetch(url,headers=None):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'PersonalTennisCalendar/1.0',**(headers or {})}),timeout=45) as r: return r.read()
def translate(text, location=''):
    # Keep the exact original English title (including sponsors and year).
    original=text.strip()
    name=re.sub(r'^◎\s*','',original)
    name=re.sub(r'\s+\d{4}$','',name).strip()
    if ' / ' in original:
        return original
    zh=TRANSLATIONS.get(name.casefold())
    if not zh:
        city=CITIES.get(location.strip().casefold()) or CITIES.get(name.casefold())
        # A descriptive Chinese name, not an invented official Chinese sponsor name.
        zh=city+'网球赛事' if city else '网球赛事'
    prefix='◎ ' if original.startswith('◎') else ''
    return f"{prefix}{zh} / {original.removeprefix('◎').strip()}"

def bilingual_note(text):
    results=[]
    for line in text.splitlines():
        m=re.fullmatch(r'(ATP(?: \d+| Finals)?|WTA(?: \d+| Finals)?|Grand Slam)\s*·\s*(.+)',line)
        if m:
            level,surface=m.groups()
            level_zh={'Grand Slam':'四大满贯','ATP Finals':'ATP 年终总决赛','WTA Finals':'WTA 年终总决赛'}.get(level,level)
            results.append('级别 / Level: '+(level if level_zh==level else level_zh+' / '+level))
            results.append('场地 / Surface: '+(SURFACES[surface]+' / '+surface if surface in SURFACES else surface))
        elif line.startswith('Defending champion:'):
            results.append('卫冕冠军 / '+line)
        elif line.startswith('Draw and results:'):
            results.append('签表及赛果 / '+line)
        elif line=='TennisData · Tennis by the numbers':
            results.append('数据来源 / Source: '+line)
        else:
            results.append(line)
    return '\n'.join(results)

def localize_tournament(event):
    location=str(event.get('LOCATION',''))
    if event.get('SUMMARY'):
        title=translate(str(event['SUMMARY']),location)
        del event['SUMMARY']
        event.add('summary',title)
    notes=[]
    start=event.decoded('DTSTART')
    end=event.decoded('DTEND') if event.get('DTEND') else None
    if type(start) is dt.date:
        last=end-dt.timedelta(days=1) if type(end) is dt.date and end>start else start
        notes.append('赛事日期 / Dates: '+start.isoformat()+((' – '+last.isoformat()) if last!=start else ''))
        notes.append('全天赛事日程，非单场开赛时间 / All-day tournament schedule, not individual match times')
    if location:
        city=CITIES.get(location.strip().casefold())
        notes.append('地点 / Location: '+(city+' / ' if city else '')+location)
    description=bilingual_note(str(event.get('DESCRIPTION','')))
    if description:
        notes.append(description)
    if event.get('DESCRIPTION') is not None:
        del event['DESCRIPTION']
    event.add('description','\n\n'.join(notes))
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
            for label,event in [('男子赛事 / Men',men),('女子赛事 / Women',women)]:
                description=str(event.get('DESCRIPTION','')).strip()
                url=str(event.get('URL','')).strip()
                notes.append(label+'：\n'+description+('\n'+url if url and url not in description else ''))
            if keep.get('DESCRIPTION') is not None:
                del keep['DESCRIPTION']
            keep.add('description','四大满贯｜男女赛事合并展示 / Grand Slam | Men’s and women’s events combined\n\n'+'\n\n'.join(notes))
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

def fetch_tournament_feed(slug):
    # Temporary upstream outages should not invalidate the existing calendars.
    url='https://tennisdata.io/calendar/'+slug+'.ics'
    for attempt in range(3):
        try:
            return fetch(url)
        except urllib.error.HTTPError as exc:
            if exc.code not in (500,502,503,504) or attempt==2:
                raise
            reason=f'HTTP {exc.code}'
        except (urllib.error.URLError,TimeoutError) as exc:
            if attempt==2:
                raise
            reason=type(exc).__name__
        delay=(5,15)[attempt]
        print(f'Tournament feed {slug}: {reason}; retry in {delay}s',flush=True)
        time.sleep(delay)

def update_tournaments():
    pending={}
    for key,slug in SOURCES.items():
        c=Calendar.from_ical(fetch_tournament_feed(slug))
        events=c.walk('VEVENT')
        if not events or any(not e.get('UID') or not e.get('DTSTART') for e in events): raise ValueError('Invalid or empty feed: '+key)
        c['X-WR-CALNAME']=NAMES[key]
        removed=deduplicate_slams(c)
        for e in c.walk('VEVENT'):
            localize_tournament(e)
        print(f'{key}: removed {removed} duplicate Grand Slam events')
        pending[key]=c
    pending['slam']=legacy_slam_calendar(pending['grand-slams'])
    for key,c in pending.items():
        write(key,c)
def label(obj):
    return str(obj.get('name') or '') if isinstance(obj,dict) else str(obj or '')

ROUND_NAMES={'Final':'决赛 / Final','1/2':'半决赛 / Semifinal','Semifinal':'半决赛 / Semifinal','1/4':'四分之一决赛 / Quarterfinal','Quarterfinal':'四分之一决赛 / Quarterfinal','1/8':'十六强 / Round of 16','Round of 16':'十六强 / Round of 16','Round of 32':'三十二强 / Round of 32','Round of 64':'六十四强 / Round of 64','Round of 128':'一百二十八强 / Round of 128','Round Robin':'小组循环赛 / Round Robin','Qualifying':'资格赛 / Qualifying'}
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
    code=round_code(row)
    round_name={'semifinal':'半决赛 / Semifinal','final':'决赛 / Final'}.get(code,ROUND_NAMES.get(round_name,('轮次 / Round: '+round_name) if round_name else '轮次待定 / Round TBD'))
    uid=f'{tour}-{mid}@personal-tennis-calendar'
    return uid,stamp.astimezone(dt.timezone.utc),f"🎾 {translate(tournament)}｜{'男单 / Men’s singles' if tour=='atp' else '女单 / Women’s singles'} {round_name}｜{p1} vs {p2}"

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

LEVELS={'slam':'四大满贯 / Grand Slam','1000':'ATP/WTA 1000','500':'ATP/WTA 500','250':'ATP/WTA 250','finals':'年终总决赛 / Tour Finals','main':'巡回赛（级别未细分） / Main Tour','unknown':'级别未确认 / Unknown'}
PLAYER_ALIASES={'辛纳':'sinner','阿尔卡拉斯':'alcaraz','德约科维奇':'djokovic','郑钦文':'qinwen zheng','斯瓦泰克':'swiatek','萨巴伦卡':'sabalenka','高芙':'gauff','梅德韦杰夫':'medvedev','兹维列夫':'zverev','纳达尔':'nadal','费德勒':'federer','张之臻':'zhizhen zhang','商竣程':'juncheng shang','王欣瑜':'xinyu wang','王曦雨':'xiyu wang','莱巴金娜':'rybakina','佩古拉':'pegula','鲍里妮':'paolini','穆塞蒂':'musetti'}
DEFAULT_PREFERENCES={'players':[],'levels':['slam','1000'],'rounds':['semifinal','final'],'reminders_minutes':[1440,30]}
def norm(value):
    return ' '.join(re.findall(r'\w+', ''.join(ch for ch in unicodedata.normalize('NFKD',str(value).casefold()) if not unicodedata.combining(ch))))

def player_match(query, name):
    q=norm(PLAYER_ALIASES.get(query.strip(),query))
    n=norm(name)
    # Full names (including reversed order) or a complete surname, not substring matches.
    return bool(q) and (q==n or sorted(q.split())==sorted(n.split()) or (len(q.split())==1 and q in n.split()))

def round_code(row):
    raw=label(row.get('round'))
    r=norm(raw)
    obj=row.get('round') if isinstance(row.get('round'),dict) else {}
    rid=str(row.get('roundId') or obj.get('id') or '')
    if r in ('1 2','semifinal','semi final','semifinals','semi finals','sf') or rid=='10': return 'semifinal'
    if r in ('final','finals','f') or rid=='12': return 'final'
    return 'other'

def annual_levels():
    # Reuse existing yearly ICS; no additional API calls. Only accept unambiguous same-tour name/date matches.
    out={}
    for tour in ('atp','wta'):
        path=OUT/(tour+'.ics')
        if not path.exists(): continue
        for e in Calendar.from_ical(path.read_bytes()).walk('VEVENT'):
            title=str(e.get('SUMMARY','')).split(' / ')[-1].strip().removeprefix('◎').strip()
            title=re.sub(r'\s+\d{4}$','',title)
            start=e.decoded('DTSTART')
            end=e.decoded('DTEND') if e.get('DTEND') else start
            if type(start) is not dt.date or type(end) is not dt.date: continue
            m=re.search(r'\b'+tour.upper()+r'\s+(250|500|1000)\b',str(e.get('DESCRIPTION','')))
            if m: out.setdefault((tour,norm(title)),[]).append((start,end,m.group(1)))
    return out

def match_level(row,tour,stamp,index):
    obj=row.get('tournament')
    obj=obj if isinstance(obj,dict) else {}
    rank=obj.get('rank') if isinstance(obj.get('rank'),dict) else {}
    rid=str(obj.get('rankId') or rank.get('id') or rank.get('rank_id') or '')
    if rid in ('4','3','7'): return {'4':'slam','3':'1000','7':'finals'}[rid]
    if rid and rid!='2': return 'unknown'
    tier=str(obj.get('tier') or '')
    m=re.fullmatch(r'(?:ATP|WTA)\s*(250|500|1000)',tier.strip(),re.I)
    if m: return m.group(1)
    name=norm(label(row.get('tournament')))
    if name in {norm(x) for x in ('Australian Open','Roland Garros','French Open','Wimbledon','US Open')}: return 'slam'
    day=stamp.date()
    matches={level for start,end,level in index.get((tour,name),[]) if start-dt.timedelta(days=1)<=day<end+dt.timedelta(days=1)}
    if len(matches)==1: return matches.pop()
    return 'main' if rid=='2' else 'unknown'

def validate_preferences(data):
    if not isinstance(data,dict) or set(data)!=set(DEFAULT_PREFERENCES): raise ValueError('Invalid match preferences keys')
    players,levels,rounds,alarms=(data[k] for k in ('players','levels','rounds','reminders_minutes'))
    if not isinstance(players,list) or any(not isinstance(x,str) or not x.strip() for x in players): raise ValueError('Invalid players')
    if not isinstance(levels,list) or any(x not in LEVELS for x in levels): raise ValueError('Invalid levels')
    if not isinstance(rounds,list) or any(x not in ('semifinal','final','other') for x in rounds): raise ValueError('Invalid rounds')
    if not isinstance(alarms,list) or any(type(x) is not int or not 1<=x<=10080 for x in alarms) or len(alarms)>4: raise ValueError('Invalid reminders')
    return data

def read_preferences():
    path=Path('match-preferences.json')
    data=json.loads(path.read_text(encoding='utf-8')) if path.exists() else DEFAULT_PREFERENCES
    if not isinstance(data,dict) or not set(data)<=set(DEFAULT_PREFERENCES)|{'atp','wta'}:
        raise ValueError('Invalid match preferences keys')
    shared=validate_preferences({k:v for k,v in data.items() if k not in ('atp','wta')})
    return {**shared,**{tour:validate_preferences(data.get(tour,deepcopy(shared))) for tour in ('atp','wta')}}

def matches_filter(event,prefs,tour=None):
    # Match IDs are namespaced by source dataset. Never infer gender from names.
    if tour and not str(event.get('UID','')).startswith(tour+'-'):
        return False
    level=str(event.get('X-TENNIS-LEVEL','unknown'))
    round_name=str(event.get('X-TENNIS-ROUND','other'))
    names=json.loads(str(event.get('X-TENNIS-PLAYERS','[]')))
    return (not prefs['levels'] or level in prefs['levels']) and (not prefs['rounds'] or round_name in prefs['rounds']) and (not prefs['players'] or any(player_match(q,n) for q in prefs['players'] for n in names))

def alarm_event(event,minutes):
    result=deepcopy(event)
    for minute in sorted(set(minutes),reverse=True):
        alarm=Alarm()
        alarm.add('action','DISPLAY')
        alarm.add('trigger',dt.timedelta(minutes=-minute))
        alarm.add('description','网球比赛即将开始 / Tennis match starts soon')
        result.add_component(alarm)
    return result

def match_subscriptions(prefs):
    all_filters={'players':[],'levels':[],'rounds':[],'reminders_minutes':[]}
    selections={}
    for tour,display in ((None,''),('atp','ATP 男子 / Men · '),('wta','WTA 女子 / Women · ')):
        prefix='matches'+('-'+tour if tour else '')
        profiles=prefs.get(tour,prefs) if tour else prefs
        if tour:
            selections[prefix]=(display+'全部单场 / All Matches',all_filters,tour)
        selections[prefix+'-personal']=(display+'我的关注比赛 / My Matches',profiles,tour)
        selections[prefix+'-finals']=(display+'半决赛与决赛 / Semifinals & Finals',{**all_filters,'rounds':['semifinal','final'],'reminders_minutes':profiles['reminders_minutes']},tour)
        for level in ('slam','1000','500','250','finals','main'):
            selections[prefix+'-level-'+level]=(display+LEVELS[level],{**all_filters,'levels':[level]},tour)
    return selections

def publish_filtered_matches(cal,prefs):
    selections=match_subscriptions(prefs)
    for slug,(name,filters,tour) in selections.items():
        filtered=base(name)
        previous=previous_matches(slug)
        for event in cal.walk('VEVENT'):
            if not matches_filter(event,filters,tour): continue
            new=alarm_event(event,filters['reminders_minutes'])
            old=previous.get(str(new['UID']))
            if old is not None:
                # Alarm/filter changes should propagate without changing the match UID.
                seq=max(int(old.get('SEQUENCE',0)),int(new.get('SEQUENCE',0)))
                del new['SEQUENCE']; new.add('sequence',seq)
                new['DTSTAMP']=old['DTSTAMP']
                if new.to_ical()!=old.to_ical():
                    del new['SEQUENCE']; new.add('sequence',seq+1)
                    del new['DTSTAMP']; new.add('dtstamp',dt.datetime.now(dt.timezone.utc))
            filtered.add_component(new)
        Calendar.from_ical(filtered.to_ical())
        write(slug,filtered)
    path=OUT/'match-preferences.json'
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(prefs,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    tmp.replace(path)

def match_event(uid,stamp,title,old=None,now=None,metadata=None):
    now=now or dt.datetime.now(dt.timezone.utc)
    description='计划开赛时间；可能因前序比赛或天气变化。结束时间未确定。\nScheduled start; subject to change due to earlier matches or weather. End time is not confirmed.\n数据来源 / Source: Tennis API'
    metadata=metadata or {}
    if 'X-TENNIS-LEVEL' in metadata:
        description+='\n赛事级别 / Level: '+LEVELS[metadata['X-TENNIS-LEVEL']]
    if old is not None and old.decoded('DTSTART')==stamp and str(old.get('SUMMARY'))==title and str(old.get('DESCRIPTION'))==description and all(str(old.get(k,''))==v for k,v in metadata.items()):
        return deepcopy(old)
    event=Event()
    event.add('uid',uid)
    event.add('dtstamp',now)
    event.add('dtstart',stamp)
    event.add('sequence',int(old.get('SEQUENCE',0))+1 if old is not None else 0)
    event.add('summary',title)
    event.add('description',description)
    for k,v in metadata.items(): event.add(k,v)
    return event

def previous_matches(slug='matches'):
    path=OUT/(slug+'.ics')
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
    prefs=read_preferences() if publish else None
    levels=annual_levels()
    cal=base('网球单场比赛 / Tennis Matches')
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
            metadata={'X-TENNIS-LEVEL':match_level(row,tour,stamp,levels),'X-TENNIS-ROUND':round_code(row),'X-TENNIS-PLAYERS':json.dumps([label(row.get('player1')),label(row.get('player2'))],ensure_ascii=False)}
            cal.add_component(match_event(uid,stamp,title,old.get(uid),now,metadata))
        print(f'{tour.upper()} API OK: rows={total}, scheduled={scheduled}, time_tba={unscheduled}')
    # This serializes the calendar even in validation mode, without publishing or logging match data.
    Calendar.from_ical(cal.to_ical())
    if publish:
        if total_rows==0 and old and any(isinstance(e.decoded('DTSTART'),dt.datetime) and e.decoded('DTSTART')>=now for e in old.values()):
            print('Empty upstream snapshot with future matches present; existing calendar retained')
            for event in old.values(): cal.add_component(event)
            publish_filtered_matches(cal,prefs)
            return
        # Retain recently started entries for review; never invent results.
        for uid,event in old.items():
            if uid not in seen:
                stamp=event.decoded('DTSTART')
                if isinstance(stamp,dt.datetime) and now-dt.timedelta(days=7)<=stamp<now:
                    cal.add_component(event)
        write('matches',cal)
        publish_filtered_matches(cal,prefs)
        print(f'Match calendar written: {len(seen)} scheduled events plus recent entries')
    else:
        print(f'Validation only: {len(seen)} timed events; match data not published')

if __name__=='__main__':
    import sys
    if '--matches-only' in sys.argv: update_matches()
    elif '--tournaments-only' in sys.argv: update_tournaments()
    else: update_tournaments(); update_matches()
