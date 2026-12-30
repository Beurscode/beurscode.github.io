# Scenario: feedbackknop in een level (les en vraag), op het leerpad, en in Beheer.
def fb_stuur(keuze, tekst, naam):
    p.locator('.feedbackknop:visible').first.click(); p.wait_for_timeout(400)
    p.screenshot(path=f'{shots}/{naam}-blad.png')
    plaats = p.inner_text('.fb-plaats')
    p.get_by_role('button', name='Versturen').click(); p.wait_for_timeout(200)
    zonder = p.inner_text('.venster-achter .fout-tekst')
    p.locator('.fb-keuze', has_text=keuze).click()
    if tekst: p.fill('#fb-uitleg', tekst)
    p.get_by_role('button', name='Versturen').click(); p.wait_for_timeout(500)
    toast = p.inner_text('.toast') if p.locator('.toast').count() else ''
    print(f'{naam}: plaats={plaats!r} zonderKeuze={zonder!r} toast={toast!r} blad dicht={not p.locator(".fb-keuze").count()}')

p.get_by_role('button', name='Start', exact=True).click(); p.wait_for_timeout(800)
for _ in range(3):
    kn = p.locator('.knoppen button:not([disabled])')
    if p.locator('.slot .opties .optie').count() and not kn.count(): p.locator('.slot .optie').first.click(); p.wait_for_timeout(300); continue
    if kn.count(): kn.first.click(); p.wait_for_timeout(500)
print('knoppen in de kop:', p.locator('.levelkop button').count(), '| vaste knop verborgen:', p.locator('.feedback-vast').is_hidden())
stem_voor = p.evaluate("() => [...window.__media].some(m => !m.paused)")
p.locator('.levelkop .feedbackknop').click(); p.wait_for_timeout(400)
stem_tijdens = p.evaluate("() => [...window.__media].some(m => !m.paused)")
p.keyboard.press('Escape'); p.wait_for_timeout(400)
print('stem voor/tijdens/na escape:', stem_voor, stem_tijdens, p.evaluate("() => [...window.__media].some(m => !m.paused)"))
fb_stuur('Te moeilijk', 'Wat is een aandeelhouder?', 'les')
# naar een vraag
for _ in range(60):
    if p.locator('.slot .opties .optie').count() and p.locator('.knoppen').get_by_role('button', name='Controleer').count(): break
    kn = p.locator('.knoppen button:not([disabled])')
    if p.locator('.slot .opties .optie').count() and not kn.count(): p.locator('.slot .optie').first.click(); p.wait_for_timeout(300); continue
    if kn.count(): kn.first.click(); p.wait_for_timeout(300)
    else: p.wait_for_timeout(300)
fb_stuur('Tekst klopt niet', '', 'vraag')
# terug naar het leerpad
p.locator('.levelkop .sluit').first.click(); p.wait_for_timeout(500)
stopk = p.locator('.dialoog-achter button', has_text=re.compile('Stop|Ja', re.I))
if stopk.count(): stopk.first.click(); p.wait_for_timeout(800)
print('leerpad: vaste knop zichtbaar:', p.locator('.feedback-vast').is_visible())
p.screenshot(path=f'{shots}/leerpad.png')
fb_stuur('Idee', 'Meer spelletjes!', 'leerpad')
for k in ('Kluis', 'Ik'):
    p.locator('nav button', has_text=k).first.click(); p.wait_for_timeout(600); p.screenshot(path=f'{shots}/{k}.png')
    print(k, 'vaste knop zichtbaar:', p.locator('.feedback-vast').is_visible())
print('DB feedback:', json.dumps([{k: r.get(k) for k in ('soort', 'tekst', 'plaats', 'scherm', 'level', 'onderdeel', 'zin', 'vraag', 'toestel', 'os', 'browser', 'kleur', 'versie')} for r in db.get('feedback', [])], ensure_ascii=False, indent=0))
if ROL == 'beheerder':
    p.get_by_role('button', name='Beheer').click(); p.wait_for_timeout(1000); p.screenshot(path=f'{shots}/beheer.png')
    p.locator('button.kaart', has_text='Feedback').click(); p.wait_for_timeout(800); p.screenshot(path=f'{shots}/feedbacklijst.png')
    print('lijst:', p.locator('main .kaart').count(), 'kaarten')
    p.get_by_role('button', name='Opgelost').first.click(); p.wait_for_timeout(500)
    print('na opgelost:', p.locator('main .kaart').count(), 'kaarten; PATCH-verzoeken ok')
