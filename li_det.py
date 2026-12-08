"""Fetch LinkedIn job details for title-matched, location-matched jobs."""
import re, json, html, sys, time, random, subprocess, os
from concurrent.futures import ThreadPoolExecutor
from roles_lib import family, SENIOR, where
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36"


def get(u, tries=6):
    for i in range(tries):
        r = subprocess.run(['curl', '-s', '-A', UA, '--max-time', '25', '-w', '\n%{http_code}', u], capture_output=True).stdout.decode('utf-8', 'replace')
        body, _, code = r.rpartition('\n')
        if code == '200':
            return body
        if code in ('404', '400', '410'):
            return ''
        time.sleep(4 * (i + 1) + random.random() * 4)
    return None


raw = json.load(open('li_raw.json', encoding='utf-8'))
cache = {}
if os.path.exists('li_det.json'):
    cache = {j['id']: j for j in json.load(open('li_det.json', encoding='utf-8')) if j.get('desc') is not None}
todo = [j for j in raw if family(j['title']) and not re.search(SENIOR, j['title']) and where(j['loc'], j['remote_q']) != 'Other']
print('to detail', len(todo), 'cached', sum(1 for j in todo if j['id'] in cache), file=sys.stderr, flush=True)
n = [0]


def det(j):
    if j['id'] in cache:
        return cache[j['id']]
    t = get(f"https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{j['id']}")
    n[0] += 1
    if n[0] % 100 == 0:
        print('detailed', n[0], file=sys.stderr, flush=True)
    time.sleep(0.4 + random.random() * 0.6)
    if t is None:
        j['desc'] = None
        return j
    crit = dict((a.strip(), b.strip()) for a, b in re.findall(r'description__job-criteria-subheader">\s*([^<]+?)\s*</h3>\s*<span[^>]*>\s*([^<]+?)\s*<', t))
    j['seniority'] = crit.get('Seniority level', '')
    j['etype'] = crit.get('Employment type', '')
    j['industry'] = crit.get('Industries', '')
    m = re.search(r'num-applicants__caption[^>]*>\s*([^<]+?)\s*<', t) or re.search(r'(Over \d+ applicants|Be among the first \d+ applicants|\d+ applicants)', t)
    j['applicants'] = m[1].strip() if m else ''
    j['closed'] = 'No longer accepting applications' in t
    m = re.search(r'compensation__salary">\s*([^<]+?)\s*<', t)
    j['comp'] = html.unescape(m[1]).strip() if m else ''
    m = re.search(r'show-more-less-html__markup[^>]*>(.*?)</div>', t, re.S)
    d = m[1] if m else ''
    d = re.sub(r'<\s*(li|br|p)[^>]*>', '. ', d)
    j['desc'] = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', d))).strip()[:15000]
    m = re.search(r'topcard__org-name-link[^>]*href="([^"?]+)', t)
    j['co_url'] = m[1] if m else ''
    return j


with ThreadPoolExecutor(5) as ex:
    out = list(ex.map(det, todo))
json.dump(out, open('li_det.json', 'w', encoding='utf-8'))
print('done', len(out), 'failed', sum(1 for j in out if j.get('desc') is None), file=sys.stderr)
