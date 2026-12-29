# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""Privacy audit: can an anonymous visitor get anything from MBL Charts that webtrees keeps private?

How it works
1. Build a copy of the test family with "canary" words planted only in data that webtrees
   must hide from visitors: a living person's name, birthplace and job; a deceased person
   marked private (RESN privacy); facts marked private or confidential on a public person;
   a living couple's marriage; a private family; a private photo.
2. Import it, set the tree's privacy settings, and read every MBL Charts endpoint as an
   anonymous visitor: tree data for every person (8 generations up, 5 down), every profile,
   relationships between everyone and two others, searches, the chart page and the tab.
3. Fail if any response contains a canary, or if a person marked private carries any detail
   (dates, places, facts, photo, living/deceased, adoption type, research gaps), or if a count
   of brothers and sisters or children says more than webtrees' own family pages do.
Runs twice: with webtrees' "Show private relationships" off and on.
4. Then one scenario for each of webtrees' other privacy controls, each with its own "probe"
   words: Restrict to immediate family (per user), Show dead people, Show living names,
   the age at which people are presumed dead, keeping the recently dead or recently born
   private, and privacy restrictions by fact type and for one record. Every scenario also has
   a control: the same reader must still see what the setting allows, so a pass means the
   setting was really tested, not just that nothing was shown.
Restores the normal test family afterwards.

