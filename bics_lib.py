import re,subprocess,json,html
from concurrent.futures import ThreadPoolExecutor
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36"
def get(u): return subprocess.run(['curl','-s','-L','-A',UA,'--max-time','30',u],capture_output=True).stdout.decode('utf-8','replace')
def cards(u):
    t=get(u); out=[]
    for card in t.split('data-id="job-card"')[1:]:
        g=lambda pat:(re.search(pat,card,re.S) or [None,''])[1]
        txt=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' | ',card))
        sal=re.search(r'(\d+K-\d+K Annually|\d+-\d+ Hourly)',txt)
        out.append({'co':html.unescape(g(r'data-id="company-title"[^>]*><span>([^<]+)')),'title':html.unescape(g(r'data-id="job-card-title"[^>]*>([^<]+)')),'url':'https://builtin.com'+g(r'data-alias="([^"]+)"'),'posted':g(r'fa-clock[^>]*></i>([^<]+)'),'salary':sal[0] if sal else '','where':(re.search(r'(In-Office or Remote|Remote or Hybrid|In-Office|Hybrid|Remote)',txt) or [''])[0],'level':(re.search(r'(Entry level|Junior|Mid level|Senior level|Expert/Leader)',txt) or [''])[0]})
    return out
