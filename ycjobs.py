import re,html,json,urllib.request,urllib.parse,subprocess
from concurrent.futures import ThreadPoolExecutor
t=html.unescape(open('ycco.html',encoding='utf-8').read())
o=json.loads(re.search(r'AlgoliaOpts = (\{.*?\})',t).group(1))
url=f"https://{o['app'].lower()}-dsn.algolia.net/1/indexes/*/queries"
hits={}
def q(ff):
  for page in range(3):
    params=urllib.parse.urlencode({'query':'','hitsPerPage':1000,'page':page,'facetFilters':json.dumps(ff)})
    body=json.dumps({'requests':[{'indexName':'YCCompany_production','params':params}]}).encode()
    r=json.load(urllib.request.urlopen(urllib.request.Request(url,data=body,headers={'X-Algolia-Application-Id':o['app'],'X-Algolia-API-Key':o['key'],'Content-Type':'application/json'})))['results'][0]
    for h in r['hits']: hits[h['slug']]=h
    print(ff,r['nbHits'])
    if page+1>=r['nbPages']: break
for ind in ['B2B','Consumer','Healthcare','Fintech','Industrials','Real Estate and Construction','Education','Government','Unspecified']:
  q([["isHiring:true"],[f"industry:{ind}"]])
for st in ['Active','Acquired','Public','Inactive']:
  q([["isHiring:true"],[f"status:{st}"]])
hits=list(hits.values())
ny=[h for h in hits if re.search(r'New York|NYC|Brooklyn',h.get('all_locations') or '')]
print('hiring',len(hits),'NYC',len(ny))
def jobs(h):
    try:
        t=subprocess.run(['curl','-s','-A','Mozilla/5.0','--max-time','25',f"https://www.ycombinator.com/companies/{h['slug']}/jobs"],capture_output=True).stdout.decode('utf-8','replace')
        m=re.search(r'data-page="([^"]+)"',t); p=json.loads(html.unescape(m.group(1)))['props']
        out=[]
        for k,v in p.items():
            if isinstance(v,list) and v and isinstance(v[0],dict) and 'minExperience' in v[0]:
                for j in v: j['_co']=h['name']; j['_batch']=h.get('batch'); j['_one']=h.get('one_liner'); j['_size']=h.get('team_size'); j['_slug']=h['slug']; out.append(j)
        return out
    except Exception as e: return [{'_err':str(e),'_slug':h['slug']}]
with ThreadPoolExecutor(12) as ex: res=list(ex.map(jobs,ny))
allj=[j for r in res for j in r]
json.dump(allj,open('yc_ny_jobs.json','w',encoding='utf-8'))
print('jobs',len(allj),'errs',sum(1 for j in allj if '_err' in j))
if allj: print(json.dumps({k:allj[0].get(k) for k in ['title','location','role','minExperience','salaryRange','url','_co']}))
