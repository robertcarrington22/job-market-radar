"""Greenhouse + Lever full-board sweep for target roles."""
import re, json, html, sys, subprocess
from concurrent.futures import ThreadPoolExecutor
from roles_lib import family, SENIOR
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36"


def get(u):
    return subprocess.run(['curl', '-s', '-L', '-A', UA, '--max-time', '40', u], capture_output=True).stdout.decode('utf-8', 'replace')


def clean(s):
    s = html.unescape(html.unescape(s or ''))
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()


EXTRA_GH = """datadog mongodb squarespace etsy peloton betterment oscar flatironhealth noom zocdoc lemonade justworks capsule sprinklr yext braze
dataminr urbancompass seatgeek grubhub glossier warbyparker cityblockhealth headway talkspace bitly chainalysis paxos gemini dv01 axios
digitalocean pagerduty airtable figma vercel stripe brex plaid mercury rippling gusto deel remote attentive klaviyo iterable amplitude
mixpanel segment twilio okta asana airbnb lyft doordash instacart affirm robinhood chime sofi marqeta toast squareup block
spotify vimeo shutterstock taboola outbrain integralads doubleverify innovid tripleseat sendoso ezcater billcom bill
newrelic dynatrace sentry gitlab hashicorp cockroachlabs singlestore clickhouse fivetran dbtlabsinc census hightouch
retool webflow canva miro calendly loom grammarly duolingo coursera masterclass skillshare chegg
hellofresh bluapron everlywell hims ro thirtymadison talkiatry cerebral foodsmart ophelia tempus
nomi pathward unit column treasuryprime moderntreasury alloy socure persona sardine middesk
vanta drata secureframe abnormalsecurity snyk wiz orca cloudflare arcticwolf huntress expel
pilot ramp payoneer flywire billtrust highradius tipalti airbase navan tripactions
yotpo justworks1 harness clari gong outreach salesloft apollo zoominfo 6sense demandbase
nift kustomer gorgias zendesk intercom freshworks frontapp dialpad aircall talkdesk
sevenrooms resy opentable toasttab olo lunchbox owner
latch sonder vts compass hometap divvyhomes pacaso arrived fundrise bilt
contentsquare fullstory heap pendo quantummetric medallia qualtrics sprig
chartmetric genius siriusxm iheartmedia betterhelp""".split()
EXTRA_LV = """yext spotify palantir plaid netflix kickstarter whoop attentive ro clear lattice
zeta coinbase anchorage gopuff wealthfront nerdwallet benchling veeva
vts justworks onemedical cedar zocdoc pager welltower""".split()

slugs = [l.strip() for l in open('ats_slugs.txt', encoding='utf-8') if l.strip()]
slugs = set(slugs) | {'gh:' + s for s in EXTRA_GH} | {'lv:' + s for s in EXTRA_LV}


def gh(s):
    for host in ('boards-api.greenhouse.io', 'boards-api.eu.greenhouse.io'):
        t = get(f'https://{host}/v1/boards/{s}/jobs?content=true')
        try:
            d = json.loads(t)
        except Exception:
            continue
        if 'jobs' not in d:
            continue
        out = []
        for j in d['jobs']:
            if not family(j.get('title')):
                continue
            out.append({'src': 'greenhouse', 'org': s, 'co': j.get('company_name') or s, 'title': j.get('title'),
                        'loc': (j.get('location') or {}).get('name', ''), 'date': (j.get('first_published') or j.get('updated_at') or '')[:10],
                        'url': j.get('absolute_url'), 'desc': clean(j.get('content'))[:15000]})
        return s, len(d['jobs']), out
    return s, -1, []


def lv(s):
    t = get(f'https://api.lever.co/v0/postings/{s}?mode=json')
    try:
        d = json.loads(t)
    except Exception:
        return s, -1, []
    if not isinstance(d, list):
        return s, -1, []
    out = []
    for j in d:
        if not family(j.get('text')):
            continue
        cat = j.get('categories') or {}
        desc = (j.get('descriptionPlain') or '') + ' ' + ' '.join(clean(x.get('content')) for x in (j.get('lists') or []))
        sal = j.get('salaryRange') or {}
        comp = f"${sal.get('min', 0)//1000}K–${sal.get('max', 0)//1000}K" if sal.get('min') else ''
        import datetime
        dt = datetime.datetime.utcfromtimestamp((j.get('createdAt') or 0) / 1000).strftime('%Y-%m-%d') if j.get('createdAt') else ''
        out.append({'src': 'lever', 'org': s, 'co': s, 'title': j.get('text'), 'loc': ', '.join(cat.get('allLocations') or [cat.get('location') or '']),
                    'date': dt, 'url': j.get('hostedUrl'), 'desc': desc[:15000], 'comp': comp, 'wp': j.get('workplaceType', '')})
    return s, len(d), out


def run(x):
    k, s = x.split(':', 1)
    return gh(s) if k == 'gh' else lv(s)


with ThreadPoolExecutor(14) as ex:
    res = list(ex.map(run, sorted(slugs)))
live = [r for r in res if r[1] >= 0]
J = [j for r in res for j in r[2]]
print('boards live', len(live), 'of', len(slugs), '| total postings', sum(r[1] for r in live), '| target-family', len(J), file=sys.stderr)
json.dump(J, open('gh_raw.json', 'w', encoding='utf-8'))
