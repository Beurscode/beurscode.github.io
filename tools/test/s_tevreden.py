# Smileyvraag na level 2: één keer, met de extra vraag bij een lage score. START=thuis LEVEL=3 SCENARIO=s_tevreden.py
p.evaluate("""async (id) => { const m = await import('./js/tevreden.js'); window.klaar = 0; m.vraag(id, 2).then(() => { window.klaar++; }); }""", UID)
p.wait_for_selector('.tevreden'); p.screenshot(path=f'{shots}/t1.png'); print('level gezichtjes', p.locator('.tv-keuze').count())
p.locator('.tv-keuze').nth(1).click(); p.fill('#tv-tekst', 'Meer spelletjes'); p.screenshot(path=f'{shots}/t2.png'); p.locator('.tevreden .knop').click(); p.wait_for_timeout(400)
assert p.locator('.tevreden').count() == 0 and p.evaluate('klaar') == 1
p.evaluate("async (id) => { const m = await import('./js/tevreden.js'); await m.vraag(id, 2); await m.vraag(id, 5); }", UID); assert p.locator('.tevreden').count() == 0
p.evaluate("dispatchEvent(new Event('pagehide'))"); p.wait_for_timeout(1500)
print('level feedback', [f.get('plaats') for f in db.get('feedback', [])], 'gemeten', [(g['level'], g['waarde']) for g in db['gebeurtenissen'] if g['soort'] == 'tevreden'] or p.evaluate("localStorage.getItem('kdk-meting')")[-300:])
