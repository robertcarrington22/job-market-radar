"""Merge LinkedIn, Ashby, Greenhouse/Lever, Built In, YC into one graded role list + pipeline export."""
import re, json, csv, os, sys, hashlib, datetime, html
from roles_lib import family, years, newgrad, tier, SENIOR, NYC

TODAY = datetime.date(2026, 12, 8)
OUT = os.environ.get('RADAR_OUT', 'out/'); os.makedirs(OUT, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

STAFFING = (r'(?i)ny eventss|atlantis management|tech sales house|open talent|summit solutions|gsp campaigns|bloomingdale|bob.s discount|raymour|sbh fashion|platinum coastal|goosehead|market value southwest|task buddie|selby jennings|talentoma|ascendo|luxuriate|vayga|cydcor|smart circle|appreciate group|insurance (partners|agency|group)|primerica|world financial group|new york life|northwestern mutual|mass ?mutual|aflac|state farm|allstate|farmers insurance|bankers life|globe life|american income life|lumen talent|harnham|lhh|kelly services|adecco|manpower|beacon hill|vaco|creative circle|cybercoders|dice|jobs via|hiring cafe|lensa|jobright|turing|crossover|mercor|outlier|dataannotation|jobot|robert half|insight global|actalent|teksystems|aerotek|randstad|\bhays\b|kforce|motion recruitment|phaxis|atrium|hirewell|'
            r'lensa|jobright|dice\b|cybercoders|vector marketing|cutco|primerica|northwestern mutual|new york life|mass ?mutual|aflac|'
            r'staffing|recruiting|talent solutions|careers? group|search partners|consulting group llc|apex systems|beacon hill|'
            r'adecco|manpower|kelly services|express employment|the judge group|harnham|diverse lynx|synergis|vaco|lhh\b|clickjobs|'
            r'jobs via|hiring cafe|talentify|jooble|ziprecruiter|glassdoor|indeed|wellfound|remotehunter|crossing hurdles|mercor|outlier|'
            r'dataannotation|handshake ai|alignerr|turing\b|toptal|braintrust|scale ai.*contract|haystack|bandana|swooped|jobgether|'
            r'getro|jack & jill|jack and jill|pinpoint|launch potato|hire overseas|sales ?talent|peak sales|bluesky marketing')
RETAIL = (r'(?i)\bPT\b|#\s?\d|\bS\d{4,}\b|\bstore\b|dollar general|chico|aeropostale|white house black market|\bsoma\b|nordstrom|macy|sephora|ulta|'
          r'old navy|\bgap\b|banana republic|best buy|t-mobile|verizon|at&t|walmart|target corp|home depot|lowe|cvs|walgreens|kohl|'
          r'lululemon|nike|adidas|foot locker|apple retail|tiffany|coach|kate spade|michael kors|j\.crew|madewell|\bh&m\b|zara|uniqlo|'
          r'mattress firm|sleep number|ashley furniture|rooms to go|car(max|vana)|autonation|sales associate - [A-Z][a-z]+$')
NONUS =r'(?i)\b(uk|united kingdom|london|canada|toronto|vancouver|montreal|india|bangalore|bengaluru|europe|emea|apac|germany|berlin|france|paris|ireland|dublin|spain|madrid|barcelona|netherlands|amsterdam|australia|sydney|singapore|mexico|brazil|latam|philippines|poland|portugal|lisbon|israel|tel aviv|japan|tokyo|dubai|uae|switzerland|zurich|sweden|stockholm|denmark|copenhagen|argentina|colombia|nigeria|kenya|south africa)\b'


def where2(loc, remote=False):
    loc = loc or ''
    if re.search(NYC, loc):
        return 'NYC'
    us = re.search(r'(?i)united states|\busa?\b|\bu\.s\.|north america|americas|anywhere', loc)
    if (remote or re.search(r'(?i)remote', loc)) and (us or not re.search(NONUS, loc)) and not re.search(r'(?i),\s*[A-Z]{2}\b(?!.*remote)', loc if not remote else ''):
        if re.search(NONUS, loc) and not us:
            return 'Other'
        return 'Remote US'
    if re.fullmatch(r'(?i)\s*(united states|us|usa)\s*', loc):
        return 'Remote US'
    return 'Other'


def norm_co(s):
    s = (s or '').lower()
    s = re.sub(r'\(.*?\)', '', s)
    s = re.sub(r'\b(inc|llc|corp|corporation|co|ltd|technologies|technology|labs|hq|the|ai|app|health|group|holdings)\b', '', s)
    return re.sub(r'[^a-z0-9]', '', s)


def norm_title(s):
    s = (s or '').lower()
    s = re.sub(r'\(.*?\)|\[.*?\]', '', s)
    s = re.sub(r'\b(new york|nyc|ny|remote|hybrid|on-?site|united states|us|east|west)\b', '', s)
    s = s.split(' - ')[0].split(' | ')[0].split(',')[0]
    return re.sub(r'[^a-z0-9]', '', s)


def pretty(slug):
    import urllib.parse
    s = urllib.parse.unquote(slug or '')
    s = re.sub(r'(?i)(\.com|\.io|\.ai|-ai|\.co|hq|-?inc|-?platform-?inc| platform inc)$', '', s.strip())
    s = re.sub(r'(?i)[-_.]?(com|io|hq)$', '', s) if re.search(r'(?i)[-_.](com|io)$', s) else s
    s = re.sub(r'[-_.]+', ' ', s).strip()
    return ' '.join(w[:1].upper() + w[1:] for w in s.split()) or slug


def age(d):
    try:
        return (TODAY - datetime.date.fromisoformat(d[:10])).days
    except Exception:
        return None


def yc_age(s):
    s = (s or '').lower()
    n = re.search(r'(\d+)', s)
    n = int(n[1]) if n else 1
    if 'hour' in s or 'minute' in s:
        return 0
    if 'day' in s:
        return n
    if 'month' in s:
        return 30 * n
    if 'year' in s:
        return 365 * n
    return None


rows = []


def add(src, co, title, loc, wh, date_age, desc, url, comp='', applicants='', extra_years=None, size='', ng_override=None):
    fam = family(title)
    if not fam or re.search(SENIOR, title) or wh == 'Other' or re.search(NONUS, title) or re.search(r'(?i)\b(amer|emea|apac|anz|dach|nordics|benelux)\b', title):
        return
    if re.search(STAFFING, co or '') or re.search(RETAIL, (co or '') + ' | ' + title):
        return
    ys = extra_years if extra_years is not None else years(desc)
    ng = ng_override if ng_override is not None else newgrad(desc)
    t = tier(ys, ng, title)
    cm = re.search(r'\$?(\d{2,3})(?:[.,]\d)?K', comp or '')
    if cm and int(cm[1]) >= 150 and not ng and t != 'Out':
        t = 'Out'
    if ys:
        ask = f'{min(ys)}+ yrs' if min(ys) > 0 else '0 yrs ok'
    else:
        ask = 'None stated'
    if ng and t != 'Out':
        ask = ('New grad ok' if not ys or min(ys) <= 1 else ask + ' (new grad ok)')
    rows.append({'company': (co or '').strip(), 'title': title.strip(), 'family': fam, 'tier': t, 'where': wh, 'location': (loc or '')[:80],
                 'age_days': date_age, 'source': src, 'years_asked': ask, 'comp': (comp or '').replace('\u2013', '-').replace('\u2014', '-')[:40],
                 'applicants': applicants, 'size': size, 'url': url})


# LinkedIn
if os.path.exists('li_det.json'):
    for j in json.load(open('li_det.json', encoding='utf-8')):
        if j.get('closed') or j.get('desc') is None:
            continue
        if re.search(r'(?i)mid-senior|director|executive', j.get('seniority', '')):
            continue
        if re.search(r'(?i)part-time|contract|temporary|internship|volunteer', j.get('etype', '')):
            continue
        app = j.get('applicants', '')
        app = re.sub(r'(?i)be among the first (\d+) applicants', r'<\1', app)
        app = re.sub(r'(?i)over (\d+) applicants', r'\1+', app)
        app = re.sub(r'(?i)\s*applicants?', '', app)
        add('LinkedIn', j['co'], j['title'], j['loc'], where2(j['loc'], j.get('remote_q')), age(j.get('date', '')), j['desc'],
            f"https://www.linkedin.com/jobs/view/{j['id']}", j.get('comp', ''), app)

# Ashby (resolve boards whose slug is a UUID via the posting page title)
ASHBY_NAMES = json.load(open('ashby_names.json', encoding='utf-8')) if os.path.exists('ashby_names.json') else {}
_AJ = json.load(open('ashby.json', encoding='utf-8'))
_need = sorted({j['org'] for j in _AJ if re.fullmatch(r'[0-9a-f]{8}-[0-9a-f-]{20,}', j['org']) and j['org'] not in ASHBY_NAMES})
if _need:
    from bics_lib import get as _get
    for o in _need:
        u = next(j['url'] for j in _AJ if j['org'] == o)
        m = re.search(r'<title>(.*?)</title>', _get(u), re.S)
        nm = html.unescape(m[1]).strip() if m else ''
        nm = re.split(r'\s+@\s+|\s+at\s+', nm)[-1].strip() if ('@' in nm or ' at ' in nm) else ''
        ASHBY_NAMES[o] = nm
    json.dump(ASHBY_NAMES, open('ashby_names.json', 'w', encoding='utf-8'))
for j in _AJ:
    loc = '; '.join(x for x in j['locs'] if x)
    a = j['addr'] or ''
    wh = where2(loc + ' ' + ('Remote' if j.get('remote') else ''), bool(j.get('remote')) and not re.search(NONUS, loc))
    if wh == 'Other' and re.search(r'New York', a):
        wh = 'NYC'
    if (j.get('type') or '') not in ('FullTime', ''):
        continue
    name = pretty(j['org'])
    if re.fullmatch(r'[0-9a-f]{8}-[0-9a-f-]{20,}', j['org']):
        name = ASHBY_NAMES.get(j['org']) or 'Unnamed company (Ashby)'
    add('Ashby', name, j['title'] or '', loc, wh, age(j.get('pub') or ''), j['desc'], j['url'], j.get('comp') or '')

# Greenhouse / Lever
for j in json.load(open('gh_raw.json', encoding='utf-8')):
    remote = bool(re.search(r'(?i)remote', j['loc'] + ' ' + j.get('wp', '')))
    co = j['co'] if j['src'] == 'greenhouse' and j['co'] != j['org'] else pretty(j['org'])
    add('Greenhouse' if j['src'] == 'greenhouse' else 'Lever', co, j['title'], j['loc'], where2(j['loc'], remote and not re.search(NONUS, j['loc'])),
        age(j.get('date', '')), j['desc'], j['url'], j.get('comp', ''))

# Built In
for j in json.load(open('bi_raw.json', encoding='utf-8')):
    loc = j.get('loc') or ''
    wh = where2(loc, j.get('remote_q') or 'Remote' in (j.get('where') or ''))
    if wh == 'Other' and not loc and 'builtinnyc' in j['url']:
        wh = 'NYC'
    add('Built In', j.get('co', ''), j['title'], loc, wh, age(j.get('date', '')) if j.get('date') else None, j.get('desc', ''), j['url'],
        j.get('salary', ''), size=j.get('emp', ''))

# YC (Work at a Startup)
YC = {}
for f in ('yc_ny_jobs.json', 'yc_ny_jobs_prev.json'):
    if os.path.exists(f):
        for j in json.load(open(f, encoding='utf-8')):
            YC.setdefault(j.get('url') or j.get('id'), j)
for j in [x for x in YC.values() if x.get('title') and x.get('url')]:
    me = j.get('minExperience') or ''
    if 'new grad' in me.lower() or me.lower().startswith('any'):
        ys, ng = [0], True
    else:
        m = re.search(r'(\d+)', me)
        ys, ng = ([int(m[1])] if m else []), False
    loc = j.get('location') or ''
    add('YC', j.get('_co') or j.get('companyName', ''), j['title'], loc, where2(loc, 'remote' in loc.lower() and not re.search(NONUS, loc)),
        yc_age(j.get('createdAt')), '', 'https://www.ycombinator.com' + j['url'], j.get('salaryRange') or '', extra_years=ys, size=str(j.get('_size') or ''), ng_override=ng)

# Dedupe: same company + title + where. Prefer direct ATS links.
PREF = {'Ashby': 0, 'Greenhouse': 0, 'Lever': 0, 'YC': 1, 'Built In': 2, 'LinkedIn': 3}
TRANK = {'Fit': 0, 'Stretch': 1, 'Out': 2}
groups = {}
for r in rows:
    k = (norm_co(r['company']), norm_title(r['title']), r['where'])
    groups.setdefault(k, []).append(r)
final = []
for k, g in groups.items():
    g.sort(key=lambda r: (PREF[r['source']], TRANK[r['tier']]))
    best = dict(g[0])
    srcs = sorted(set(x['source'] for x in g), key=lambda s: PREF[s])
    best['found_on'] = ', '.join(srcs)
    # most conservative tier across copies (a stated years ask anywhere wins)
    best['tier'] = max((x['tier'] for x in g), key=lambda t: TRANK[t])
    if best['tier'] != g[0]['tier']:
        best['years_asked'] = next(x['years_asked'] for x in g if x['tier'] == best['tier'])
    ages = [x['age_days'] for x in g if x['age_days'] is not None]
    best['age_days'] = min(ages) if ages else None
    best['applicants'] = next((x['applicants'] for x in g if x['applicants']), '')
    best['comp'] = next((x['comp'] for x in g if x['comp']), '')
    li = next((x['company'] for x in g if x['source'] == 'LinkedIn'), None)
    if li and best['source'] in ('Ashby', 'Lever'):
        best['company'] = li
    final.append(best)

# Tracker match
_TP = os.environ.get('RADAR_TRACKER', '')
T = list(csv.DictReader(open(_TP, encoding='utf-8'))) if _TP and os.path.exists(_TP) else []
tk = {}
for t in T:
    tk.setdefault(norm_co(t['company']), []).append(t)
for r in final:
    hits = tk.get(norm_co(r['company']), [])
    nt = norm_title(r['title'])
    same = [t for t in hits if norm_title(t['role'])[:12] == nt[:12] or nt[:12] in norm_title(t['role'])]
    r['in_tracker'] = 'This role' if same else ('Company' if hits else '')
    r['new'] = 'Yes' if (r['age_days'] is not None and r['age_days'] <= 1) else ''

FORD = {'SDR/BDR': 0, 'Customer Success': 1, 'Deployment/Solutions': 2, 'Implementation/Onboarding': 3, "Founder's Assoc / Ops": 4, 'Growth/GTM': 5, 'Data': 6, 'Analyst': 7}
final.sort(key=lambda r: (TRANK[r['tier']], 0 if r['where'] == 'NYC' else 1, r['age_days'] if r['age_days'] is not None else 99, FORD[r['family']]))
for i, r in enumerate(final):
    r['key'] = hashlib.md5((r['url']).encode()).hexdigest()[:10]

cols = ['key', 'company', 'title', 'family', 'tier', 'where', 'location', 'age_days', 'new', 'years_asked', 'comp', 'applicants', 'size', 'source', 'found_on', 'in_tracker', 'url']
json.dump({'rows': [{c: r.get(c, '') for c in cols} for r in final if r['tier'] != 'Out'],
           'meta': [{'label': 'Scanned', 'value': '2026-12-08'},
                    {'label': 'Sources', 'value': 'LinkedIn public job search (past 30 days, entry/associate levels, NYC + remote US); Ashby, Greenhouse and Lever boards; Built In NYC and remote; YC Work at a Startup'},
                    {'label': 'Graded by', 'value': 'Years of experience stated in each description: none or 0 = Fit, 1 = Stretch, 2+ = left out. Senior titles, staffing agencies, contract and non-US roles left out.'}]},
          open(OUT + 'roles.json', 'w', encoding='utf-8'), ensure_ascii=False)

from collections import Counter
print('raw rows', len(rows), '| deduped', len(final), file=sys.stderr)
print(Counter(r['tier'] for r in final), file=sys.stderr)
print(Counter((r['tier'], r['family']) for r in final if r['tier'] != 'Out').most_common(), file=sys.stderr)
print(Counter(r['source'] for r in final if r['tier'] != 'Out'), file=sys.stderr)
print(Counter(r['where'] for r in final if r['tier'] != 'Out'), file=sys.stderr)
out_n = Counter(r['family'] for r in final if r['tier'] == 'Out')
json.dump([{'family': f, 'out_2plus_years': n} for f, n in out_n.items()], open(OUT + 'excluded.json', 'w', encoding='utf-8'))


# Pipeline export
def stage(s):
    s = s.lower()
    if re.search(r'closed|skipped|filled|rejected|declined|no longer', s):
        return 'Closed'
    if re.search(r'screen|round|superday|onsite|intro call|technical|advanced|role play|interview|take-home', s):
        return 'Interviewing'
    if re.search(r'^applied|applied \d|resume sent|applying', s):
        return 'Applied'
    if re.search(r'tailored|ready|cover letter|work sample|answer|drafts|refreshed|written', s):
        return 'Ready to apply'
    if 'shortlist' in s:
        return 'Shortlisted'
    return 'Other'


P = []
for t in T:
    st = stage(t['stage'])
    nd = t['next_date'][:10]
    m = re.search(r'(\d{1,2})-(\d{2})', t['stage'])
    P.append({'company': re.sub(r'\s*\(YC.*', '', t['company']).strip(), 'role': t['role'], 'stage_group': st, 'stage': t['stage'][:120],
              'applied': t['applied'], 'next_action': t['next_action'][:120], 'next_date': nd,
              'days_to_next': (datetime.date.fromisoformat(nd) - TODAY).days if re.fullmatch(r'\d{4}-\d{2}-\d{2}', nd) else ''})
if P:  # only when RADAR_TRACKER points at a tracker.csv
    with open(OUT + 'pipeline.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(P[0].keys()))
        w.writeheader()
        w.writerows(P)
print(Counter(p['stage_group'] for p in P), file=sys.stderr)
