# Wat vanzelf gebeurt in een simulatie, onderbreekt de begeleider niet, en een filmpje begint pas na de startzin (of na een tik op Start).
# START=thuis LEVEL=5 AF=16 SCENARIO=s_simstem.py   (level 5 of 9)
D = json.load(open(APP + f'/content/level{N}.json'))
vorm = json.dumps([[b_['vragen'], b_.get('extra') or []] for b_ in D['blokjes']], separators=(',', ':'), ensure_ascii=False)
def naarSim(stil):
    p.evaluate("([k, vorm, s]) => { localStorage.setItem('kdk-stil', s ? '1' : '0'); localStorage.setItem(k, JSON.stringify({ vorm, tijd: Date.now(), pogingen: {}, punt: { f: 'sim' }, st: { foutBlokjes: [], basisJuist: 0, basisTotaal: 0, reeks: 0, herhaling: false, herhalingen: 0 } })); }", [f'kdk-bezig-{UID}-{N}', vorm, stil])
    p.goto(f'http://127.0.0.1:{PORT}/index.html'); p.wait_for_timeout(1000)
    p.locator('.levelrij').nth(N - 1).click(); p.wait_for_timeout(400); p.get_by_role('button', name='Verdergaan').click(); p.wait_for_timeout(600)
start_ = lambda: p.locator('.sim').get_by_role('button', name='▶ Start').count()
zinnen_ = lambda: p.locator('.ballon .zin').count()
# 1. Stem aan: het filmpje wacht op de begeleider.
naarSim(False); p.wait_for_timeout(3000); assert start_(), 'filmpje begon tijdens de startzin'
t0 = time.time()
while start_() and time.time() - t0 < 25: p.wait_for_timeout(200)
assert not start_(), 'filmpje begon niet na de startzin'; print('stem aan: begint na', round(time.time() - t0 + 3.6, 1), 's')
# 2. Stem halverwege uit: dan geldt de leestijd.
naarSim(False); p.wait_for_timeout(2000); p.locator('.stemknop').click(); t0 = time.time()
while start_() and time.time() - t0 < 40: p.wait_for_timeout(200)
assert not start_(), 'filmpje blijft hangen na stem uit'; print('stem uit halverwege: begint na', round(time.time() - t0, 1), 's')
# 3. Stem uit, dan aan: blijft niet hangen.
naarSim(True); p.wait_for_timeout(1500); p.locator('.stemknop').click(); t0 = time.time()
while start_() and time.time() - t0 < 40: p.wait_for_timeout(200)
assert not start_(), 'filmpje blijft hangen na stem aan'; print('stem aan halverwege: begint na', round(time.time() - t0, 1), 's')
# 4. Meteen Start tikken: de film loopt, de zin loopt door en de volgende komt pas als hij uit is.
naarSim(False); p.wait_for_timeout(500); p.locator('.sim').get_by_role('button', name='▶ Start').click(); p.wait_for_timeout(5000)
print('na 5 s zinnen:', zinnen_()); assert zinnen_() == 1 and not start_()
t0 = time.time()
while zinnen_() < 2 and time.time() - t0 < 20: p.wait_for_timeout(200)
assert zinnen_() == 2; print('tweede zin na', round(time.time() - t0 + 5.5, 1), 's')
# 5. Meteen Verder: geen fout, tweede Verder gaat door.
naarSim(False); p.locator('.knoppen').get_by_role('button', name='Verder').click(); p.wait_for_timeout(1500)
if zinnen_() == 2: p.locator('.knoppen').get_by_role('button', name='Verder').click(); p.wait_for_timeout(800)
assert not p.locator('.sim').count(); print('KLAAR')
