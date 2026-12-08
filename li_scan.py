"""LinkedIn guest-API sweep: past month, internship/entry/associate levels, NYC + remote US."""
import re, json, html, sys, time, random, subprocess, urllib.parse
from concurrent.futures import ThreadPoolExecutor
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36"


def get(u, tries=6):
    for i in range(tries):
        r = subprocess.run(['curl', '-s', '-A', UA, '--max-time', '25', '-w', '\n%{http_code}', u], capture_output=True).stdout.decode('utf-8', 'replace')
        body, _, code = r.rpartition('\n')
        if code == '200':
            return body
        if code in ('404', '400'):
            return ''
        time.sleep(4 * (i + 1) + random.random() * 4)
    return None


KW = ['sales development representative', 'business development representative', 'SDR', 'BDR', 'account development representative',
      'associate account executive', 'inside sales representative', 'sales associate',
      'customer success associate', 'customer success specialist', 'customer success', 'client success associate',
      'customer experience associate', 'account associate', 'account coordinator', 'client services associate',
      'implementation specialist', 'implementation associate', 'onboarding specialist', 'deployment strategist',
      'forward deployed', 'solutions associate', 'solutions consultant', 'engagement associate',
      'founders associate', 'chief of staff', 'operations associate', 'business operations associate',
      'strategy and operations associate', 'revenue operations associate', 'program associate',
      'growth associate', 'go to market associate', 'partnerships associate', 'marketing associate',
      'business analyst', 'data analyst', 'strategy analyst', 'operations analyst', 'new grad', 'rotational program',
      'junior data analyst', 'associate data analyst', 'junior data scientist', 'associate data scientist', 'analytics associate', 'reporting analyst',
      'associate solutions engineer', 'implementation analyst', 'solutions analyst', 'customer success manager', 'analyst I']
LOCS = [('New York, New York, United States', ''), ('United States', '&f_WT=2')]


import os, hashlib
os.makedirs('li_q', exist_ok=True)

def search(args):
    kw, (loc, extra) = args
    fn = 'li_q/' + hashlib.md5((kw + loc).encode()).hexdigest() + '.json'
    if os.path.exists(fn):
        return json.load(open(fn, encoding='utf-8'))
    out = []
    for start in range(0, 300, 10):
        u = ('https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords=' + urllib.parse.quote(kw) +
             '&location=' + urllib.parse.quote(loc) + '&f_E=1%2C2%2C3&f_TPR=r2592000' + extra + f'&start={start}')
        t = get(u)
        if t is None:
            print(f'THROTTLED {kw} at {start}', file=sys.stderr, flush=True)
            return out
        if not t:
            break
        cards = t.split('<li>')[1:]
        if not cards:
            break
        for c in cards:
            def g(p):
                m = re.search(p, c, re.S)
                return html.unescape(m[1]).strip() if m else ''
            jid = g(r'jobPosting:(\d+)')
            if not jid:
                continue
            out.append({'id': jid, 'title': g(r'base-search-card__title">\s*(.*?)\s*</h3>'),
                        'co': g(r'base-search-card__subtitle">.*?>\s*([^<]+?)\s*</a>') or g(r'base-search-card__subtitle">\s*([^<]+?)\s*<'),
                        'loc': g(r'job-search-card__location">\s*([^<]+?)\s*<'), 'date': g(r'datetime="([^"]+)"'),
                        'kw': kw, 'remote_q': bool(extra)})
        time.sleep(0.8 + random.random() * 0.8)
        if len(cards) < 10:
            break
    print(f'{kw} | {loc[:14]} -> {len(out)}', file=sys.stderr, flush=True)
    json.dump(out, open(fn, 'w', encoding='utf-8'))
    return out


jobs = {}
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(search, [(k, l) for k in KW for l in LOCS]):
        for j in r:
            jobs.setdefault(j['id'], j)
print('unique', len(jobs), file=sys.stderr)
json.dump(list(jobs.values()), open('li_raw.json', 'w', encoding='utf-8'))
