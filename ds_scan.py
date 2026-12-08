import json, re, datetime, sys
from roles_lib import years, newgrad, NYC
sys.path.insert(0,'.')
from all_roles_preview import where2, pretty, STAFFING, NONUS
TODAY=datetime.date(2026,12,8)
T=r'(?i)data scien|data analy|analytics|\banalyst\b|insights|ai operations|ai ops|ai deploy|applied ai|deployment|forward deployed|solutions (engineer|analyst|associate|consultant)|implementation|machine learning|\bml\b|evaluat|\bevals?\b|prompt|ai specialist|ai associate|research associate|quantitative|decision scien|business intelligence|\bbi\b|automation|ai strategist|data (associate|specialist|operations)|model'
BAD=r'(?i)\bsenior\b|\bsr\.?\b|\blead\b|director|head of|\bvp\b|principal|\bstaff\b|\bii\b|\biii\b|\biv\b|\b[2-5]\b|manager|intern|co-?op|contract|part[- ]time|temporary|recruit|legal|counsel|nurse|clinical|accounting|tax|payroll|security analyst|soc analyst|cyber|credit analyst|underwrit|investment banking|equity research|financial analyst|fp&a|software engineer|backend|frontend|full.?stack|infrastructure|devops|sre\b|phd|post.?doc|researcher|research scientist|professor|teacher|tutor|annotator|freelance|ai trainer|writing|writer|expert|bilingual|spanish|french|german'
def age(d):
    try: return (TODAY-datetime.date.fromisoformat(d[:10])).days
    except Exception: return None
rows=[]
def add(src,co,title,loc,wh,a,desc,url,comp=''):
    if not re.search(T,title or '') or re.search(BAD,title or '') or wh=='Other': return
    if re.search(STAFFING,co or ''): return
    ys=years(desc); ng=newgrad(desc) or bool(re.search(r'(?i)new grad|early career|university grad|entry',title))
    if ys and min(ys)>0 and not (ng and min(ys)<=1): return
    if a is not None and a>75: return
    rows.append(dict(src=src,co=co,title=title,wh=wh,age=a,ys='new grad ok' if ng else ('0 yrs' if ys else 'none stated'),comp=(comp or '')[:28],url=url,desc=desc[:6000]))
for j in json.load(open('ashby.json',encoding='utf-8')):
    if (j.get('type') or '') not in ('FullTime',''): continue
    loc='; '.join(x for x in j['locs'] if x)
    wh=where2(loc+' '+('Remote' if j.get('remote') else ''), bool(j.get('remote')) and not re.search(NONUS,loc))
    if wh=='Other' and re.search(r'New York',j['addr'] or ''): wh='NYC'
    add('Ashby',pretty(j['org']),j['title'] or '',loc,wh,age(j.get('pub') or ''),j['desc'],j['url'],j.get('comp') or '')
for j in json.load(open('gh_raw.json',encoding='utf-8')):
    remote=bool(re.search(r'(?i)remote',j['loc']+' '+j.get('wp','')))
    co=j['co'] if j['src']=='greenhouse' and j['co']!=j['org'] else pretty(j['org'])
    add(j['src'],co,j['title'],j['loc'],where2(j['loc'],remote and not re.search(NONUS,j['loc'])),age(j.get('date','')),j['desc'],j['url'],j.get('comp',''))
for j in json.load(open('bi_raw.json',encoding='utf-8')):
    loc=j.get('loc') or ''; wh=where2(loc,j.get('remote_q') or 'Remote' in (j.get('where') or ''))
    if wh=='Other' and not loc and 'builtinnyc' in j['url']: wh='NYC'
    add('Built In',j.get('co',''),j['title'],loc,wh,age(j.get('date','')) if j.get('date') else None,j.get('desc',''),j['url'],j.get('salary',''))
seen=set()
for j in json.load(open('yc_ny_jobs.json',encoding='utf-8')):
    if '_err' in j or not j.get('title') or j.get('url') in seen: continue
    seen.add(j.get('url'))
    me=(j.get('minExperience') or '').lower()
    if not ('new grad' in me or me.startswith('any') or me in ('','0')): 
        m=re.search(r'(\d+)',me)
        if m and int(m[1])>=1: continue
    loc=j.get('location') or ''
    cr=(j.get('createdAt') or '').lower(); n=re.search(r'(\d+)',cr); n=int(n[1]) if n else 1
    a=0 if ('hour' in cr or 'minute' in cr) else n if 'day' in cr else 30*n if 'month' in cr else 365 if 'year' in cr else None
    add('YC',j.get('_co',''),j['title'],loc,where2(loc,'remote' in loc.lower() and not re.search(NONUS,loc)),a,'new grad' if 'new grad' in me else '','https://www.ycombinator.com'+j['url'],j.get('salaryRange') or '')
# dedupe
d={}
for r in rows:
    k=(re.sub(r'[^a-z]','',r['co'].lower())[:10],re.sub(r'[^a-z]','',r['title'].lower())[:30],r['wh'])
    if k not in d or (r['age'] or 999)<(d[k]['age'] or 999): d[k]=r
R=sorted(d.values(),key=lambda r:(0 if r['wh']=='NYC' else 1,r['age'] if r['age'] is not None else 999))
json.dump(R,open('ds_roles.json','w',encoding='utf-8'),ensure_ascii=False)
print(len(R))
for r in R: print(f"{r['wh'][:6]} | {r['co'][:24]} | {r['title'][:62]} | {r['age']}d | {r['ys']} | {r['comp']} | {r['src']}")
