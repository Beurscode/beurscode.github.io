# Scenario: speel het level door. MODUS=fout (alles fout), goed, of half. Print de belangrijke momenten.
import glob as _g
alle = {}
for f in _g.glob(APP + '/content/level*.json'):
    if 'levels.json' in f or 'bonuslevels' in f: continue
    for c, v in json.load(open(f))['vragen'].items(): alle[v['vraag']] = v
modus = os.environ.get('MODUS', 'goed'); momenten = []; vorige = ''
p.get_by_role('button', name='Start', exact=True).click(); p.wait_for_timeout(700)
for stap in range(400):
    txt = p.inner_text('#app')
    if p.locator('.slot .opties .optie').count() and p.locator('.knoppen').get_by_role('button', name='Controleer').count():
        ballon = p.inner_text('.ballon').replace('\xa0', ' '); v = next((alle[q] for q in alle if q in ballon), None)
        if v:
            fout = (modus == 'fout' or (modus == 'half' and stap % 2)) and not ballon.startswith('Nog eens')
            keuze = [o for i, o in enumerate(v['opties']) if (i != v['juist']) == fout][0]
            p.locator('.optie', has_text=keuze).first.click()
        else:
            p.locator('.slot .optie').first.click()
        p.locator('.knoppen').get_by_role('button', name='Controleer').click(); p.wait_for_timeout(250)
        p.get_by_role('button', name='Verder', exact=True).click(); p.wait_for_timeout(250); continue
    kop = p.inner_text('.ballon').replace('\xa0', ' ')[:90] if p.locator('.ballon').count() else txt[:90]
    if kop != vorige and re.search(r'opnieuw|nog eens|herhal|80|getal|Naar het|genoeg|pauze', kop, re.I): momenten.append(kop.replace('\n', ' ')); vorige = kop
    
    if p.get_by_role('button', name='Naar het getal').count() or p.locator('svg.wiel').count(): break
    if p.get_by_role('button', name='Naar het leerpad').count(): break
    kn = p.locator('.knoppen button:not([disabled])')
    if p.locator('.slot .opties .optie').count() and not kn.count():  # opwarmer
        p.locator('.slot .optie').first.click(); p.wait_for_timeout(300); continue
    if kn.count(): kn.first.click(); p.wait_for_timeout(350); continue
    p.wait_for_timeout(500)
    if stap % 25 == 0: momenten.append(f'stap {stap}: ' + kop[:60].replace(chr(10),' '))
p.screenshot(path=f'{shots}/einde-spel.png')
print('MOMENTEN:'); [print('  ', m_) for m_ in momenten[-12:]]
print('VOORTGANG:', [ {k: v_[k] for k in ('level','sterren','basis_juist','basis_totaal','herhalingen','afgewerkt') if k in v_} for v_ in db['voortgang'] if v_['level'] == N])
print('KNOPPEN NU:', [b_.inner_text() for b_ in p.locator('.knoppen button').all()])
