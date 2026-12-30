exec(open('s_speel.py').read())
if p.get_by_role('button', name='Naar het getal').count():
    p.get_by_role('button', name='Naar het getal').click(); p.wait_for_timeout(900)
doel = int(p.locator('.ballon b, .ballon strong').last.inner_text())
p.locator('svg.wiel').focus()
wnu = lambda: int(p.locator('svg.wiel').get_attribute('aria-valuenow') or -1)
# Snel en ver voorbij draaien, dan terug
for _ in range(130): p.keyboard.press('ArrowRight')
p.wait_for_timeout(200)
for _ in range(101):
    if wnu() == doel: break
    p.keyboard.press('ArrowRight'); p.wait_for_timeout(10)
# Tikken tijdens de animatie
p.wait_for_timeout(1300)
for _ in range(6):
    try: p.locator('svg.wiel').click(timeout=300, force=True)
    except Exception: pass
p.wait_for_timeout(2500)
print('NA HET WIEL:', p.inner_text('.ballon').replace('\xa0', ' ')[:220].replace('\n', ' '))
print('KNOPPEN:', [b_.inner_text() for b_ in p.locator('.knoppen button').all()])
p.screenshot(path=f'{shots}/na-wiel.png')
dub = p.get_by_role('button', name='Toch verder')
if dub.count():
    p.evaluate("() => { const b = [...document.querySelectorAll('.knoppen button')].find(x => x.innerText.trim() === 'Toch verder'); b.click(); b.click(); b.click(); }")
    p.wait_for_timeout(1500); print('NA DRIEDUBBEL TOCH VERDER:', p.inner_text('.levelkop')[:80].replace('\n',' '), '| levelkoppen:', p.locator('.levelkop').count())
nl = p.get_by_role('button', name='Naar het leerpad')
if nl.count():
    nl.click(); p.wait_for_timeout(1200)
    rij = p.locator('.levelrij').nth(N); print('VOLGENDE RIJ:', rij.inner_text().replace('\n', ' ')[:100])
    print('LEERPADTEKST:', [t for t in p.inner_text('#app').split('\n') if 'Morgen' in t or 'genoeg' in t][:3])
