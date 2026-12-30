p.locator('nav button', has_text='Ik').first.click(); p.wait_for_timeout(600)
p.get_by_role('button', name='Privacy').click(); p.wait_for_timeout(500)
t = p.locator('.venster-achter').inner_text()
print('PRIVACY BEVAT nieuwe tekst:', 'schuilnaam' in t, '| oude zin weg:', 'maken er geen profiel van' not in t)
