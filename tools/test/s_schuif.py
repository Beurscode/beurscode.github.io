# De tekst staat stil terwijl de stem leest en schuift enkel in korte, rustige stappen; de regel die voorgelezen wordt blijft in beeld.
# START=thuis LEVEL=16 AF=16 PROFROL=beheerder SEC=75 SCENARIO=s_schuif.py   (met de echte stemmen: app/ met de audio van gh-pages)
p.evaluate("localStorage.setItem('kdk-stil','0')")
p.locator('.levelrij').nth(N - 1).click(); p.wait_for_timeout(600)
p.get_by_role('button', name=re.compile('^(Start|Opnieuw beginnen)$')).first.click(); p.wait_for_timeout(700)
for _ in range(12):
    if p.evaluate("()=>document.querySelectorAll('.levelkop .balkjes .aan').length") >= 3: break
    p.locator('.vooruitknop').click(); p.wait_for_timeout(600)
p.evaluate("""()=>{window.M={};let vorig=null,kv='',beweeg=false;const f=()=>{const b=document.querySelector('.ballon');const z=b?.querySelector('.zin:last-child');
 if(z&&document.querySelector('.begeleider.praat')){const k=b.querySelectorAll('.zin').length+':'+z.textContent.slice(0,34);const m=M[k]||={n:0,beweegt:0,stappen:0,terug:0,buiten:0};const a=[...__media].find(x=>x.getAttribute('src'));const t=a?.currentTime||0;
 const y=-z.getBoundingClientRect().top;m.n++;if(k===kv&&vorig!==null){const d=y-vorig;if(Math.abs(d)>0.02){m.beweegt++;if(!beweeg)m.stappen++;beweeg=true;if(d<-0.3)m.terug++}else beweeg=false}
 const r=z.getBoundingClientRect(),c=b.getBoundingClientRect(),s=r.top+Math.min(1,t/(a?.duration||1))*r.height;if(t>1&&(s<c.top-2||s>c.bottom+2))m.buiten++;
 vorig=y;kv=k}else vorig=null;requestAnimationFrame(f)};f();}""")
t0 = time.time(); foto = 0
while time.time() - t0 < float(os.environ.get('SEC', '75')):
    if p.locator('.knoppen .knop.wenkt').count(): p.evaluate("document.querySelector('.knoppen .knop.wenkt').click()")
    if foto < 4 and time.time() - t0 > 6 + foto * 7: foto += 1; p.screenshot(path=f'{shots}/s{foto}.png')
    p.wait_for_timeout(300)
for k, m in p.evaluate('M').items():
    print(f"L{N} {VW}x{VH} {k!r}: {m['stappen']} stappen, {100 * m['beweegt'] // max(1, m['n'])}% van de tijd in beweging, terug {m['terug']}, regel buiten beeld {m['buiten']} van {m['n']}")
