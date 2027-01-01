# De uitnodigingsmail: klaarzetten, annuleren, opnieuw, fout, en de oude knop zolang uitnodigingsmail.sql niet uitgevoerd is.
# START=ik SCENARIO=s_uitnodigingsmail.py PROFROL=beheerder VW=320 VH=568 python3 aap.py
def open_beheer():
    p.reload(); p.wait_for_timeout(1500)
    p.locator('nav button', has_text='Ik').first.click(); p.wait_for_timeout(700)
    p.get_by_role('button', name='Beheer').click(); p.wait_for_timeout(1500)
u = db['uitnodigingen'][0]; u['geldig_tot'] = '2099-01-30T00:00:00Z'
open_beheer()
assert p.locator('a', has_text='Mail versturen').get_attribute('href').startswith('mailto:'); print('ZONDER SQL: oude knop OK')
u.update({'mail_gevraagd_op': None, 'mail_onderwerp': None, 'mail_tekst': None, 'mail_fout': None}); open_beheer()
knop = lambda naam: p.get_by_role('button', name=naam, exact=True)
knop('Mail versturen').click(); p.wait_for_timeout(300)
t = p.locator('.dialoog').inner_text(); assert 'ouder@x.be' in t and 'uitnodiging=abc123def' in t and 'Vriendelijke groeten' in t; print('VOLLEDIGE MAIL GETOOND OK'); bx = p.locator('.dialoog').bounding_box(); assert bx['y'] >= 0 and bx['y'] + bx['height'] <= VH; p.screenshot(path=f'{shots}/mail-vraag.png')
p.locator('.dialoog').get_by_role('button', name='Annuleren').click(); p.wait_for_timeout(300)
assert not u['mail_gevraagd_op']
knop('Mail versturen').click(); p.wait_for_timeout(300)
p.locator('.dialoog').get_by_role('button', name='Versturen').click(); p.wait_for_timeout(900)
assert u['mail_gevraagd_op'] and u['mail_tekst'].split('\n')[0] in t and 'uitnodiging=abc123def' in u['mail_tekst'] and u['mail_onderwerp'] and not u.get('verstuurd_op'); print('KLAARGEZET OK')
knop('Niet versturen').scroll_into_view_if_needed(); p.screenshot(path=f'{shots}/mail-klaar.png')
knop('Niet versturen').click(); p.wait_for_timeout(900)
assert u['mail_gevraagd_op'] is None and u['mail_tekst'] is None; print('GEANNULEERD OK')
u['mail_fout'] = 'onzeker'; open_beheer(); assert p.get_by_text('Het versturen liep mis').count() == 1
knop('Mail versturen').scroll_into_view_if_needed(); p.screenshot(path=f'{shots}/mail-fout.png'); print('FOUTMELDING OK')
u.update({'mail_fout': None, 'verstuurd_op': '2027-01-01T20:00:00Z'}); open_beheer()
assert knop('Opnieuw versturen').count() == 1; print('VERSTUURD OK')
