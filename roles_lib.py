import re
FAM = [
 ('SDR/BDR', r'sales development|business development rep|\bsdr\b|\bbdr\b|account development|market development rep|lead development|inside sales|sales associate|sales representative|associate account executive|account executive i\b|sales rep\b|business development associate|sales and business development|demand generation rep'),
 ('Deployment/Solutions', r'deployment|forward deployed|solutions? (associate|consultant|specialist|analyst|strategist|engineer)|sales engineer|engagement associate|pre-?sales|technical account'),
 ('Implementation/Onboarding', r'implementation|onboarding|integration specialist|launch (associate|specialist)|activation'),
 ('Customer Success', r'customer success|client success|customer experience|client experience|customer support|support specialist|support associate|customer operations|client services|customer care|member (experience|success)|partner success|account (associate|coordinator|manager)|client (associate|relations|onboarding)|customer (associate|specialist)|relationship (associate|specialist)'),
 ("Founder's Assoc / Ops", r"founder.?s associate|chief of staff|operations associate|business operations|biz ?ops|strategy (and|&) operations|strategy & ops|operations (analyst|specialist|coordinator)|program (associate|operations)|revenue operations|sales operations|gtm operations|special projects|rotational|associate,? (strategy|operations)|strategy associate"),
 ('Growth/GTM', r'growth (associate|analyst|marketing associate|specialist)|go.?to.?market|\bgtm\b|partnerships? (associate|specialist|coordinator)|marketing associate|lifecycle|community associate'),
 ('Data', r'data (analyst|associate|specialist|scientist)|analytics (analyst|associate|specialist)|reporting analyst|bi analyst|business intelligence analyst|decision scien|analyst i|junior analyst|associate analyst'),
 ('Analyst', r'business analyst|strategy analyst|operations analyst|commercial analyst|research analyst|insights analyst|product analyst|analytics associate|analyst,? (strategy|business|growth|operations)'),
]
SENIOR = (r'(?i)\bsenior\b|\bsr\.?\b|\blead\b|director|head of|\bvp\b|vice president|principal|\bstaff\b|\bii\b|\biii\b|\biv\b|'
          r'enterprise account|mid.?market|strategic account|(?<!solutions )(?<!sales )(?<!implementation )\bengineer\b|\bintern\b|internship|co-?op\b|contract\b|part[- ]time|temporary|seasonal|'
          r'\bnurse|\brn\b|medical|dental|pharmac|retail|\bstore\b|cashier|barista|warehouse|driver|teller|call center|banker|insurance agent|'
          r'licensed|real estate agent|recruit|bilingual|spanish|french|german|japanese|mandarin|korean|portuguese|italian|night|weekend|avp|greeter|ambassador|chinese|cantonese|hindi|russian|arabic|hebrew|vietnamese|haitian|creole|shift|commission only|1099|'
          r'(?<!success )(?<!account )\bmanager\b|^manager\b(?! success)|(?<!success )(?<!account )manager,|leader|partner\b(?!\s*success)|compensation|communications|talent|people|\bhr\b|human resources|administrator|marketer|legal|counsel|engineering|developer|designer|(?<!data )scientist|enablement lead|trainer|quality|security|fraud|compliance|payroll|accounting|finance|tax\b|clinical|energy|workplace|facilities|office manager|executive assistant|esports')
NYC = r'(?i)new york|\bnyc\b|brooklyn|manhattan|queens|bronx|jersey city|hoboken|long island city'


def family(title):
    for f, p in FAM:
        if re.search(p, title or '', re.I):
            return f
    return None


W = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6}


def years(d):
    d = d or ''
    out = []
    for m in re.finditer(r'(?i)\b(\d{1,2}|one|two|three|four|five|six)\s*\+?\s*(?:\(\d\)\s*)?(?:-|–|to)?\s*(\d{0,2})\s*\+?\s*(?:years?|yrs)', d):
        a = W.get(m[1].lower(), m[1])
        try:
            a = int(a)
        except ValueError:
            continue
        ctx = d[max(0, m.start() - 90):m.end() + 70].lower()
        if not re.search(r'experience|exp\b|(?:years?|yrs)\s+(?:in|of|at|on|as|doing|selling|working|building|managing)\b|background|track record|working in|role|selling|quota|professional|proven', ctx):
            continue
        if re.search(r'founded|years ago|year-old|years old|in business|anniversary|over the (next|past|last)|warranty|\bvest(ing|ed|s)?\b|\bage\b|tenure|history|customers? for|serving', ctx):
            continue
        if 0 <= a < 15:
            out.append(a)
    return sorted(set(out))


def newgrad(d):
    return bool(re.search(r'(?i)new grad|recent grad|recent college|early[- ]career|entry[- ]level|class of 202[5-7]|'
                          r'no (prior )?experience (is )?(required|necessary)|0\s*(-|–|to)\s*[12]\+?\s*years|graduat(e|ing|ed) (in|by) (spring |may |december )?202', d or ''))


def tier(ys, ng, title=''):
    if re.search(r'(?i)new grad|early career|university grad|entry level|class of 202|recent grad', title or ''):
        return 'Fit'
    if not ys or min(ys) == 0:
        return 'Fit'
    m = min(ys)
    if m == 1 or (ng and m <= 2):
        return 'Stretch'
    return 'Out'


def where(loc, remote_flag=False):
    loc = loc or ''
    if re.search(NYC, loc):
        return 'NYC'
    if remote_flag or re.search(r'(?i)remote', loc) or re.fullmatch(r'(?i)\s*(united states|us|usa)\s*', loc):
        return 'Remote US'
    return 'Other'
