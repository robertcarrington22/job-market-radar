import os
import json, csv, re
OUT = os.environ.get('RADAR_OUT', 'out/'); os.makedirs(OUT, exist_ok=True)
k = json.load(open('final_keep.json', encoding='utf-8'))
ds = json.load(open('ds_roles.json', encoding='utf-8'))
pool = [dict(company=r['company'], title=r['title'], where=r['where'], age=r['age_days'], comp=r['comp'], apps=r['applicants'], url=r['url'], src=r['source']) for r in k]
pool += [dict(company=r['co'], title=r['title'].strip(), where=r['wh'], age=r['age'], comp=r['comp'] or '', apps='', url=r['url'], src='YC/ATS') for r in ds]
def find(co, t, w=None):
    for r in pool:
        if r['company'].lower().startswith(co.lower()) and t.lower() in r['title'].lower() and (w is None or r['where'] == w):
            return r
    raise SystemExit(f'missing {co} {t}')
P = {
 ('Solutions / Implementation / CS', 'NYC'): [
  ('Silna', 'AI Deployment Analyst', 'resume ready; reposted today'), ('Ultra', 'Deployment Strategist', 'YC, new grad ok'),
  ('Candid', 'Deployment', 'health-tech billing infra'), ('PointOne', 'Solutions Engineer', 'YC, new grad ok'),
  ('Endex', 'Deployment Strategist', ''), ('Stealth Startup', 'Solutions Engineer', '0 yrs ok'), ('Valdera', 'Founding Solutions Engineer', ''),
  ('Dow Jones', 'Client Associate', 'new grad ok'), ('Rain', 'Implementation Specialist', 'new grad ok; 200+ applicants'),
  ('RELX', 'Associate Vertical Account Manager', ''), ('Stadium Goods', 'Partner Success Associate', ''), ('Sigma', 'Commercial Customer Success', '')],
 ('SDR / BDR', 'NYC'): [
  ('Lorum', 'Sales Development', 'new grad ok, <25 applicants'), ('Zip Security', 'SDR', 'new grad ok'), ('Pylon', 'Sales Development', ''),
  ('DISCO', 'Sales Development', '<25 applicants'), ('BlackLine', 'Business Development', '<25 applicants'), ('Clearwater', 'Business Development', ''),
  ('Vestwell', 'Business Development', ''), ('Betterment', 'Business Development', 'new grad ok'), ('Primis', 'Sales Development', 'new grad ok'),
  ('Onshore', 'Business Development Associate', ''), ('noto', 'Sales Development', 'new grad ok'), ('Topline Pro', 'Business Development', 'Feb 2027 start'),
  ('Careerscape', 'Founding Business Development', '0 yrs ok'), ('Trane', 'Technical Sales Associate', 'rotational program')],
 ('Analyst / Ops', 'NYC'): [
  ('Confido', 'GTM Strategy and Operations', 'YC, new grad ok'), ('Vestwell', 'Junior Analyst', '0-2 yrs'), ('Endex', 'Business Systems Analyst', ''),
  ('Endex', 'Revenue Operations', ''), ('WITHIN', 'Revenue Operations Specialist', 'new grad ok'), ('CrowdVolt', 'Operations Associate', 'YC, new grad ok'),
  ('INSTALILY', 'Founder', 'new grad ok'), ('The Voleon', 'Operations Associate', 'university hire; 200+ applicants'),
  ('Superhuman', 'Business Operations Associate', '200+ applicants'), ('Brown Brothers', 'Operations Specialist', 'new grad ok'),
  ('Capgemini', 'Junior AI Business Analyst', 'new grad ok')],
 ('Data', 'NYC'): [
  ('Confido', 'Finance Data Analyst', 'YC, new grad ok'), ('Confido', 'Demand & Supply', 'YC, new grad ok'), ('Recidiviz', 'Data Analyst', '69 days old; also remote'),
  ('Verse Medical', 'Data Analyst', 'you already know the team (SDR process)'), ('Wilson Daniels', 'Business Intelligence', 'new grad ok'),
  ('STV', 'Data Analyst I', 'new grad ok'), ('Veeva', 'Marketing Analytics', 'July 2027 start'), ('Liquidnet', 'Analytics Analyst', 'new grad ok'),
  ('Nasdaq', 'Financial Reporting Analyst', 'new grad ok'), ('Legora', 'Data Scientist', 'stretch'), ('Fora', 'Data Scientist', 'stretch'),
  ('Hospital for Special', 'Data Scientist', 'new grad ok'), ('Unique AI', 'Data Scientist', 'new grad ok')],
 ('Growth / GTM', 'NYC'): [
  ('CrowdVolt', 'Growth and Partnerships', 'YC, new grad ok'), ('Rockstar', 'GTM Associate', ''), ('The Sales Floor', 'GTM Associate', ''),
  ('Via', 'Consumer Growth Marketing', 'new grad ok'), ('Reejig', 'Customer Marketing', 'new grad ok')],
 ('Solutions / Implementation / CS', 'Remote US'): [
  ('HiBob', 'Associate Sales Engineer', ''), ('Deutsche Bank', 'Client Implementation Analyst', ''), ('ZS', 'Business Technology Solutions', '0 yrs ok'),
  ('Lexipol', 'Customer Success Associate', ''), ('CloudScaleQA', 'Client Onboarding', ''), ('GoGuardian', 'Solutions Engineer', ''),
  ('Canon', 'Project Implementation', 'new grad ok'), ('Jonas', 'Customer Success and Implementation', ''), ('GiveCampus', 'Partner Success', ''),
  ('Arrow', 'Customer Support Associate', 'new grad ok')],
 ('SDR / BDR', 'Remote US'): [
  ('Freshpaint', 'Sales Development', ''), ('Abnormal', 'Sales Development', '0 yrs ok'), ('ServiceTitan', 'Sales Development', 'new grad ok'),
  ('The Brydon', 'Sales Development', 'new grad ok'), ('Evernest', 'Sales Development', 'new grad ok'), ('Eventeny', 'Sales and Business', 'new grad ok'),
  ('EdSights', 'Business Development', 'new grad ok'), ('Raptor', 'Sales Development', 'new grad ok'), ('Arketa', 'Sales Development', 'YC, new grad ok'),
  ('HUNGRY', 'Sales Development', 'new grad ok'), ('Nutritics', 'Sales Development', ''), ('BILL', 'Business Development', '')],
 ('Analyst / Ops', 'Remote US'): [
  ('Clipboard', 'Sales Commission Analyst', '0-2 yrs'), ('Deepgram', 'Revenue Operations Analyst', '0 yrs ok'), ('Quickbase', 'Growth Operations', 'new grad ok'),
  ('Reveal', 'Revenue Operations', ''), ('Clipboard', 'Sales Operations Analyst', ''), ('Horizon3ai', 'Deal Operations', ''), ('Empower', 'Business Analyst', 'new grad ok')],
 ('Data', 'Remote US'): [
  ('Recidiviz', 'Data Analyst', 'NYC or remote'), ('BILL', 'Strategy Data Scientist', 'stretch'), ('City of Hope', 'Data Scientist', '0 yrs ok'),
  ('Wheel the World', 'Data Analyst', 'new grad ok'), ('Leaf Home', 'Data Analyst I', ''), ('Medpace', 'Junior Business Intelligence', ''),
  ('American Beacon', 'Associate Analyst', ''), ('Safety National', 'BI Data Analyst', '')],
}
L = ['# Entry-level roles to apply for (scanned 2026-12-08)', '',
     'Fit only: no years asked, 0 years, or new grad OK. Posted in the last 45 days. Senior, enterprise, staffing, MLM, and hybrid-or-onsite-outside-NYC roles removed.',
     'Full filtered list (500 roles): `entry-level-2026-12-08.csv`. Live dashboard: https://claude.ai/artifact/WhGRUbLhcwGF8hhYzyQFuE', '']
