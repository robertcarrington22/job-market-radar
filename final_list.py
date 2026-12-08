import os
import json, re, csv, collections, sys
R = os.environ.get('RADAR_OUT', 'out/'); os.makedirs(R, exist_ok=True)
rows = json.load(open(R + 'roles.json', encoding='utf-8'))['rows']
DET = {j['id']: j for j in json.load(open('li_det.json', encoding='utf-8'))}
MLM_T = r'(?i)^(entry[- ]level |junior )?(client relations|marketing|sales (&|and) marketing|brand|promotions?|events?|customer service|business) (associate|representative|coordinator)|training provided|=\)|fun and outgoing'
def remote_ok(r):
    if r['where'] != 'Remote US': return True
    if re.search(r'(?i)on-?site|in-office|hybrid', r['title'] + ' ' + r['location']): return False
    if r['source'] != 'LinkedIn': return True
    if re.fullmatch(r'(?i)\s*(remote|united states|)\s*', r['location']): return True
    d = (DET.get(r['url'].rsplit('/', 1)[-1]) or {}).get('desc', '')
    if re.search(r'(?i)(on-?site|in[- ]office|in[- ]person|hybrid)', d) and not re.search(r'(?i)fully remote|100% remote|remote[- ]first|work from (home|anywhere)', d): return False
    return bool(re.search(r'(?i)remote|work from home|wfh', d))
GROUP = {'Deployment/Solutions': 'Solutions / Implementation / CS', 'Implementation/Onboarding': 'Solutions / Implementation / CS',
         'Customer Success': 'Solutions / Implementation / CS', 'SDR/BDR': 'SDR / BDR', 'Growth/GTM': 'Growth / GTM',
         'Analyst': 'Analyst / Ops', "Founder's Assoc / Ops": 'Analyst / Ops', 'Data': 'Data'}
BAD_T = r'(?i)strategic|enterprise|technical account manager|\b(ii|iii|2|3)\b|senior|team lead|\bmgr\b'
BAD_C = r'(?i)staffing|recruit|talent|cydcor|vector marketing|primerica|aflac|northwestern mutual|new york life|mass ?mutual|edward jones|first command|\bwfg\b|world financial|globe life|american income|kforce|robert half|insight global|teksystems|randstad|adecco|aerotek|hire|jobs?\b|careers?\b|confidential'
def apps(a):
    if a == '<25': return 10
    if a == '200+': return 250
    try: return int(a)
    except: return None
def score(r):
    s = 0
    y = r['years_asked']
    if y.startswith('New grad') or y.startswith('0'): s += 3
    a = apps(r['applicants'])
    if a is not None: s += 2 if a < 25 else 1 if a < 75 else -1 if a < 200 else -3
    d = r['age_days'] or 0
    s += 2 if d <= 7 else 1 if d <= 14 else 0
    if r['comp']: s += 1
    if r['source'] != 'LinkedIn': s += 1
    return s
keep, drop = [], collections.Counter()
seen = set()
for r in rows:
    if r['tier'] != 'Fit': drop['not fit'] += 1; continue
    if (r['age_days'] or 0) > 45: drop['older than 45d'] += 1; continue
    if re.match(r'(1|2|3|4)\+', r['years_asked']): drop['asks years'] += 1; continue
    if re.search(BAD_T, r['title']): drop['senior/enterprise title'] += 1; continue
    if re.search(BAD_C, r['company']): drop['staffing/insurance/MLM'] += 1; continue
    if not remote_ok(r): drop['not really remote'] += 1; continue
    if r['source'] == 'LinkedIn' and re.search(MLM_T, r['title']): drop['MLM-style title'] += 1; continue
    if r['in_tracker'] == 'This role': drop['already in tracker'] += 1; continue
    k = (r['company'].lower().strip(), re.sub(r'\W+', ' ', r['title'].lower()).strip(), r['where'])
    if k in seen: drop['dup'] += 1; continue
    seen.add(k)
    r['group'] = GROUP[r['family']]; r['score'] = score(r); keep.append(r)
print(len(keep), dict(drop), file=sys.stderr)
print(collections.Counter((r['group'], r['where']) for r in keep), file=sys.stderr)
keep.sort(key=lambda r: (-r['score'], r['age_days'] or 0))
json.dump(keep, open('final_keep.json', 'w', encoding='utf-8'), ensure_ascii=False)
