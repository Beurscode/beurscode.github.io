# Speelt één level volledig door als beheerder (vorige levels al afgewerkt). Gebruik: LEVEL=5 python3 run_level.py
import json, re, sys, threading, http.server, socketserver, functools, os, time, glob
from playwright.sync_api import sync_playwright
APP = '/home/claude/beleggingsapp/app'; PORT = int(os.environ.get('POORT', '8772'))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(Q, directory=APP))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
N = int(os.environ.get('LEVEL', '2')); VW = int(os.environ.get('VW', '375')); VH = int(os.environ.get('VH', '667'))
UID = '11111111-1111-1111-1111-111111111111'
GET = [38,71,12,55,23,90,14,67,45,31,82,19,60,27,73,48]
db = {'profielen': [{'id': UID, 'rol': os.environ.get('PROFROL','beheerder'), 'weergavenaam': None, 'niveau': os.environ.get('NIVEAU','basis'), 'thema': os.environ.get('THEMA','goud'), 'begeleider': 'vrouw', 'begeleider_naam': 'Noor', 'onboarding_klaar': True}],
  'voortgang': [{'speler': UID, 'level': k, 'sterren': 3, 'basis_juist': 5, 'basis_totaal': 5, 'extra_juist': 0, 'extra_totaal': 0, 'herhalingen': 0, 'afgewerkt': True} for k in range(1, N)],
  'antwoorden': [], 'gebeurtenissen': [], 'kaartjes': [], 'push_toestellen': [], 'push_sleutel': [], 'gezin_leden': [], 'uitnodigingen': [], 'code': [{'speler': UID, 'level': k, 'getal': GET[k-1], 'gekraakt': k < N} for k in range(1,17)]}
if os.environ.get('VANDAAG'):  # zoveel vorige levels vandaag afgewerkt (dagelimiet testen)
    import datetime as _dt
    for v in db['voortgang'][-int(os.environ['VANDAAG']):]: v['afgewerkt_op'] = _dt.datetime.now(_dt.timezone.utc).isoformat()
if os.environ.get('KAARTJE'):  # persoonlijk kaartje met een korte opname (aftiteling testen)
    import base64, io, math, struct, wave
    buf = io.BytesIO(); w = wave.open(buf, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000)
    w.writeframes(b''.join(struct.pack('<h', int(3000 * math.sin(2 * math.pi * 440 * i / 8000))) for i in range(8000 * int(os.environ.get('SEC', '8')))))
    w.close()
    tekst = 'Dag Lotte,\n\nGelukkig Nieuwjaar! Dit jaar krijg je van ons een cadeau dat je niet in één keer kan openmaken.\n\nMama en papa vinden het belangrijk dat je weet wat beleggen is en hoe het werkt. Een dik boek geven leek ons geen goed plan. Daarom heb ik deze app speciaal voor jou gemaakt.\n\nSpeel alle levels uit en kraak de code van de kluis. Daarin ligt een echt startkapitaal.\n\nHoeveel het is? Dat verklappen we lekker nog niet.\n\nKlaar? Let’s go!\n\nLiefs,\nmama en papa'
    db['kaartjes'] = [{'speler': UID, 'kaart': tekst, 'kluis': None, 'heeft_audio_kaart': True, 'heeft_audio_kluis': False, 'heeft_foto_kaart': False, 'heeft_foto_kluis': False,
                       'audio_kaart': 'data:audio/wav;base64,' + base64.b64encode(buf.getvalue()).decode()}]
if os.environ.get('SEED'):
    db['antwoorden'] = ([{'speler': UID, 'level': 2, 'vraag': 'L1-B1', 'soort': 'terugblik', 'juist': True}] * 3
        + [{'speler': UID, 'level': 4, 'vraag': 'L3-B1', 'soort': 'terugblik', 'juist': True}] * 2
        + [{'speler': UID, 'level': 5, 'vraag': 'L4-B1', 'soort': 'terugblik', 'juist': True}]
        + [{'speler': UID, 'level': 2, 'vraag': 'B3', 'soort': 'basis', 'juist': False}])
