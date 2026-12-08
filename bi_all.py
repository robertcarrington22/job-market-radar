"""Built In NYC + Built In remote: all entry/junior postings for target families (any posting date), with detail pages."""
import re, json, html, sys
from concurrent.futures import ThreadPoolExecutor
from bics_lib import cards, get
from roles_lib import family

Q = ['sales+development', 'business+development', 'sdr', 'bdr', 'account+executive', 'sales+associate', 'customer+success', 'customer+experience',
     'client+success', 'account+associate', 'implementation', 'onboarding', 'deployment', 'solutions', 'operations+associate', 'business+operations',
     'strategy+operations', 'founders+associate', 'chief+of+staff', 'growth', 'go+to+market', 'partnerships', 'business+analyst', 'data+analyst',
     'strategy+analyst', 'operations+analyst', 'customer+support', 'new+grad', 'data+scientist', 'analytics', 'solutions+engineer', 'implementation+analyst']
urls = []
for host in ['https://www.builtinnyc.com/jobs', 'https://builtin.com/jobs/remote']:
    for q in Q:
        for lv in ['entry-level', 'junior']:
            for p in range(1, 6):
                urls.append(f'{host}/{lv}?search={q}&page={p}')
with ThreadPoolExecutor(12) as ex:
    res = list(ex.map(cards, urls))
seen, keep = set(), []
for u, r in zip(urls, res):
    for j in r:
        if j['url'] in seen:
            continue
        seen.add(j['url'])
        j['remote_q'] = '/remote' in u
        if family(j['title']):
            keep.append(j)
print('built in cards', len(seen), 'target-family', len(keep), file=sys.stderr)


def detail(j):
    t = get(j['url'])
    m = re.search(r'"hiringOrganization":\{[^}]*?"name":"([^"]+)"', t)
    j['co'] = html.unescape(m[1]) if m else j.get('co', '')
    j['loc'] = ', '.join(sorted(set(re.findall(r'"addressLocality":"([^"]+)"', t)))) or ('Remote' if 'Hiring Remotely' in t else '')
    m = re.search(r'"description":"(.*?)","', t, re.S)
    j['desc'] = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', m[1].replace('\\u003C', '<').replace('\\u003E', '>')))) if m else ''
    m = re.search(r'"datePosted":"([^"]+)"', t)
    j['date'] = m[1][:10] if m else ''
    e = re.search(r'([\d,]+) Employees', t)
    j['emp'] = e[1] if e else ''
    j['src'] = 'builtin'
    return j


with ThreadPoolExecutor(12) as ex:
    keep = list(ex.map(detail, keep))
json.dump(keep, open('bi_raw.json', 'w', encoding='utf-8'))
print('done', len(keep), file=sys.stderr)
