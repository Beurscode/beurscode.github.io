p.get_by_role('button', name='Uitleg van de knoppen').click(); p.wait_for_timeout(700)
p.screenshot(path=f'{shots}/knoppen.png', full_page=True)
p.get_by_role('button', name='Terug', exact=True).click(); p.wait_for_timeout(500)
print('terug op Ik:', p.get_by_role('button', name='Uitleg van de knoppen').count() == 1)
