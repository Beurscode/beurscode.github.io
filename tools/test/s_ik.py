p.locator('nav button', has_text='Ik').first.click(); p.wait_for_timeout(800)
print('IK INPUTS:', p.evaluate("() => [...document.querySelectorAll('#app input, #app select')].map(e => e.id + ':' + e.type + ':' + (e.closest('form,div')?.innerText||'').slice(0,60).replace(/\\n/g,' '))"))
print('KNOPPEN:', [b_.inner_text().replace('\n',' ')[:40] for b_ in p.locator('#app button').all()][:30])
p.screenshot(path=f'{shots}/ik.png', full_page=True)