SB = 'https://hijzhdwcoybapwswkvws.supabase.co'
def handle(route):
    req = route.request; url = req.url; m = req.method
    if '/auth/v1/token' in url:
        return route.fulfill(status=200, content_type='application/json', body=json.dumps({'access_token': 'x.eyJzdWIiOiIxIn0.y', 'token_type': 'bearer', 'expires_in': 3600, 'expires_at': int(time.time())+3600, 'refresh_token': 'r', 'user': {'id': UID, 'email': 'b@x.be', 'aud': 'authenticated', 'role': 'authenticated', 'user_metadata': {'voornaam': os.environ.get('VOORNAAM', 'Lotte'), 'geboortejaar': int(os.environ.get('GEBOORTEJAAR', '2013')), **({'rol': os.environ['ROL']} if os.environ.get('ROL') else {})}}}))
    if '/auth/v1/' in url: return route.fulfill(status=200, content_type='application/json', body='{}')
    mm = re.search(r'/rest/v1/(rpc/)?(\w+)', url); tbl = mm.group(2)
    if mm.group(1): return route.fulfill(status=200, content_type='application/json', body='null')
    rows = db.setdefault(tbl, [])
    if m == 'GET':
        out = rows
        if tbl == 'code': out = [r for r in rows if r['level'] in {v['level'] for v in db['voortgang'] if v.get('afgewerkt')}]
        if 'vnd.pgrst.object' in req.headers.get('accept',''): return route.fulfill(status=200, content_type='application/json', body=json.dumps(out[0] if out else None))
        return route.fulfill(status=200, content_type='application/json', body=json.dumps(out))
    body = json.loads(req.post_data or 'null')
    if m == 'POST':
        for it in (body if isinstance(body, list) else [body]):
            if tbl == 'voortgang': db['voortgang'] = [v for v in db['voortgang'] if v['level'] != it['level']] + [it]
            else: db.setdefault(tbl, []).append(it)
        return route.fulfill(status=201, content_type='application/json', body='[]')
    if m == 'PATCH':
        if tbl == 'code':
            lv = int(re.search(r'level=eq\.(\d+)', url).group(1))
            for r in db['code']:
                if r['level'] == lv: r.update(body)
        return route.fulfill(status=204, body='')
    route.fulfill(status=200, body='[]')
alle = {}
for f in glob.glob(APP + '/content/level*.json'):
    if 'levels.json' in f or 'bonuslevels' in f: continue
    for c, v in json.load(open(f))['vragen'].items(): alle[v['vraag']] = v