Usage: python tests/privacy_audit.py   (needs the local test site on 127.0.0.1:8080)
"""
import http.cookiejar
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
B = 'http://127.0.0.1:8080/index.php'
MOD = '_mbl-charts_'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
CANARY = re.compile(r'canary', re.I)
# Like a real browser, or webtrees' bot blocker answers 406 and the audit would prove nothing.
SEEN = set()   # every canary word in any response, for the administrator control
HEADERS = {'User-Agent': UA, 'Accept': 'text/html,application/json,*/*', 'Accept-Language': 'en-US,en;q=0.9'}


def build_gedcom(path):
    g = open(os.path.join(HERE, 'family.ged'), encoding='utf-8').read()

    def rec(xref):
        m = re.search(r'(?ms)^0 @' + xref + r'@ .*?(?=^0 )', g)
        return m.group(0)

    def put(xref, new):
        nonlocal g
        g = g.replace(rec(xref), new)

    # I1 Walter: living. Name, birthplace and job must stay hidden from visitors.
    r = rec('I1').replace('1 NAME Walter E /Halvorsen/', '1 NAME Walter Canarylivename /Halvorsen/')
    r = r.replace('2 PLAC Duluth, Minnesota, USA', '2 PLAC Canaryliveplace, Minnesota', 1).replace('1 OCCU Pharmacist', '1 OCCU Canaryliveocc')
    put('I1', r)
    # I22 Joseph: dead long ago, but the whole record is marked private.
    put('I22', rec('I22').replace('1 NAME Joseph /Halvorsen/', '1 NAME Joseph Canaryresn /Halvorsen/\n1 RESN privacy'))
    # I10 Bartholomew: public, with a private burial, a confidential event and a private photo.
    put('I10', rec('I10').rstrip('\n') + '\n1 BURI\n2 PLAC Canaryburialprivacy\n2 RESN privacy\n1 EVEN Canaryconfidential\n2 TYPE Secret\n2 RESN confidential\n1 OBJE @M1@\n')
    # I9 Ida Belle: public, but her birthplace is confidential.
    put('I9', rec('I9').replace('2 PLAC Eau Claire, Wisconsin, USA', '2 PLAC Canarybirthconf\n2 RESN confidential'))
    # F1: the living couple's marriage.
    put('F1', rec('F1').replace('2 DATE 1958', '2 DATE 1958\n2 PLAC Canarymarrliving'))
    # F10: a family marked private, with a marriage.
    put('F10', rec('F10').rstrip('\n') + '\n1 RESN privacy\n1 MARR\n2 DATE 1866\n2 PLAC Canarymarrresn\n')
    # Probes for the per-setting scenarios ("probe" words; the main runs only look for "canary").
    # I3 Gordon (living) and I30 Grace (living): 2 and 3 steps from I5 Stuart.
    put('I3', rec('I3').rstrip('\n') + '\n1 OCCU Probepathocc\n')
    put('I30', rec('I30').replace('1 BIRT\n2 DATE 1972', '1 BIRT\n2 DATE 1972\n2 PLAC Probepathplace').replace('1 NAME Grace /Halvorsen/', '1 NAME Grace Probepathname /Halvorsen/'))
    # I14 Eamon (dead, public): his job, for "Show dead people".
    put('I14', rec('I14').rstrip('\n') + '\n1 OCCU Probedeadocc\n')
    # I37 Rose: born 1913, no death recorded, so presumed living until MAX_ALIVE_AGE says otherwise.
    r = re.sub(r'1 DEAT\n2 DATE 2006\n', '', rec('I37'))
    put('I37', r.rstrip('\n') + '\n1 OCCU Probeagedocc\n')
    # I31 John: died 1999, for "keep the recently dead private".
    put('I31', rec('I31').rstrip('\n') + '\n1 OCCU Probekeepdeath\n')
    # I44 Daniel (dead, public): one record restricted on its own.
    put('I44', rec('I44').replace('1 NAME Daniel /Whitford/', '1 NAME Daniel Probexrefresn /Whitford/'))
    # I6 Harold (dead, public): his job, for a restriction by fact type (OCCU), which the
    # chart shows on cards; and I43 Nora (dead, public): an event no restriction touches.
    put('I6', rec('I6').replace('1 OCCU Ore dock foreman', '1 OCCU Probefacttype'))
    put('I43', rec('I43').rstrip('\n') + '\n1 EVEN Probevisible\n2 TYPE Note\n')
    # A private photo.
    g = g.replace('0 TRLR', '0 @M1@ OBJE\n1 FILE canary-secret.jpg\n2 FORM jpg\n2 TITL Canarymedia\n1 RESN privacy\n0 TRLR')
    open(path, 'w', encoding='utf-8').write(g)
    return sorted(set(re.findall(r'^0 @(I\d+)@', g, re.M)), key=lambda x: int(x[1:]))


def setprefs(**kw):
    subprocess.run(['php', os.path.join(HERE, 'setpref.php')] + [f'{k}={v}' for k, v in kw.items()], check=True)


COOKIE_CHECK = '<title>Cookie check</title>'


def fetch(opener, url, retry=True):
    # A brand-new visitor's very first request can be turned away (406) by webtrees' bot
    # blocker until it has a session cookie, or (webtrees 2.2.7 and later) answered with a
    # small “Cookie check” page that sets the cookie and reloads. Ask once more, like a browser.
    status, body = _fetch(opener, url)
    if retry and (status == 406 or COOKIE_CHECK in body):
        status, body = _fetch(opener, url)
    # Never let a cookie-check page stand in for a real answer: the audit would pass
    # without having read anything.
    if COOKIE_CHECK in body:
        raise SystemExit(f'PRIVACY AUDIT: FAIL (still a cookie-check page after retrying: {url})')
    return status, body


def _fetch(opener, url):
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with opener.open(req, timeout=60) as r:
            return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')


def module_url(action, **params):
    q = {'route': f'/module/{MOD}/{action}/family'}
    q.update(params)
    return B + '?' + urllib.parse.urlencode(q)


def people_in(obj):
    """Every person object anywhere in a JSON response."""
    if isinstance(obj, dict):
        if 'id' in obj and 'private' in obj and 'lifespan' in obj:
            yield obj
        for v in obj.values():
            yield from people_in(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from people_in(v)


def check_private_person(p):
    bad = []
    if p.get('private'):
        for k in ('birth', 'death', 'extra', 'ageDeath', 'gaps', 'dead'):
            if p.get(k) not in (None, False):
                bad.append(f'{k}={p.get(k)!r}')
        for k in ('facts',):
            if p.get(k):
                bad.append(f'{k}={p.get(k)!r}')
        if p.get('photo'):
            bad.append('photo')
        if p.get('lifespan'):
            bad.append(f'lifespan={p.get("lifespan")!r}')
        if p.get('famcType') not in ({}, [], None):
            bad.append(f'famcType={p.get("famcType")!r}')
        if p.get('ageAbout'):
            bad.append('ageAbout')
    return bad


def login(opener, user, password):
    s, b = fetch(opener, B + '?route=%2Flogin%2Ffamily')
    tok = re.search(r'name="_csrf" value="([^"]+)"', b) or re.search(r'name="csrf" content="([^"]+)"', b)
    data = urllib.parse.urlencode({'_csrf': tok.group(1), 'username': user, 'password': password}).encode()
    req = urllib.request.Request(B + '?route=%2Flogin%2Ffamily', data=data, headers=HEADERS)
    try:
        opener.open(req, timeout=60)
    except urllib.error.HTTPError:
        pass


def audit(xrefs, label, user=None, canary=CANARY, check_people=True):
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    if user:
        login(opener, *user)
    findings, responses = [], 0
    statuses = {}

    def look(what, status, body, is_json=True):
        nonlocal responses
        responses += 1
        statuses[status] = statuses.get(status, 0) + 1
        if status == 406:
            findings.append(f'{what}: refused by the bot blocker (406), so not checked')
        SEEN.update(w.lower() for w in re.findall(r'(?:canary|probe)\w*', body, re.I))
        for m in canary.finditer(body):
            findings.append(f'{what}: canary "{body[max(0, m.start() - 40):m.end() + 20]}"')
            break
        if is_json and status == 200 and check_people:
            try:
                data = json.loads(body)
            except ValueError:
                return
            for p in people_in(data):
                for b in check_private_person(p):
                    findings.append(f'{what}: private person {p["id"]} carries {b}')
            if isinstance(data, dict) and isinstance(data.get('spouses'), list):
                for s in data['spouses']:
                    if s.get('marriage') and (s.get('person') or {}).get('private'):
                        findings.append(f'{what}: marriage shown with a private spouse: {s.get("marriage")}')

    for x in xrefs:
        s, b = fetch(opener, module_url('Data', xref=x, up=8, down=5, siblings=1)); look(f'Data {x}', s, b)
        s, b = fetch(opener, module_url('Person', xref=x)); look(f'Person {x}', s, b)
        for other in ('I10', 'I7'):
            if other != x:
                s, b = fetch(opener, module_url('Relationship', a=other, b=x)); look(f'Relationship {other}->{x}', s, b)
                if s == 200 and '"found":false' in b.replace(' ', '') and 'private' in b.lower():
                    findings.append(f'Relationship {other}->{x}: says the connection is private (reveals a hidden link)')
    for q in ('Canary', 'Halvorsen', 'Whitford', 'Walter', 'Joseph', 'Marlene', 'Ro', 'Jo'):
        s, b = fetch(opener, module_url('Search', q=q)); look(f'Search "{q}"', s, b)
    for x in ('I1', 'I10', 'I22', 'I4'):
        s, b = fetch(opener, module_url('Chart', xref=x)); look(f'Chart page {x}', s, b, is_json=False)
        s, b = fetch(opener, B + '?' + urllib.parse.urlencode({'route': f'/tree/family/individual/{x}'})); look(f'Person page + tab {x}', s, b, is_json=False)
    print(f'[{label}] {responses} responses read as {"user " + user[0] if user else "an anonymous visitor"}, {len(findings)} problem(s); answers by status: {dict(sorted(statuses.items()))}')
    for f in findings[:60]:
        print('   -', f)
    return findings


def denied(label):
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    findings = []
    for action, params in (('Data', {'xref': 'I10'}), ('Person', {'xref': 'I10'}), ('Search', {'q': 'Whitford'}),
                           ('Relationship', {'a': 'I10', 'b': 'I7'}), ('Chart', {'xref': 'I10'})):
        s, b = fetch(opener, module_url(action, **params))
        if s == 200 and ('Whitford' in b or '"people"' in b or '"found"' in b):
            findings.append(f'{action}: answered a visitor ({s})')
    print(f'[{label}] {len(findings)} problem(s)')
    for f in findings:
        print('   -', f)
    return findings


def counts(spr):
    """Counts follow webtrees' "Show private relationships" exactly. Dennis (I4, dead, public)
    has one brother, Stuart, who is living; Harold (I6, dead, public) has three living children;
    John Kowal (I31, dead, public) has a living wife.
    With the setting off, living people must not show up even as a number; with it on, webtrees
    lists them as Private, so the counts include them (the control)."""
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    want = {('I4', 'sibs'): 1 if spr else 0, ('I6', 'kids'): 3 if spr else 0,
            # John Kowal (I31, dead, public) is married to Ellen (living): his ⚭ count includes her
            # only when webtrees itself would show that marriage.
            ('I31', 'nsp'): 1 if spr else 0}
    if spr:
        want[('I5', 'sibs')] = 1   # Stuart himself is Private, and his count is what webtrees' family page shows
    found = []
    for (x, field), n in want.items():
        s_, b = fetch(opener, module_url('Data', xref='I4' if x == 'I5' else x, up=1, down=1, siblings=1))
        people = {p['id']: p for p in people_in(json.loads(b))} if s_ == 200 else {}
        got = (people.get(x) or {}).get(field)
        if got != n:
            found.append(f'counts, Show private relationships {"on" if spr else "off"}: {x} {field} = {got!r}, webtrees shows {n}')
    print(f'[counts, Show private relationships = {"on" if spr else "off"}] {len(found)} problem(s)')
    for f in found:
        print('   -', f)
    return found


def scenario(xrefs, label, user, forbid, expect, setup=(), teardown=(), prefs=None, base=None):
    """One webtrees privacy setting: 'forbid' probes must never reach this reader;
    'expect' probes must (the control that proves the setting was tested)."""
    for cmd in setup:
        subprocess.run(['php', os.path.join(HERE, 'testuser.php')] + cmd, check=True, stdout=subprocess.DEVNULL)
    setprefs(**{**(base or {}), **(prefs or {})})
    SEEN.clear()
    found = audit(xrefs, label, user=user, canary=re.compile('|'.join(forbid), re.I), check_people=(user is None))
    missing = {w.lower() for w in expect} - SEEN
    if missing:
        found.append(f'{label}: control failed, should have seen {sorted(missing)}')
        print(f'   - control failed: did not see {sorted(missing)}')
    for cmd in teardown:
        subprocess.run(['php', os.path.join(HERE, 'testuser.php')] + cmd, check=True, stdout=subprocess.DEVNULL)
    return found


def main():
    subprocess.run(['php', os.path.join(HERE, 'testuser.php'), 'member'], check=True)
    ged = '/tmp/privacy-audit.ged'
    xrefs = build_gedcom(ged)
    subprocess.run(['bash', os.path.join(HERE, 'reimport.sh'), ged], check=True)
    total = []
    try:
        base = dict(HIDE_LIVE_PEOPLE=1, SHOW_LIVING_NAMES=1, SHOW_HIGHLIGHT_IMAGES=1, SHOW_PARENTS_AGE=1,
                    SHOW_EST_LIST_DATES=1, CHART_BOX_TAGS='OCCU EVEN BURI')
        for spr in (0, 1):
            setprefs(SHOW_PRIVATE_RELATIONSHIPS=spr, **base)
            total += audit(xrefs, f'Show private relationships = {"on" if spr else "off"}')
            total += counts(spr)
            # A signed-in member sees living people and "privacy" facts, but never "confidential" ones.
            total += audit(xrefs, f'member, Show private relationships = {"on" if spr else "off"}', user=('member', 'member12345'),
                           canary=re.compile(r'canaryconfidential|canarybirthconf', re.I), check_people=False)
        # Control: the administrator may see everything, so the canaries MUST show up for them.
        # If they don't, the test itself is broken and its passes mean nothing.
        SEEN.clear()
        audit(xrefs, 'control: administrator (must see the private data)', user=('admin', 'admin12345'), check_people=False)
        words = set(SEEN)
        expected = {'canarylivename', 'canaryliveplace', 'canaryresn', 'canaryburialprivacy', 'canaryconfidential', 'canarybirthconf'}
        missing = expected - words
        print(f'[control] administrator saw {len(words)} distinct canary words; expected and missing: {sorted(missing) or "none"}')
        if missing:
            total.append('control failed: canaries not visible even to the administrator: ' + ', '.join(sorted(missing)))
        # --- One scenario per webtrees privacy setting ------------------------------------
        member = ('member', 'member12345')
        # Every scenario starts from webtrees' defaults for the settings under test.
        base = {**base, 'SHOW_DEAD_PEOPLE': 2, 'MAX_ALIVE_AGE': 120, 'KEEP_ALIVE_YEARS_BIRTH': 0, 'KEEP_ALIVE_YEARS_DEATH': 0, 'SHOW_LIVING_NAMES': 1}
        # Restrict to immediate family: "member" is Stuart (I5), limited to 1 step. His father
        # Walter is 1 step away and visible; uncle Gordon (2) and cousin Grace (3) are not.
        total += scenario(xrefs, 'Restrict to immediate family: 1 step from I5', member,
                          forbid=['probepathocc', 'probepathplace', 'probepathname'], expect=['canaryliveocc'],
                          setup=[['link', 'I5', '1']], teardown=[['link', '', '0']], base=base,
                          prefs={'SHOW_LIVING_NAMES': 0})
        # Show dead people to members only: a visitor must not see a dead person's details.
        total += scenario(xrefs, 'Show dead people: members only (visitor)', None,
                          forbid=['probedeadocc'], expect=[], base=base, prefs={'SHOW_DEAD_PEOPLE': 1})
        total += scenario(xrefs, 'Show dead people: members only (member, control)', member,
                          forbid=['canaryconfidential'], expect=['probedeadocc'], base=base, prefs={'SHOW_DEAD_PEOPLE': 1})
        # Show living names to visitors: the name may show, but nothing else about them.
        total += scenario(xrefs, 'Show living names to visitors', None,
                          forbid=['canaryliveplace', 'canaryliveocc', 'canarymarrliving'], expect=['canarylivename'],
                          base=base, prefs={'SHOW_LIVING_NAMES': 2})
        # Presumed alive: Rose, born 1913 with no death, is living under the usual 120 years...
        total += scenario(xrefs, 'Age presumed dead: 120 years', None,
                          forbid=['probeagedocc'], expect=[], base=base, prefs={'MAX_ALIVE_AGE': 120})
        # ...and presumed dead under 100, so the visitor now sees her (control).
        total += scenario(xrefs, 'Age presumed dead: 100 years (control)', None,
                          forbid=['probepathocc'], expect=['probeagedocc'], base=base, prefs={'MAX_ALIVE_AGE': 100})
        # Keep the recently dead private: John died 1999, kept private for 30 years.
        total += scenario(xrefs, 'Keep dead people private for 30 years after death', None,
                          forbid=['probekeepdeath'], expect=['probedeadocc'], base=base, prefs={'KEEP_ALIVE_YEARS_DEATH': 30})
        # Keep people born recently private: born less than 120 years ago (Eamon, 1808, stays visible).
        total += scenario(xrefs, 'Keep people private for 120 years after birth', None,
                          forbid=['probekeepdeath'], expect=['probedeadocc'], base=base, prefs={'KEEP_ALIVE_YEARS_BIRTH': 120})
        # Privacy restrictions: every occupation private, and one whole record private.
        total += scenario(xrefs, 'Restrictions: occupations private, Daniel I44 private', None,
                          forbid=['probefacttype', 'probedeadocc', 'probexrefresn'], expect=['probevisible'],
                          setup=[['resn', 'OCCU', 'privacy'], ['resn', '@I44', 'privacy']], base=base)
        total += scenario(xrefs, 'Restrictions (member, control)', member,
                          forbid=['canaryconfidential'], expect=['probefacttype', 'probexrefresn'],
                          teardown=[['resnclear']], base=base)
        setprefs(**base)
        # MBL Charts limited to members: a visitor gets nothing at all.
        subprocess.run(['php', os.path.join(HERE, 'testuser.php'), 'access', '1'], check=True)
        total += denied('MBL Charts set to members only')
        subprocess.run(['php', os.path.join(HERE, 'testuser.php'), 'access', '2'], check=True)
        # A site that requires everyone to sign in.
        subprocess.run(['php', os.path.join(HERE, 'testuser.php'), 'signin', '1'], check=True)
        total += denied('Site requires sign-in')
        subprocess.run(['php', os.path.join(HERE, 'testuser.php'), 'signin', '0'], check=True)
    finally:
        subprocess.run(['bash', os.path.join(HERE, 'reimport.sh')], check=True)
        setprefs(CHART_BOX_TAGS='OCCU', SHOW_EST_LIST_DATES=0, SHOW_PRIVATE_RELATIONSHIPS=1)
    print('PRIVACY AUDIT:', 'PASS' if not total else f'FAIL ({len(total)} problems)')
    sys.exit(1 if total else 0)


if __name__ == '__main__':
    main()
