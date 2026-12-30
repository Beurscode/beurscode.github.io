# Puntjes achter de zin enkel als er vanzelf nog tekst volgt; bij de laatste zin voor een rustpunt niet, daarna licht 'Verder' op. Bv. START=thuis LEVEL=1 SCENARIO=s_puntjes.py STEM=uit python3 aap.py
stil = os.environ.get('STEM', 'uit') == 'uit'
p.evaluate("(s) => localStorage.setItem('kdk-stil', s ? '1' : '0')", stil)
D = json.load(open(APP + f'/content/level{N}.json')); lijst = list(range(len(D['blokjes'])))
vorm = json.dumps([[b_['vragen'], b_.get('extra') or []] for b_ in D['blokjes']], separators=(',', ':'), ensure_ascii=False)
p.evaluate("([k, vorm, lijst]) => localStorage.setItem(k, JSON.stringify({ vorm, tijd: Date.now(), pogingen: {}, punt: { f: 'blok', lijst, i: 1 }, st: { foutBlokjes: [], basisJuist: 0, basisTotaal: 0, extraJuist: 0, extraTotaal: 0, reeks: 0, herhaling: false, herhalingen: 0 } }))", [f'kdk-bezig-{UID}-{N}', vorm, lijst])
p.goto(f'http://127.0.0.1:{PORT}/index.html'); p.wait_for_timeout(1000)
p.locator('.levelrij').nth(N - 1).click(); p.wait_for_timeout(500); p.get_by_role('button', name='Verdergaan').click()
stand = lambda: p.evaluate("""(()=>({zin:document.querySelectorAll('.ballon .zin').length,punt:!!document.querySelector('.puntjes'),licht:!!document.querySelector('.knoppen .knop.wenkt')}))()""")
gezien = []
for t in range(int(os.environ.get('STAPPEN', '160'))):
    s_ = stand()
    if s_ not in gezien: gezien.append(s_); p.screenshot(path=f'{shots}/p{len(gezien)}.png')
    assert not (s_['punt'] and s_['licht']), s_
    if s_['licht']: break
    p.wait_for_timeout(400)
laatste = [g for g in gezien if g['zin'] == gezien[-1]['zin']]
assert gezien[-1]['licht'] and any(g['punt'] for g in gezien) and not any(g['punt'] for g in laatste), gezien
print('level', N, 'stem', 'uit' if stil else 'aan', gezien)