for where, head in [('NYC', 'NYC (apply here first)'), ('Remote US', 'Remote US')]:
    L += [f'# {head}', '']
    for (g, w), picks in P.items():
        if w != where: continue
        L += [f'## {g}', '', '| # | Company | Role | Pay | Posted | Note |', '|---|---|---|---|---|---|']
        for i, (co, t, note) in enumerate(picks, 1):
            r = find(co, t, None if co == 'Recidiviz' else where)
            comp = re.sub(r'\.00', '', r['comp']).replace('/yr', '').split('•')[0].strip()
            L.append(f"| {i} | {r['company']} | [{r['title'].strip()}]({r['url']}) | {comp} | {r['age']}d ago | {note} |")
        L.append('')
open(OUT + 'entry-level-2026-12-08.md', 'w', encoding='utf-8').write('\n'.join(L))
with open(OUT + 'entry-level-2026-12-08.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f); w.writerow(['group', 'where', 'score', 'company', 'title', 'age_days', 'applicants', 'years_asked', 'comp', 'source', 'url'])
    order = {'NYC': 0, 'Remote US': 1}
    for r in sorted(k, key=lambda r: (order[r['where']], r['group'], -r['score'])):
        w.writerow([r['group'], r['where'], r['score'], r['company'], r['title'], r['age_days'], r['applicants'], r['years_asked'], r['comp'], r['source'], r['url']])
print(sum(len(v) for v in P.values()), 'curated')
