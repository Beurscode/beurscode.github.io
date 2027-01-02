# 'Jouw beurt' licht op: Start (na de stem, of na de leestijd zonder stem) en Verder na een antwoord; ook als de stem tijdens het praten uitgezet wordt.
# START=thuis LEVEL=16 AF=16 STEM=aan|uit|wissel SCENARIO=s_licht.py      (EINDTEST=1: het startscherm van de eindtest)
STEM = os.environ.get('STEM', 'aan'); p.evaluate("(s) => localStorage.setItem('kdk-stil', s)", '1' if STEM == 'uit' else '0'); p.reload(); p.wait_for_timeout(1500)
LICHT = "() => { const k = document.querySelector('.knoppen .knop'); const a = [...__media].find((x) => x.getAttribute('src')); return [!!k?.classList.contains('wenkt'), !!a && !a.paused && !a.ended, k?.textContent]; }"
def wachtop(naam_, max_=45):
    t0 = time.time(); praatte = 0
    while time.time() - t0 < max_:
        licht, praat, tekst = p.evaluate(LICHT)
        if praat: praatte = time.time()
        assert not (licht and praat), f'{naam_}: licht op terwijl de stem nog praat'
        if licht: print(f"{STEM}: {naam_} '{tekst}' licht op na {time.time() - t0:.1f} s" + (f' ({time.time() - praatte:.1f} s na de stem)' if praatte else '')); return
        p.wait_for_timeout(100)
    raise AssertionError(f'{naam_}: licht nooit op')
if os.environ.get('EINDTEST'):
    p.locator('.levelrij', has_text=re.compile('eindtest|sleutel', re.I)).first.click(); p.wait_for_timeout(500); wachtop('eindtest', 70)
else:
    p.locator('.levelrij').nth(N - 1).click(); p.wait_for_timeout(1200)
    if STEM == 'wissel': p.evaluate("document.querySelector('.stemknop').click()")
    wachtop('startscherm'); p.screenshot(path=f'{shots}/start.png')
    p.locator('.knoppen .knop').first.click(); p.wait_for_timeout(900); wachtop('terugblik-inleiding')
    p.locator('.knoppen .knop').first.click(); p.wait_for_timeout(600)
    p.locator('.optie').first.click(); p.locator('.knoppen .knop').first.click(); p.wait_for_timeout(300)
    assert not p.evaluate(LICHT)[0], 'te vroeg'; wachtop('na het antwoord'); p.screenshot(path=f'{shots}/antwoord.png')
    p.locator('.knoppen .knop').first.click(); p.wait_for_timeout(600); assert not p.evaluate(LICHT)[0], 'volgende vraag mag niet oplichten'
assert not fouten, fouten; print('GOED')