shots = f'/home/claude/test/shots{N}' + os.environ.get('NAAM', ''); os.system(f'rm -rf {shots}'); os.makedirs(shots)
errors, overloop = [], []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    ctx = b.new_context(viewport={'width': VW, 'height': VH}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme=os.environ.get('KLEUR','light'))
    ctx.add_init_script("localStorage.setItem('kdk-rondleiding-thuis','1');localStorage.setItem('kdk-rondleiding-level','1');localStorage.setItem('sb-hijzhdwcoybapwswkvws-auth-token', JSON.stringify({access_token:'x.eyJzdWIiOiIxIn0.y',token_type:'bearer',expires_in:3600,expires_at:Math.floor(Date.now()/1000)+3600,refresh_token:'r',user:{id:'%s',email:'b@x.be',aud:'authenticated',role:'authenticated',user_metadata:{voornaam:'%s',geboortejaar:%s}}}));" % (UID, os.environ.get('VOORNAAM','Lotte'), os.environ.get('GEBOORTEJAAR','2013')))
    ctx.route(SB + '/**', handle); ctx.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, body=''))
    p = ctx.new_page()
    p.on('pageerror', lambda e: errors.append('PAGEERROR ' + str(e)))
    p.on('console', lambda m: m.type == 'error' and '404' not in m.text and errors.append(m.text))
    p.on('dialog', lambda d: d.accept())
    n = [0]
    def check(naam):
        r = p.evaluate("""() => { const d = document.scrollingElement; const s = document.querySelector('.slot-inhoud'); const b = document.querySelector('.knoppen');
          return { over: d.scrollHeight - innerHeight, schaal: s ? s.style.transform : '', knopOnder: b ? Math.round(b.getBoundingClientRect().bottom - innerHeight) : null, scrolt: !!document.querySelector('.slot.scrolt') }; }""")
        if r['over'] > 1 or (r['knopOnder'] or 0) > 0 or r['scrolt'] or ('scale(0.6' in r['schaal']): overloop.append((naam, r))
    def shot(naam):
        n[0] += 1; p.wait_for_timeout(250); check(naam); p.screenshot(path=f'{shots}/{n[0]:02d}-{naam}.png')
    p.goto(f'http://127.0.0.1:{PORT}/index.html' + os.environ.get('ZOEK', '')); p.wait_for_timeout(1000)
    if p.locator('#email').count():
        p.fill('#email', 'b@x.be'); p.fill('#ww', 'geheim'); p.get_by_role('button', name='Inloggen').click(); p.wait_for_timeout(1200)
    p.get_by_role('button', name=re.compile(f'^{N} ')).first.click() if False else None
    if os.environ.get('KAARTJE'):
        shot('kaartje'); p.locator('.luister-knop').click(); p.wait_for_timeout(int(os.environ.get('SEC','8'))*450); shot('kaartje-midden')
        if os.environ.get('VERBORGEN'):
            p.evaluate("() => { Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true }); document.dispatchEvent(new Event('visibilitychange')); }")
            p.wait_for_timeout(500); print('KNOP NA VERBERGEN:', p.locator('.luister-knop').inner_text().replace(chr(10), ' '))
            p.evaluate("() => { Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true }); }")
            p.locator('.luister-knop').click(); p.wait_for_timeout(1500); print('KNOP NA HERVATTEN:', p.locator('.luister-knop').inner_text().replace(chr(10), ' '))
            p.wait_for_timeout(int(os.environ.get('SEC','8'))*700); print('KNOP OP HET EINDE:', p.locator('.luister-knop').inner_text().replace(chr(10), ' '), '| letsgo zichtbaar:', p.get_by_role('button', name=re.compile('Let')).is_visible()); b.close(); httpd.shutdown(); sys.exit()
        p.wait_for_timeout(int(os.environ.get('SEC','8'))*700); shot('kaartje-einde'); b.close(); print('FOUTEN:', errors[:8]); httpd.shutdown(); sys.exit()
    if os.environ.get('ALLEENTHUIS'):
        shot('thuis'); b.close(); print('FOUTEN:', errors[:8]); httpd.shutdown(); sys.exit()
    if p.locator('.tevreden').count(): p.get_by_role('button', name='Overslaan').click(); p.wait_for_timeout(500)  # smileyvraag na de eindtest
    rijen = p.locator('.levelrij'); rijen.nth(N - 1 if N < 100 else 18 + N - 101).click(); p.wait_for_timeout(600)
    if os.environ.get('COACHTEST'):
        p.wait_for_timeout(1500)
        p.evaluate("() => { Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true }); document.dispatchEvent(new Event('visibilitychange')); }")
        p.wait_for_timeout(400); print('KNOP NA VERBERGEN:', p.locator('.spreekknop').first.get_attribute('aria-label'), p.locator('.spreekknop').first.get_attribute('class'))
        p.evaluate("() => { Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true }); }")
        p.locator('.spreekknop').first.click(); p.wait_for_timeout(800)
        print('KNOP NA HERVATTEN:', p.locator('.spreekknop').first.get_attribute('aria-label'), p.locator('.spreekknop').first.get_attribute('class'), '| src:', p.evaluate("() => [...document.querySelectorAll('audio')].length"))
        b.close(); print('FOUTEN:', errors[:8]); httpd.shutdown(); sys.exit()
    shot('start'); p.get_by_role('button', name='Start', exact=True).click(); p.wait_for_timeout(500)
    stappen = 0; vorige_beeld = None
    if os.environ.get('STOPTEST'):
        p.wait_for_timeout(800); p.locator('.levelkop button').first.click(); p.wait_for_timeout(400); shot('stopvraag')
        print('DIALOOG:', p.inner_text('.dialoog'))
        p.get_by_role('button', name='Doorgaan').click(); p.wait_for_timeout(300); print('NA_ANNULEREN_DIALOOG', p.locator('.dialoog').count())
        p.locator('.levelkop button').first.click(); p.wait_for_timeout(300); p.locator('.dialoog').get_by_role('button', name='Stoppen').click(); p.wait_for_timeout(800)
        print('THUIS', p.locator('.levelrij').count() > 0); shot('thuis'); b.close(); print('FOUTEN:', errors[:8]); httpd.shutdown(); sys.exit()
    while stappen < 260:
        stappen += 1
        txt = p.inner_text('#app')
        if p.locator('.slot .opties .optie').count() and p.locator('.knoppen').get_by_role('button', name='Controleer').count():
            ballon = p.inner_text('.ballon').replace('\xa0', ' ')
            v = next((alle[q] for q in alle if q in ballon), None)
            if not v: print('vraag niet gevonden:', ballon[:100]); break
            p.locator('.optie', has_text=v['opties'][v['juist']]).first.click()
            p.locator('.knoppen').get_by_role('button', name='Controleer').click(); p.wait_for_timeout(200)
            if stappen < 40 and os.environ.get('VRAAGSHOTS'): shot('vraag')
            p.get_by_role('button', name='Verder', exact=True).click(); p.wait_for_timeout(200); continue
        if p.locator('.slot .opties .optie:not([disabled])').count() and not p.locator('.knoppen').get_by_role('button', name='Controleer').count():  # opwarmer van level 1
            p.locator('.slot .optie').first.click(); p.wait_for_timeout(300); continue
        if 'Naar het getal' in txt: shot('afsluiting'); p.get_by_role('button', name='Naar het getal').click(); p.wait_for_timeout(800); break
        if N > 100 and p.get_by_role('button', name='Naar het leerpad').count(): shot('afsluiting'); print('BONUS KLAAR'); p.get_by_role('button', name='Naar het leerpad').click(); p.wait_for_timeout(800); shot('leerpad'); break
        if p.locator('.slot .sim').count():
            shot('sim'); p.wait_for_timeout(1500)
            if p.locator('.kies-raster').count():
                for k in range(5): p.locator('.kies-knop').nth(k * 3).click()
                p.get_by_role('button', name='Speel 20 jaar af').click(); p.wait_for_timeout(400); print('KIES:', p.inner_text('.sim .melding'))
            if p.locator('.kies-les').count():
                for les, wie in [('humeur', 'Graham'), ('Lage kosten', 'Buffett'), ('hele markt', 'Bogle'), ('begrijpt', 'Lynch'), ('geduld', 'Burry')]:
                    p.locator('.kies-les', has_text=les).click(); p.locator('.sim .keuzeknoppen').get_by_role('button', name=wie, exact=True).click(); p.wait_for_timeout(150)
                print('WIE:', p.locator('.kies-les.juist').count())
            if p.locator('.sim input[type=range]').count() and N == 101:
                p.evaluate("(() => { const r = document.querySelector('.sim input[type=range]'); r.value = 4; r.dispatchEvent(new Event('input', {bubbles: true})); })()"); p.wait_for_timeout(300); print('HENDEL:', p.inner_text('.sim .vakje'))
            shot('sim-later')
        beeld = p.evaluate("(() => { const s = document.querySelector('.slot-inhoud'); return s ? s.innerText.slice(0, 40) : ''; })()")
        if beeld != vorige_beeld and not p.locator('.slot .sim').count():
            vorige_beeld = beeld
            p.evaluate("document.querySelector('.slot-inhoud .kaart')?.start?.()"); p.wait_for_timeout(int(os.environ.get("WACHT","2600"))); shot("beeld")
        if p.evaluate("!!document.querySelector('.slot-inhoud .kaart')?.wachtOpKeuze") and not p.locator('.kosten-regel.opgelicht').count():  # opdracht-test
            p.evaluate("(() => { const r = document.querySelector('.slot input[type=range]'); r.value = 2; r.dispatchEvent(new Event('input', {bubbles: true})); })()")
            p.wait_for_timeout(2500); shot('opdracht'); print('OPDRACHT:', p.inner_text('.kosten-regel'))
        btn = p.get_by_role('button', name='Verder', exact=True)
        if btn.count(): btn.first.click(); p.wait_for_timeout(120); continue
        print('vast:', txt[:200]); break
    if N > 100: b.close(); print('FOUTEN:', errors[:8]); print('OVERLOOP:', overloop[:10]); httpd.shutdown(); sys.exit()
    txt = p.inner_text('#app'); shot('getal')
    m = re.search(r'\*?\*?(\d+)\*?\*?\.', p.inner_text('.ballon').replace('\xa0', ' ')); print('ballon:', p.inner_text('.ballon').replace('\xa0', ' ')[:120])
    doel = GET[N-1]
    p.locator('svg.wiel').focus()
    # Draai naar het getal uit de ballon; eerst 2 voorbij (er mag niets vastvallen), dan terug en 1,5 s blijven staan.
    kand = {int(p.locator('.ballon b, .ballon strong').last.inner_text())}
    def wnu(): return int(p.locator('svg.wiel').get_attribute('aria-valuenow') or -1)
    for _ in range(101):
        if wnu() in kand: break
        p.keyboard.press('ArrowRight'); p.wait_for_timeout(15)
    p.keyboard.press('ArrowRight'); p.keyboard.press('ArrowRight'); p.wait_for_timeout(1300)
    print('VOORBIJ_VAST', p.locator('.wiel-schijf.vergrendeld').count())
    p.keyboard.press('ArrowLeft'); p.keyboard.press('ArrowLeft'); p.wait_for_timeout(1600)
    print('NA_1S_VAST', p.locator('.wiel-schijf.vergrendeld').count())
    p.wait_for_timeout(2200); shot('gekraakt')
    print('voortgang', [v for v in db['voortgang'] if v['level'] == N])
    print('TERUGBLIK', [a['vraag'] for a in db['antwoorden'] if a.get('soort') == 'terugblik' and a.get('level') == N])
    b.close()
print('FOUTEN:', errors[:8]); print('OVERLOOP:', overloop[:10])
httpd.shutdown()
