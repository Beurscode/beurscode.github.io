# De begeleider mag de uitleg bij een simulatie maar één keer zeggen, met de stem aan én uit.
# START=level LEVEL=1 STEM=uit|aan SCENARIO=s_simherhaal.py
stil = os.environ.get('STEM', 'uit') == 'uit'
p.evaluate("(s) => localStorage.setItem('kdk-stil', s ? '1' : '0')", stil)
D = json.load(open(APP + f'/content/level{N}.json'))
vorm = json.dumps([[b_['vragen'], b_.get('extra') or []] for b_ in D['blokjes']], separators=(',', ':'), ensure_ascii=False)
p.evaluate("([k, vorm]) => localStorage.setItem(k, JSON.stringify({ vorm, tijd: Date.now(), pogingen: {}, punt: { f: 'sim' }, st: { foutBlokjes: [], basisJuist: 0, basisTotaal: 0, extraJuist: 0, extraTotaal: 0, reeks: 0, herhaling: false, herhalingen: 0 } }))", [f'kdk-bezig-{UID}-{N}', vorm])
p.goto(f'http://127.0.0.1:{PORT}/index.html'); p.wait_for_timeout(1000)
p.locator('.levelrij').nth(N - 1).click(); p.wait_for_timeout(500); p.get_by_role('button', name='Verdergaan').click()
tel_ = lambda: p.locator('.ballon .zin').count()
p.wait_for_timeout(6000 if stil else int(os.environ.get('WACHT_S', '45')) * 1000); a_ = tel_()
p.locator('.knoppen button', has_text='Verder').first.click(); p.wait_for_timeout(5000 if stil else 25000); b_ = tel_()
p.screenshot(path=f'{shots}/sim.png'); print('level', N, 'stem', 'uit' if stil else 'aan', '| zinnen na de uitleg:', a_, '| na Verder:', b_)
assert a_ <= 2 and b_ <= a_ + 1, 'de tekst herhaalt zich'
