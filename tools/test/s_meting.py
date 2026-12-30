# Nagebootst bezoek: openen, level, vergrendelen, offline, terug, stoppen, afsluiten, heropenen. Gemeten tijd tegenover echte tijd.
import time as _t
echt = 0.0
def zichtbaar(sec, doe=None):
    global echt
    t0 = _t.time()
    if doe: doe()
    rest = sec - (_t.time() - t0)
    if rest > 0: p.wait_for_timeout(int(rest * 1000))
    echt += _t.time() - t0
# Fase 0: het laden (de pagina was al zichtbaar sinds goto)
echt += 1.5
# 1. Leerpad 6 s
zichtbaar(6)
# 2. Level 2 starten en 8 s spelen
def speel():
    p.locator('.levelrij').nth(1).click(); p.wait_for_timeout(700)
    p.get_by_role('button', name='Start', exact=True).click(); p.wait_for_timeout(800)
    for _ in range(6):
        if p.locator('.slot .opties .optie').count() and not p.locator('.knoppen button:not([disabled])').count():
            p.locator('.slot .optie').first.click()
        elif p.locator('.slot .opties .optie').count() and p.locator('.knoppen').get_by_role('button', name='Controleer').count():
            p.locator('.slot .optie').first.click(); p.locator('.knoppen').get_by_role('button', name='Controleer').click()
        else:
            b_ = p.locator('.knoppen button:not([disabled])')
            if b_.count(): b_.first.click()
        p.wait_for_timeout(600)
zichtbaar(10, speel)
# 3. Vergrendelen 8 s (telt niet)
verberg(True); p.wait_for_timeout(8000)
# 4. Offline terug in beeld, 5 s, met een paar tikken
ctx.set_offline(True); netfout[0] = True
verberg(False)
def tikken():
    for _ in range(3):
        b_ = p.locator('.knoppen button:not([disabled])')
        if b_.count(): b_.first.click()
        p.wait_for_timeout(500)
zichtbaar(5, tikken)
# 5. Weer online, 4 s
ctx.set_offline(False); netfout[0] = False
zichtbaar(4)
# 6. Level stoppen en naar Ik, 3 s
def stop():
    p.locator('.levelkop button').first.click(); p.wait_for_timeout(300)
    p.locator('.dialoog').get_by_role('button', name='Stoppen').click(); p.wait_for_timeout(700)
    p.locator('nav button', has_text='Ik').first.click()
zichtbaar(4, stop)
# 7. App wegvegen (pagehide), 5 s later opnieuw openen (zelfde bezoek), 3 s
verberg(True); p.wait_for_timeout(500)
p.close(); _t.sleep(5)
p = ctx.new_page(); p.on('pageerror', lambda e: fouten.append(('PAGEERROR ' + str(e))[:300]))
p.goto(f'http://127.0.0.1:{PORT}/index.html'); echt += 1.5; p.wait_for_timeout(1500)
zichtbaar(3)
verberg(True); p.wait_for_timeout(2500)
bz = db.get('bezoeken', [])
print('ECHT ACTIEF (s):', round(echt, 1))
for b_ in bz: print('BEZOEK:', b_['id'][:8], 'actief_s', b_['actief_s'], 'keer_open', b_['keer_open'], 'schermen', [x[0] + ':' + str(round(x[1]/1000)) for x in b_['schermen']], 'laatste', b_['laatste_scherm'], b_['os'], b_['browser'], b_['scherm_klasse'], 'laad', b_['laadtijd_ms'])
g = db['gebeurtenissen']
print('GEBEURTENISSEN:', len(g), 'uniek:', len({x.get("uid") for x in g}), [(x['soort'], x.get('level')) for x in g])
for x in g:
    if x['soort'] in ('level_gestopt', 'level_gestart', 'app_geopend', 'animatie', 'fout'): print('  ', x['soort'], x.get('waarde'), 'online' if x.get('online') else 'OFFLINE')
print('ANTWOORDEN:', [(a['vraag'], a.get('duur_ms'), a.get('poging'), bool(a.get('uid'))) for a in db['antwoorden']])
print('VERZOEKEN:', verzoeken[:30])
