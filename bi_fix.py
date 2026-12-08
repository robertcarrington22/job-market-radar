"""Re-fetch Built In detail pages that came back empty, slowly, with retries."""
import re, json, html, sys, time, random
from concurrent.futures import ThreadPoolExecutor
from bics_lib import get

d = json.load(open('bi_raw.json', encoding='utf-8'))


def detail(j):
    if j.get('desc'):
        return j
    for i in range(5):
        t = get(j['url'])
        if '"datePosted"' in t:
            break
        time.sleep(3 * (i + 1) + random.random() * 3)
    else:
        return j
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
    time.sleep(0.3 + random.random() * 0.5)
    return j


with ThreadPoolExecutor(4) as ex:
    d = list(ex.map(detail, d))
json.dump(d, open('bi_raw.json', 'w', encoding='utf-8'))
print('with desc', sum(1 for j in d if j.get('desc')), 'of', len(d), file=sys.stderr)
