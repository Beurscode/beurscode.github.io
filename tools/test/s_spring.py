# Wie op 'Verder' tikt terwijl de begeleider nog praat, mag geen beeld missen: eerst verschijnt of beweegt het beeld, dan pas gaat de volgende tik verder.
# START=thuis LEVEL=13 AF=16 PROFROL=beheerder STEM=aan|uit SCENARIO=s_spring.py
STEM = os.environ.get('STEM', 'aan'); p.evaluate("(s) => localStorage.setItem('kdk-stil', s)", '1' if STEM == 'uit' else '0'); p.reload(); p.wait_for_timeout(1500)
p.locator('.levelrij').nth(N - 1).click(); p.wait_for_timeout(600)
p.get_by_role('button', name=re.compile('^(Start|Opnieuw beginnen)$')).first.click(); p.wait_for_timeout(700)
FASE = "()=>document.querySelectorAll('.levelkop .balkjes .aan').length"
for _ in range(14):
    if p.evaluate(FASE) >= 3: break
    p.locator('.vooruitknop').click(); p.wait_for_timeout(600)
p.evaluate("""()=>{window.B=new Map();let id=0;const f=()=>{const k=document.querySelector('.slot > *');if(k&&k.isConnected){const kn=k.querySelector('.speelknop');const verb=[...k.querySelectorAll('.vakje, .vergelijk-rij')].filter(x=>x.closest('.verborgen-zacht')).length;
 const r=B.get(k)||{t:k.querySelector('h3')?.textContent||k.className,start:!!kn,gespeeld:!kn,verborgen:verb,i:id++};if(kn&&!/Start/.test(kn.textContent))r.gespeeld=true;r.verborgen=verb;B.set(k,r)}requestAnimationFrame(f)};f();}""")
t0 = time.time(); tikken = 0
while time.time() - t0 < float(os.environ.get('SEC', '150')):
    if p.locator('.sim').count() or (p.evaluate(FASE) > 3 and p.locator('.optie').count()): break
    p.wait_for_timeout(1500) # ongeduldig: telkens tikken terwijl de stem nog praat
    p.evaluate("[...document.querySelectorAll('.slot .kaart button:not(.speelknop)')].find((b) => b.offsetParent && !b.disabled)?.click()")
    p.evaluate("document.querySelector('.knoppen .knop')?.click()"); tikken += 1
r = p.evaluate("[...B.values()]"); mis = [x['t'] for x in r if not x['gespeeld']]
print(f"level {N} stem {STEM} | {tikken} tikken | {len(r)} beelden | NIET GESPEELD {mis} | nog verborgen {[x['t'] for x in r if x['verborgen']]}")
