# Verdergaan waar je zat: speelt een level met foute antwoorden (MODUS=half|fout) en sluit de app telkens hard af:
# in de uitleg, bij de simulatie, net na Controleer en voor een onbeantwoorde vraag. Op het einde moet elke vraag precies één keer tellen.
# START=thuis LEVEL=3 NIVEAU=verdieping MODUS=half SCENARIO=s_bezig.py
from collections import Counter
D = json.load(open(APP + f'/content/level{N}.json')); alle = {v['vraag']: v for v in D['vragen'].values()}; modus = os.environ.get('MODUS', 'half')
sleutel = f'kdk-bezig-{UID}-{N}'
stand = lambda: json.loads(p.evaluate('(k) => localStorage.getItem(k)', sleutel) or 'null')
rij = lambda: p.locator('.levelrij').nth(N - 1)
def heropen(waar, foto=None):
    voor = stand(); p.goto(f'http://127.0.0.1:{PORT}/index.html'); p.wait_for_timeout(1000)
    if voor is None: rij().click(); p.wait_for_timeout(500); assert not p.locator('.dialoog').count(); return
    assert 'bezig' in rij().inner_text().lower(), rij().inner_text()
    if foto: p.screenshot(path=f'{shots}/{foto}-leerpad.png')
    rij().click(); p.wait_for_timeout(500)
    if foto: p.screenshot(path=f'{shots}/{foto}-kaartje.png')
    p.get_by_role('button', name='Verdergaan').click(); p.wait_for_timeout(400)
    na = stand()
    if na is None: print('heropend', waar, '| laatste vraag was beantwoord: level meteen afgerond'); return
    for t_ in range(2):  # de inleiding van de vragen of de extra vragen
        if waar == 'voor antwoord' and not p.get_by_role('button', name='Controleer').count(): p.get_by_role('button', name='Verder', exact=True).click(); p.wait_for_timeout(300)
    print('heropend', waar, '|', voor['punt']['f'], voor['punt'].get('i', ''), '|', p.inner_text('.levelkop-blok').split('\n')[0], '|', p.inner_text('.ballon').replace('\xa0', ' ')[:60].replace('\n', ' '))
    assert voor['st'] == na['st'], (voor['st'], na['st'])
rij().click(); p.wait_for_timeout(500)
p.locator('.levelkop .sluit').first.click(); p.wait_for_timeout(300); print('stoptekst voor de start:', p.inner_text('.dialoog p')); p.locator('.dialoog button', has_text='Doorgaan').click()
nv = 0; gezien_f = set(); stoptekst = False; teller = 0
for stap in range(500):
    if p.locator('.knoppen').get_by_role('button', name='Naar het getal').count() or p.get_by_role('button', name='Naar het leerpad').count() or p.locator('svg.wiel').count(): break
    s_ = stand(); f_ = s_ and (s_['punt']['f'], json.dumps(s_['punt'].get('i')), s_['st']['herhaling'])
    if s_ and s_['punt']['f'] != 'vragen' and f_ not in gezien_f:
        gezien_f.add(f_); heropen(s_['punt']['f'], 'eerste' if len(gezien_f) == 1 else None)
        if not stoptekst:
            stoptekst = True; p.locator('.levelkop .sluit').first.click(); p.wait_for_timeout(300); print('stoptekst:', p.inner_text('.dialoog p')); p.screenshot(path=f'{shots}/stop.png'); p.locator('.dialoog button', has_text='Doorgaan').click(); p.wait_for_timeout(300)
        continue
    c = p.locator('.knoppen').get_by_role('button', name='Controleer')
    if c.count():
        ballon = p.inner_text('.ballon').replace('\xa0', ' '); v = next((alle[q] for q in alle if q in ballon), None); nv += 1
        if v and nv % 3 == 0 and stand(): heropen('voor antwoord'); ballon = p.inner_text('.ballon').replace('\xa0', ' '); assert v['vraag'] in ballon, ballon
        if v:
            fout = (modus == 'fout' or nv % 2 == 1) and 'Nog eens' not in ballon
            i_ = [i for i in range(len(v['opties'])) if (i != v['juist']) == fout][0]
            p.locator('.optie').filter(has_text=re.compile('^' + re.escape(v['opties'][i_]) + '$')).first.click()
        else: p.locator('.slot .optie').first.click()
        c.click(); p.wait_for_timeout(200)
        if v and nv % 2 == 0: heropen('na antwoord'); continue
        p.get_by_role('button', name='Verder', exact=True).click(); p.wait_for_timeout(200); continue
    if p.locator('.slot .opties .optie:not([disabled])').count(): p.locator('.slot .optie').first.click(); p.wait_for_timeout(200); continue
    kn = p.locator('.knoppen button:not([disabled])')
    if kn.count(): kn.first.click()
    p.wait_for_timeout(200)
p.wait_for_timeout(600)
v_ = [x for x in db['voortgang'] if x['level'] == N]
print('VOORTGANG', [{k: x[k] for k in ('sterren', 'basis_juist', 'basis_totaal', 'extra_juist', 'extra_totaal', 'herhalingen')} for x in v_])
an = [a for a in db['antwoorden'] if a['level'] == N and a['soort'] in ('basis', 'extra')]
tel_ = Counter((a['soort'], a['vraag']) for a in an); assert max(tel_.values()) == 1, tel_
assert v_[0]['basis_totaal'] == sum(a['soort'] == 'basis' for a in an) and v_[0]['basis_juist'] == sum(a['soort'] == 'basis' and a['juist'] for a in an)
assert v_[0]['extra_totaal'] == sum(a['soort'] == 'extra' for a in an) and v_[0]['extra_juist'] == sum(a['soort'] == 'extra' and a['juist'] for a in an)
verdieping = os.environ.get('NIVEAU') == 'verdieping'
verwacht = sum(len(b_['vragen']) for b_ in D['blokjes'] if verdieping or not b_.get('enkelVerdieping'))
assert v_[0]['basis_totaal'] == verwacht, (v_[0]['basis_totaal'], verwacht)
assert stand() is None, 'stand niet gewist na het afwerken'
# Ouder dan een week, ernaast tikken en opnieuw beginnen
p.evaluate("([k, vorm]) => localStorage.setItem(k, JSON.stringify({ vorm, tijd: Date.now() - 8 * 864e5, pogingen: {}, punt: { f: 'blok', lijst: [0, 1], i: 1 }, st: { foutBlokjes: [], basisJuist: 0, basisTotaal: 0, extraJuist: 0, extraTotaal: 0, reeks: 0, herhaling: false, herhalingen: 0 } }))",
           [sleutel, json.dumps([[b_['vragen'], b_.get('extra') or []] for b_ in D['blokjes']], separators=(',', ':'), ensure_ascii=False)])
p.goto(f'http://127.0.0.1:{PORT}/index.html'); p.wait_for_timeout(1000); rij().click(); p.wait_for_timeout(400); p.screenshot(path=f'{shots}/week.png')
p.mouse.click(5, 5); p.wait_for_timeout(700); assert p.locator('nav.nav').count() and stand(), 'ernaast tikken'
rij().click(); p.wait_for_timeout(400); p.get_by_role('button', name='Opnieuw beginnen').click(); p.wait_for_timeout(500)
assert stand() is None and p.get_by_role('button', name='Start', exact=True).count(); print('OK')
