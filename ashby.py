import re, json, subprocess, sys, glob, time
from concurrent.futures import ThreadPoolExecutor
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36"

def get(u):
    return subprocess.run(['curl', '-s', '-L', '-A', UA, '--max-time', '30', u], capture_output=True).stdout.decode('utf-8', 'replace')

slugs = set()
for f in glob.glob('*.json') + glob.glob('*.html'):
    try:
        t = open(f, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    for s in re.findall(r'jobs\.ashbyhq\.com/([A-Za-z0-9._%-]+)', t):
        slugs.add(s.strip('.').lower())
extra = [l.strip().lower() for l in open('ashby_extra.txt', encoding='utf-8')] if __import__('os').path.exists('ashby_extra.txt') else []
slugs |= set(x for x in extra if x)
slugs.discard('api')
print('ashby orgs', len(slugs), file=sys.stderr)

def board(s):
    t = get(f'https://api.ashbyhq.com/posting-api/job-board/{s}?includeCompensation=true')
    try:
        d = json.loads(t)
    except Exception:
        return []
    out = []
    for j in d.get('jobs', []):
        locs = [j.get('location') or ''] + [x.get('location', '') for x in (j.get('secondaryLocations') or [])]
        addr = json.dumps(j.get('address') or {})
        out.append({'org': s, 'title': j.get('title'), 'locs': locs, 'addr': addr, 'remote': j.get('isRemote'),
                    'wp': j.get('workplaceType'), 'dept': j.get('department'), 'team': j.get('team'),
                    'type': j.get('employmentType'), 'pub': j.get('publishedAt'), 'url': j.get('jobUrl'),
                    'comp': (j.get('compensation') or {}).get('compensationTierSummary'),
                    'desc': (j.get('descriptionPlain') or '')[:20000]})
    return out

with ThreadPoolExecutor(16) as ex:
    res = list(ex.map(board, sorted(slugs)))
J = [j for r in res for j in r]
print('ashby jobs', len(J), file=sys.stderr)
json.dump(J, open('ashby.json', 'w', encoding='utf-8'))
