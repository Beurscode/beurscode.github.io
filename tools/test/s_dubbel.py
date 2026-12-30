# Scenario: dubbel tikken op Verder na een terugblikvraag, en dubbel op het kruisje
def klik_verder_tot_vraag(max=60):
    for _ in range(max):
        if p.locator('.slot .opties .optie').count(): return True
        b_ = p.locator('.knoppen button:not([disabled])')
        if b_.count(): b_.first.click(); 
        p.wait_for_timeout(500)
    return False
p.get_by_role('button', name='Start', exact=True).click(); p.wait_for_timeout(800)
ok = klik_verder_tot_vraag()
print('VRAAG GEVONDEN', ok)
v1 = p.inner_text('.ballon').replace('\xa0', ' ')[:60]
p.locator('.slot .optie').first.click(); p.locator('.knoppen').get_by_role('button', name='Controleer').click(); p.wait_for_timeout(400)
voor = len([a for a in db['antwoorden'] if a.get('soort') == 'terugblik'])
p.evaluate("() => { const b = [...document.querySelectorAll('.knoppen button')].find(x => x.innerText.trim() === 'Verder'); b.click(); b.click(); }")
p.wait_for_timeout(900)
na = len([a for a in db['antwoorden'] if a.get('soort') == 'terugblik'])
v2 = p.inner_text('.ballon').replace('\xa0', ' ')[:60]
heeftOpties = p.locator('.slot .opties .optie').count()
print('ANTWOORDEN TERUGBLIK voor/na:', voor, na, '| volgende scherm heeft opties:', heeftOpties, '| ballon:', v2)
p.screenshot(path=f'{shots}/dubbel-verder.png')
# Dubbel op het kruisje, dan Doorgaan: de stem moet weer verder gaan
p.wait_for_timeout(300)
x = p.locator('.levelkop button').first
p.evaluate("() => { const b = document.querySelector('.levelkop button'); b.click(); b.click(); }"); p.wait_for_timeout(400)
print('DIALOGEN NA DUBBEL KRUISJE:', p.locator('.dialoog-achter').count())
p.locator('.dialoog').get_by_role('button', name='Doorgaan').click(); p.wait_for_timeout(600)
print('DIALOGEN NA DOORGAAN:', p.locator('.dialoog-achter').count(), '| spreekknop:', p.locator('.spreekknop').first.get_attribute('class'))
