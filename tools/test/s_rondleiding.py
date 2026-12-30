# Rondleiding: eerst op het leerpad, dan bij het eerste level. Screenshot per stap.
def doorloop(naam):
    p.wait_for_timeout(900); n = 0
    while p.locator('.rl-ballon').count() and n < 8:
        n += 1; p.screenshot(path=f'{shots}/{naam}-{n}.png')
        print(naam, n, p.inner_text('.rl-ballon').replace('\n', ' | ')[:110])
        p.locator('.rl-ballon .knop').click(); p.wait_for_timeout(400)
    return n
doorloop('thuis')
p.locator('.levelrij').nth(N - 1).click()
doorloop('level')
p.wait_for_timeout(500)
print('na de rondleiding: level loopt:', p.locator('.levelkop').count() == 1, '| nog overlay:', p.locator('.rl-laag').count())
# opnieuw via Ik
p.locator('.levelkop .sluit').first.click(); p.wait_for_timeout(400)
k = p.locator('.dialoog-achter button', has_text=re.compile('Stop', re.I))
if k.count(): k.first.click(); p.wait_for_timeout(700)
p.locator('nav button', has_text='Ik').first.click(); p.wait_for_timeout(500)
p.get_by_role('button', name='Uitleg van de knoppen').click()
print('opnieuw stappen:', doorloop('opnieuw'))
