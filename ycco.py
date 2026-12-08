import re,html,json,urllib.request,urllib.parse
t=html.unescape(open('ycco.html',encoding='utf-8').read())
m=re.search(r'AlgoliaOpts = (\{.*?\})',t); o=json.loads(m.group(1))
url=f"https://{o['app'].lower()}-dsn.algolia.net/1/indexes/*/queries"
hits=[];page=0
while True:
    params=urllib.parse.urlencode({'query':'','hitsPerPage':1000,'page':page,'facetFilters':json.dumps([["isHiring:true"],["regions:New York City"]])})
    body=json.dumps({'requests':[{'indexName':'YCCompany_production','params':params}]}).encode()
    req=urllib.request.Request(url,data=body,headers={'X-Algolia-Application-Id':o['app'],'X-Algolia-API-Key':o['key'],'Content-Type':'application/json','Referer':'https://www.ycombinator.com/'})
    r=json.load(urllib.request.urlopen(req))['results'][0]
    hits+=r['hits']; print('page',page,len(r['hits']),'nbHits',r['nbHits'],'nbPages',r['nbPages'])
    page+=1
    if page>=r['nbPages']: break
json.dump([{k:h.get(k) for k in ['slug','name','batch','one_liner','team_size','all_locations','industry','stage']} for h in hits],open('ycco.json','w',encoding='utf-8'))
print(len(hits)); print(hits[0].get('slug'),hits[0].get('all_locations'))
