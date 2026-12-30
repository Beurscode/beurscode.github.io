p2 = ctx.new_page(); f2 = []
p2.on('pageerror', lambda e: f2.append(str(e)[:200]))
p2.goto(f'http://127.0.0.1:{PORT}/index.html'); p2.wait_for_timeout(1500)
p2.locator('.levelrij').nth(N - 1).click(); p2.wait_for_timeout(600)
p.get_by_role('button', name='Start', exact=True).click(); p2.get_by_role('button', name='Start', exact=True).click()
for _ in range(15):
    for pg in (p, p2):
        b_ = pg.locator('.knoppen button:not([disabled])')
        if pg.locator('.slot .opties .optie').count() and not pg.locator('.knoppen').get_by_role('button', name='Controleer').count() and not b_.count():
            pg.locator('.slot .optie').first.click()
        elif pg.locator('.slot .opties .optie').count() and pg.locator('.knoppen').get_by_role('button', name='Controleer').count():
            pg.locator('.slot .optie').first.click(); pg.locator('.knoppen').get_by_role('button', name='Controleer').click()
        elif b_.count(): b_.first.click()
        pg.wait_for_timeout(250)
print('TAB1:', p.inner_text('.levelkop')[:30].replace('\n',' '), '| TAB2:', p2.inner_text('.levelkop')[:30].replace('\n',' '), '| fouten tab2:', f2)
