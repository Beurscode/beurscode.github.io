# Rondleiding: aankondiging, leerpad, dan het eerste level. Screenshot per stap.
# Nieuwe speler: START=thuis LEVEL=1 NIEUW=1 RONDLEIDING=1. Bestaande speler: START=thuis LEVEL=3 RONDLEIDING=1 (niets vanzelf, wel via Ik).
def doorloop(naam):
    p.wait_for_timeout(900); n = 0
    while p.locator('.rl-ballon').count() and n < 8:
        n += 1; p.screenshot(path=f'{shots}/{naam}-{n}.png')
        print(naam, n, p.inner_text('.rl-ballon').replace('\n', ' | ')[:130], '| stem speelt:', p.evaluate("[...window.__media].some((m) => m.tagName === 'AUDIO' && !m.paused)"))
        p.locator('.rl-ballon .knop').click(); p.wait_for_timeout(400)
    return n
def via_ik():
    p.locator('nav button', has_text='Ik').first.click(); p.wait_for_timeout(500)
    p.get_by_role('button', name='Uitleg van de knoppen').click()
if os.environ.get('NIEUW'):
    p.get_by_role('button', name='Aan de slag', exact=True).click(); p.wait_for_timeout(600)
    while p.get_by_role('button', name='Volgende', exact=True).count():  # 2 of 3 keer: de naam kan al bekend zijn
        p.get_by_role('button', name='Volgende', exact=True).click(); p.wait_for_timeout(600)
    p.get_by_role('button', name='Klaar', exact=True).click(); p.wait_for_timeout(600)
    p.screenshot(path=f'{shots}/kennis.png', full_page=True)
    p.get_by_role('button', name='Toon me de knoppen').click()
    assert doorloop('thuis') == 5
else:
    assert doorloop('thuis') == 0, 'bestaande speler krijgt de rondleiding vanzelf'
    via_ik(); assert doorloop('viaik') == 5
p.locator('.levelrij').nth(N - 1).click()
assert doorloop('level') > 3
p.wait_for_timeout(700); p.screenshot(path=f'{shots}/na.png')
assert p.evaluate("[...window.__media].some((m) => m.tagName === 'AUDIO' && !m.paused)"), 'de stem hervat niet na de rondleiding'
print('level loopt:', p.locator('.levelkop').count() == 1, '| overlay:', p.locator('.rl-laag').count(), '| stem speelt:', p.evaluate("[...window.__media].some((m) => m.tagName === 'AUDIO' && !m.paused)"))
