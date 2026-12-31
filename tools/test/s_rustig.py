# Een rustige speler met de stem aan: luistert elke zin uit en tikt pas als 'Verder' oplicht of als het in de simulatie stil is.
# De andere tests tikken binnen een fractie van een seconde door en merken dus niet dat een zin afgekapt wordt. Deze test meet:
#   AFGEKAPT  de stem stopt voor het einde van een zin zonder dat de speler tikte
#   TE SNEL   nieuwe tekst binnen 3 seconden na een animatie, zonder tik
#   VAST      stem stil, niets beweegt en 'Verder' licht niet op (les), langer dan 12 seconden
# START=thuis LEVEL=5 AF=16 SEED=1 SCENARIO=s_rustig.py   (duurt zolang als het level: 3 tot 8 minuten)
D = json.load(open(APP + f'/content/level{N}.json')); alle = {v['vraag']: v for v in D['vragen'].values()}
MEET = """() => { if (window.R) return; const R = window.R = { tik: 0, kap: [], snel: [], speelt: false, zin: 0, animEinde: 0 };
  addEventListener('pointerdown', () => { R.tik = performance.now(); }, true); addEventListener('click', () => { R.tik = performance.now(); }, true); addEventListener('input', () => { R.tik = performance.now(); }, true);
  const P = HTMLMediaElement.prototype, pauze = P.pause, speel = P.play;
  P.play = function () { R.el = this; return speel.call(this); };
  P.pause = function () { if (!this.paused && !this.ended && this.duration && this.currentTime < this.duration - 0.35 && performance.now() - R.tik > 700)
      R.kap.push([(this.src.split('/').pop()), +this.currentTime.toFixed(1), +this.duration.toFixed(1)]); return pauze.call(this); };
  let kijk = false; setInterval(() => { const k = !!document.querySelector('.kijk'); if (kijk && !k) R.animEinde = performance.now(); kijk = k;
    const z = document.querySelectorAll('.ballon .zin').length; if (z > R.zin && R.animEinde > R.tik && performance.now() - R.animEinde < 3000) R.snel.push(document.querySelector('.ballon .zin:last-child').innerText.slice(0, 40)); R.zin = z; }, 60); }"""
stand = lambda: p.evaluate("() => ({ praat: !!(R.el && !R.el.paused && !R.el.ended && R.el.getAttribute('src')), licht: !!document.querySelector('.knoppen .knop.wenkt'), kijk: !!document.querySelector('.kijk'), sim: !!document.querySelector('.slot .sim'), zin: document.querySelectorAll('.ballon .zin').length })")
verder = lambda: p.locator('.knoppen').get_by_role('button', name=re.compile('^Verder')).first.click()
p.evaluate("localStorage.setItem('kdk-stil','0')"); p.evaluate(MEET)
rij_ = p.locator('.levelrij').nth(N - 1); rij_.click(); p.wait_for_timeout(500); p.get_by_role('button', name=re.compile('^(Start|Opnieuw beginnen)$')).first.click()
stil_sinds = time.time(); simtikken = 0; vast = []; gewisseld = False; t0 = time.time(); zinnen = 0; vorigezin = 0
while time.time() - t0 < float(os.environ.get('SEC', '520')):
    p.wait_for_timeout(150); s_ = stand()
    if s_['zin'] != vorigezin: zinnen += s_['zin'] > vorigezin; vorigezin = s_['zin']; stil_sinds = time.time()
    if s_['praat'] or s_['kijk']: stil_sinds = time.time()
    if p.get_by_role('button', name='Naar het getal').count(): break
    if p.locator('.slot .opties .optie:not([disabled])').count():  # vragen: gewoon juist antwoorden
        tekst = p.inner_text('.ballon').replace('\xa0', ' '); v = next((alle[q] for q in alle if q in tekst), None)
        (p.locator('.optie', has_text=v['opties'][v['juist']]) if v else p.locator('.slot .optie')).first.click()
        c = p.locator('.knoppen').get_by_role('button', name='Controleer')
        if c.count(): c.click(); p.wait_for_timeout(250); verder()
        p.wait_for_timeout(250); stil_sinds = time.time(); continue
    if not gewisseld and s_['praat'] and zinnen >= 4 and not s_['sim']:  # één keer de stem uit en weer aan, midden in een zin
        gewisseld = True; p.wait_for_timeout(900); p.locator('.stemknop').click(); p.wait_for_timeout(900); p.locator('.stemknop').click(); stil_sinds = time.time(); continue
    stil = time.time() - stil_sinds
    if s_['sim'] and stil > 1.2:
        kn = p.locator('.sim button:visible:not([disabled]):not(.sluit-info)').all(); kn = [k for k in kn if '↻' not in k.inner_text()]
        wenk = [k for k in kn if 'wenkt' in (k.get_attribute('class') or '')]; sch = p.locator('.sim input[type=range]:visible').all()
        plus = p.locator('.sim button[aria-label="Limiet hoger"]:not([disabled])')  # de broker: ook eens een limiet die wel lukt
        if plus.count() and simtikken % 3 == 2:
            for _ in range(8): plus.click()
        if simtikken < 26 and (kn or sch):
            simtikken += 1
            if sch and (not kn or rnd.random() < 0.6): sch[rnd.randrange(len(sch))].evaluate("(r, f) => { r.value = +r.min + f * (r.max - r.min); r.dispatchEvent(new Event('input', { bubbles: true })); }", rnd.random())
            else: rnd.choice(wenk if wenk and rnd.random() < 0.5 else kn).click()
            stil_sinds = time.time() - 0.2; continue
        if s_['licht'] or simtikken >= 26 or stil > 4: verder(); stil_sinds = time.time(); continue
    elif not s_['sim'] and s_['licht'] and stil > 0.3:
        keuze = p.locator('.slot .kaart button:visible:not(.speelknop):not(.marker):not([disabled])')
        if keuze.count() and p.evaluate("!!document.querySelector('.slot .kaart .keuzeknoppen')") and stil < 1: keuze.first.click(); p.wait_for_timeout(1500); stil_sinds = time.time() - 1.1; continue
        verder(); stil_sinds = time.time(); continue
    if stil > 12: vast.append(p.inner_text('.ballon')[-70:].replace('\n', ' ')); p.screenshot(path=f'{shots}/vast{len(vast)}.png'); verder(); stil_sinds = time.time()
R_ = p.evaluate('({ kap: R.kap, snel: R.snel })'); af_ = p.get_by_role('button', name='Naar het getal').count() > 0
print('level', N, '| klaar', af_, '| zinnen', zinnen, '| simtikken', simtikken, '| AFGEKAPT', R_['kap'], '| TE SNEL', R_['snel'], '| VAST', vast)
assert af_ and not R_['kap'] and not R_['snel'] and not vast
