# Kijkmomenten: tijdens een animatie geen puntjes, geen nieuwe tekst en geen oplichtende knop. Meet per animatie hoelang ze duurt.
# START=thuis LEVEL=5 AF=16 STEM=uit SCENARIO=s_kijk.py
# De leestijd is hier bijna nul, zodat de test snel gaat; de animaties lopen op gewone snelheid.
p.context.route('**/js/level.js', lambda r: r.fulfill(status=200, content_type='text/javascript', body=open(APP + '/js/level.js').read().replace('Math.max(2500, ', 'Math.min(300, ')))
p.evaluate("navigator.serviceWorker?.getRegistrations().then((r) => Promise.all(r.map((x) => x.unregister())))"); p.wait_for_timeout(300)
exec(open('s_puntjes.py').read().split('stand = lambda')[0].replace('i: 1', 'i: 0'))
p.evaluate("""()=>{ window.L=[]; let v=''; setInterval(()=>{ const b=document.querySelector('.ballon'); if(!b||!document.querySelector('.levelkop')) return;
  const s=JSON.stringify([document.querySelector('.slot h3')?.textContent||'', b.querySelectorAll('.zin').length, !!document.querySelector('.kijk'), !!document.querySelector('.puntjes'), !!document.querySelector('.knoppen .knop.wenkt')]);
  if(s!==v){v=s;L.push([Math.round(performance.now()),...JSON.parse(s)]);} },50); }""")
eind = time.time() + int(os.environ.get('WACHT_S', '60'))
while time.time() < eind:
    if p.locator('.optie, .sim').count(): break
    if p.locator('.kijk').count() and not os.path.exists(f'{shots}/kijk.png'): p.screenshot(path=f'{shots}/kijk.png')
    if p.locator('.knoppen .knop.wenkt').count():
        p.evaluate("[...document.querySelectorAll('.slot .kaart button:not(.speelknop)')].find((b) => b.offsetParent && !b.disabled)?.click()")  # een keuzebeeld
        p.wait_for_timeout(250); p.evaluate("[...document.querySelectorAll('.knoppen .knop')].find((b) => b.offsetParent)?.click()")
    p.wait_for_timeout(150)
log = p.evaluate('L')
fout_ = [r for r in log if r[3] and (r[4] or r[5])]
# Na elke animatie licht 'Verder' op en komt er geen nieuwe zin zonder tik.
rust_ = [any(v[5] for v in log[j + 1:j + 4] if v[2] == r[2]) for j, r in enumerate(log[:-1]) if r[3] and not log[j + 1][3]]
print('level', N, 'stem', 'uit' if stil else 'aan', '| animaties', len(rust_), '| rust erna', sum(rust_), '| fouten', fout_)
assert not fout_ and all(rust_), log
