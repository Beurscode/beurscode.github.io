# Aaptest: tikt willekeurig en snel op alles wat klikbaar is, met af en toe chaos (achtergrond, herladen, terug, offline),
# en zoekt naar vastlopers: pagina-fouten, 10 s geen klikbare knop, een stem die blijft spreken buiten een level, knoppen buiten beeld.
# Gebruik: START=level LEVEL=3 ACTIES=300 SEED=1 python3 aap.py      (START: thuis | level | eindtest | wiel)
import json, re, sys, threading, http.server, socketserver, functools, os, time, random, datetime
from playwright.sync_api import sync_playwright
APP = '/home/claude/beleggingsapp/app'; PORT = int(os.environ.get('POORT', '8790'))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        rng = self.headers.get('Range'); pad = self.translate_path(self.path.split('?')[0])
        if not rng or not pad.endswith('.mp4') or not os.path.exists(pad): return super().do_GET()
        data = open(pad, 'rb').read(); a, _, b = rng.replace('bytes=', '').partition('-')
        a = int(a or 0); b = int(b) if b else len(data) - 1; deel = data[a:b + 1]
        self.send_response(206); self.send_header('Content-Type', 'video/mp4'); self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Content-Range', f'bytes {a}-{b}/{len(data)}'); self.send_header('Content-Length', str(len(deel))); self.end_headers()
        try: self.wfile.write(deel)
        except (BrokenPipeError, ConnectionResetError): pass
socketserver.TCPServer.allow_reuse_address = True
class T(socketserver.ThreadingMixIn, socketserver.TCPServer): daemon_threads = True
httpd = T(('127.0.0.1', PORT), functools.partial(Q, directory=APP))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

START = os.environ.get('START', 'level'); N = int(os.environ.get('LEVEL', '3')); ACTIES = int(os.environ.get('ACTIES', '250'))
SEED = int(os.environ.get('SEED', '1')); rnd = random.Random(SEED)
VW = int(os.environ.get('VW', '375')); VH = int(os.environ.get('VH', '667')); CHAOS = float(os.environ.get('CHAOS', '0.06'))
ROL = os.environ.get('PROFROL', 'speler'); AF = int(os.environ.get('AF', str(N - 1)))  # zoveel levels al afgewerkt
UID = '11111111-1111-1111-1111-111111111111'; UID2 = '22222222-2222-2222-2222-222222222222'
GET = [38,71,12,55,23,90,14,67,45,31,82,19,60,27,73,48]
nu = datetime.datetime.now(datetime.timezone.utc).isoformat()
db = {'profielen': [{'id': UID, 'rol': ROL, 'weergavenaam': None, 'niveau': os.environ.get('NIVEAU', 'basis'), 'thema': os.environ.get('THEMA', 'goud'), 'begeleider': 'vrouw', 'begeleider_naam': 'Noor', 'onboarding_klaar': not os.environ.get('NIEUW'), 'aangemaakt': nu}],
  'voortgang': [{'speler': UID, 'level': k, 'sterren': 3, 'basis_juist': 5, 'basis_totaal': 5, 'extra_juist': 0, 'extra_totaal': 0, 'herhalingen': 0, 'afgewerkt': True, 'afgewerkt_op': '2026-12-01T10:00:00Z'} for k in range(1, AF + 1)],
  'antwoorden': [], 'gebeurtenissen': [], 'kaartjes': [], 'push_toestellen': [], 'gezin_leden': [], 'uitnodigingen': [], 'bonus_portefeuille': [], 'eindtest': [],
  'code': [{'speler': UID, 'level': k, 'getal': GET[k-1], 'gekraakt': k <= AF} for k in range(1, 17)]}
if ROL == 'beheerder' or os.environ.get('TWEEDE'):
    db['profielen'].append({'id': UID2, 'rol': 'speler', 'weergavenaam': 'Dochter', 'niveau': 'basis', 'thema': 'goud', 'begeleider': 'vrouw', 'begeleider_naam': 'Noor', 'onboarding_klaar': True, 'aangemaakt': nu})
    db['uitnodigingen'].append({'code': 'abc123def', 'email': 'ouder@x.be', 'voornaam_ouder': 'Jan', 'aangemaakt': nu, 'geldig_tot': '2027-01-30T00:00:00Z', 'kinderen': []})
if os.environ.get('VANDAAG'):
    for v in db['voortgang'][-int(os.environ['VANDAAG']):]: v['afgewerkt_op'] = nu
if os.environ.get('KAARTJE'):
    import base64, io, math, struct, wave
    buf = io.BytesIO(); w = wave.open(buf, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000)
    w.writeframes(b''.join(struct.pack('<h', int(3000 * math.sin(2 * math.pi * 440 * i / 8000))) for i in range(8000 * 6))); w.close()
    db['kaartjes'] = [{'speler': UID, 'kaart': 'Dag Lotte,\n\nDit is een test.\n\nKlaar? Let’s go!', 'kluis': None, 'heeft_audio_kaart': True, 'heeft_audio_kluis': False, 'heeft_foto_kaart': False, 'heeft_foto_kluis': False,
                       'audio_kaart': 'data:audio/wav;base64,' + base64.b64encode(buf.getvalue()).decode()}]
SB = 'https://hijzhdwcoybapwswkvws.supabase.co'
netfout = [False]; verzoeken = []
def handle(route):
    req = route.request; url = req.url; m = req.method
    if netfout[0]: return route.abort()
    if '/auth/v1/token' in url or '/auth/v1/user' in url:
        u = {'id': UID, 'email': 'b@x.be', 'aud': 'authenticated', 'role': 'authenticated', 'user_metadata': {'voornaam': 'Lotte', 'geboortejaar': 2013, **({'rol': os.environ['ROL']} if os.environ.get('ROL') else {})}}
        return route.fulfill(status=200, content_type='application/json', body=json.dumps(u if '/user' in url else {'access_token': 'x.eyJzdWIiOiIxIn0.y', 'token_type': 'bearer', 'expires_in': 3600, 'expires_at': int(time.time())+3600, 'refresh_token': 'r', 'user': u}))
    if '/auth/v1/' in url: return route.fulfill(status=200, content_type='application/json', body='{}')
    mm = re.search(r'/rest/v1/(rpc/)?(\w+)', url)
    if not mm: return route.fulfill(status=200, body='[]')
    tbl = mm.group(2)
    if mm.group(1):
        if tbl == 'verwijder_gebruiker':
            sp = json.loads(req.post_data or '{}').get('p_speler'); db['profielen'] = [p for p in db['profielen'] if p['id'] != sp]
        if tbl == 'uitnodiging_info': return route.fulfill(status=200, content_type='application/json', body='null')
        return route.fulfill(status=200, content_type='application/json', body='null')
    rows = db.setdefault(tbl, [])
    if m == 'GET':
        out = rows
        if tbl == 'code': out = [r for r in rows if r['level'] in {v['level'] for v in db['voortgang'] if v.get('afgewerkt')}]
        import urllib.parse as _up
        for kol, waarde in _up.parse_qsl(_up.urlparse(url).query):
            if waarde.startswith('eq.') and kol not in ('select', 'order'):
                out = [r_ for r_ in out if str(r_.get(kol)) == waarde[3:]]
        if 'vnd.pgrst.object' in req.headers.get('accept', ''): return route.fulfill(status=200, content_type='application/json', body=json.dumps(out[0] if out else None))
        return route.fulfill(status=200, content_type='application/json', body=json.dumps(out))
    body = json.loads(req.post_data or 'null')
    if m == 'POST':
        verzoeken.append((tbl, url.split('?')[1] if '?' in url else '', req.headers.get('prefer', ''), len(body) if isinstance(body, list) else 1))
        for it in (body if isinstance(body, list) else [body]):
            if not isinstance(it, dict): continue
            if tbl == 'bezoeken':
                db['bezoeken'] = [r_ for r_ in db.setdefault('bezoeken', []) if r_['id'] != it['id']] + [it]; continue
            if tbl == 'feedback': it.setdefault('id', it.get('uid')); it.setdefault('tijd', nu); it.setdefault('opgelost', False)
            if tbl in ('gebeurtenissen', 'antwoorden', 'feedback') and it.get('uid') and any(r_.get('uid') == it['uid'] for r_ in rows): continue
            if tbl == 'voortgang': db['voortgang'] = [v for v in db['voortgang'] if v['level'] != it.get('level')] + [it]
            else: rows.append(it)
        return route.fulfill(status=201, content_type='application/json', body='[]')
    if m == 'PATCH':
        if tbl == 'code' and 'level=eq.' in url:
            lv = int(re.search(r'level=eq\.(\d+)', url).group(1))
            for r in db['code']:
                if r['level'] == lv: r.update(body)
        if tbl == 'uitnodigingen':
            for r in db['uitnodigingen']:
                if f"code=eq.{r['code']}" in url: r.update(body)
        if tbl == 'profielen' and isinstance(body, dict):
            for r in db['profielen']:
                if r['id'] == UID: r.update(body)
        return route.fulfill(status=204, body='')
    if m == 'DELETE': return route.fulfill(status=204, body='')
    route.fulfill(status=200, body='[]')

naam = os.environ.get('NAAM') or f"{START}{N}-{os.environ.get('NIVEAU','basis')}-{ROL}-{VW}-{os.environ.get('KLEUR','light')}-s{SEED}"
shots = f'/home/claude/test/aap/{naam}'; os.system(f'rm -rf {shots}'); os.makedirs(shots)
fouten, spoor, problemen = [], [], []
def probleem(soort, tekst, p=None):
    if any(x[0] == soort and x[1] == tekst for x in problemen): return
    pad = ''
    if p is not None:
        pad = f'{shots}/{len(problemen):02d}-{soort}.png'
        try: p.screenshot(path=pad)
        except Exception: pad = ''
    problemen.append((soort, tekst, pad, list(spoor[-25:])))

KLIKBAAR = "#app button:not([disabled]), #app a[href], #app .optie, #app [role=button], #app input, #app select, #app .levelrij, .dialoog button, #app svg.wiel"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    ctx = b.new_context(viewport={'width': VW, 'height': VH}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme=os.environ.get('KLEUR', 'light'))
    ctx.add_init_script("""
      try { if (location.protocol.startsWith('http') && !sessionStorage.getItem('aap-uit')) localStorage.setItem('kdk-sessie', JSON.stringify({access_token:'x.eyJzdWIiOiIxIn0.y',token_type:'bearer',expires_in:3600,expires_at:Math.floor(Date.now()/1000)+3600,refresh_token:'r',user:{id:'%s',email:'b@x.be',aud:'authenticated',role:'authenticated',user_metadata:{voornaam:'Lotte',geboortejaar:2013%s}}}));
      if (location.protocol.startsWith('http')) localStorage.setItem('kdk-installeren-later', '1'); if (location.protocol.startsWith('http') && !%s) { localStorage.setItem('kdk-rondleiding-thuis', '1'); localStorage.setItem('kdk-rondleiding-level', '1'); } } catch (e) {}
      window.__media = new Set();
      const _play = HTMLMediaElement.prototype.play;
      HTMLMediaElement.prototype.play = function () { window.__media.add(this); return _play.apply(this, arguments); };
    """ % (UID, (",rol:'%s'" % os.environ['ROL']) if os.environ.get('ROL') else '', 'true' if os.environ.get('RONDLEIDING') else 'false'))
    ctx.route(SB + '/**', handle)
    if os.environ.get('METING'):  # de uitgebreide meting aanzetten in deze test (in de app staat ze nog uit)
        def cfg(route):
            body = open(APP + '/js/config.js').read().replace('export const METING_UITGEBREID = false;', 'export const METING_UITGEBREID = true;')
            route.fulfill(status=200, content_type='application/javascript', body=body)
        ctx.route('**/js/config.js', cfg)
    ctx.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, body=''))
    ctx.route('https://fonts.gstatic.com/**', lambda r: r.fulfill(status=200, body=''))
    p = ctx.new_page()
    p.on('pageerror', lambda e: fouten.append(('PAGEERROR ' + str(e))[:300]))
    p.on('console', lambda m: m.type == 'error' and '404' not in m.text and 'Failed to load resource' not in m.text and 'net::ERR' not in m.text and fouten.append(m.text[:300]))
    p.on('dialog', lambda d: d.dismiss())
    def verberg(aan):
        p.evaluate("(h) => { Object.defineProperty(document, 'visibilityState', { value: h ? 'hidden' : 'visible', configurable: true }); Object.defineProperty(document, 'hidden', { value: h, configurable: true }); document.dispatchEvent(new Event('visibilitychange')); if (h) window.dispatchEvent(new Event('pagehide')); }", aan)
    p.goto(f'http://127.0.0.1:{PORT}/index.html' + os.environ.get('ZOEK', '')); p.wait_for_timeout(1500)
    # Naar de startplaats
    try:
        if START in ('level', 'wiel') and p.locator('.levelrij').count():
            p.locator('.levelrij').nth(N - 1).click(); p.wait_for_timeout(700)
        elif START == 'eindtest':
            r = p.locator('.levelrij', has_text=re.compile('Eindtest|eindtest|sleutel', re.I))
            if r.count(): r.first.click(); p.wait_for_timeout(700)
        elif START == 'ik':
            t = p.locator('nav button, .nav button', has_text='Ik')
            if t.count(): t.first.click(); p.wait_for_timeout(700)
    except Exception as e: spoor.append(f'startfout {e}')
    p.screenshot(path=f'{shots}/00-start.png')
    if os.environ.get('SCENARIO'):
        exec(open(os.environ['SCENARIO']).read()); ACTIES = 0
        for f in fouten: probleem('consolefout', f, p)
    geen_klik_sinds = None; vorige_fouten = 0; laatste_scherm = ''
    for i in range(ACTIES):
        if len(fouten) > vorige_fouten:
            for f in fouten[vorige_fouten:]: probleem('consolefout', f, p)
            vorige_fouten = len(fouten)
        # Chaos
        r = rnd.random()
        try:
            if r < CHAOS * 0.25:
                spoor.append('achtergrond+terug'); verberg(True); p.wait_for_timeout(rnd.choice([100, 600, 1500])); verberg(False); p.wait_for_timeout(300); continue
            if r < CHAOS * 0.4:
                spoor.append('herladen'); p.reload(); p.wait_for_timeout(1500); continue
            if r < CHAOS * 0.55:
                spoor.append('browser-terug'); p.go_back(timeout=3000); p.wait_for_timeout(800)
                if not p.url.startswith(f'http://127.0.0.1:{PORT}'): spoor.append('(terug buiten de app: opnieuw openen)'); p.goto(f'http://127.0.0.1:{PORT}/index.html'); p.wait_for_timeout(1500)
                continue
            if r < CHAOS * 0.75:
                spoor.append('offline 2s'); netfout[0] = True; ctx.set_offline(True)
                for _ in range(3):
                    els = p.locator(KLIKBAAR)
                    if els.count():
                        k_ = els.nth(rnd.randrange(els.count()))
                        if (k_.text_content() or '').strip() == 'Uitloggen': continue  # telt niet als 'plots uitgelogd'
                        k_.click(timeout=800, force=True)
                    p.wait_for_timeout(300)
                ctx.set_offline(False); netfout[0] = False; p.wait_for_timeout(800); continue
            if r < CHAOS:
                spoor.append('scroll'); p.mouse.wheel(0, rnd.choice([-600, 600])); p.wait_for_timeout(200); continue
        except Exception as e:
            netfout[0] = False
            try: ctx.set_offline(False)
            except Exception: pass
            spoor.append(f'chaos-fout {type(e).__name__}')
        # Diep: meestal de 'normale' volgende stap, zodat de aap tot het einde van een level geraakt
        if os.environ.get('DIEP') and rnd.random() < float(os.environ.get('DIEP')):
            try:
                if p.locator('.slot .opties .optie').count() and p.locator('.knoppen').get_by_role('button', name='Controleer').count():
                    opts = p.locator('.slot .opties .optie:not([disabled])')
                    if opts.count(): opts.nth(rnd.randrange(opts.count())).click(timeout=800)
                    p.locator('.knoppen').get_by_role('button', name='Controleer').click(timeout=800); spoor.append('beantwoord'); p.wait_for_timeout(150); continue
                if p.locator('svg.wiel').count() and p.locator('.ballon b, .ballon strong').count():
                    doel = int(re.sub(r'\D', '', p.locator('.ballon b, .ballon strong').last.inner_text()) or -1)
                    p.locator('svg.wiel').focus()
                    for _ in range(101):
                        if int(p.locator('svg.wiel').get_attribute('aria-valuenow') or -1) == doel: break
                        p.keyboard.press('ArrowRight')
                    spoor.append(f'wiel naar {doel}'); p.wait_for_timeout(3500); continue
                hk = p.locator('.knoppen .knop:not(.tweede):not([disabled]), .duw-onder .knop:not(.tweede):not([disabled])')
                if hk.count() and hk.first.is_visible():
                    spoor.append('hoofdknop ' + hk.first.inner_text()[:20]); hk.first.click(timeout=800); p.wait_for_timeout(rnd.choice([50, 300, 700])); continue
            except Exception as e:
                spoor.append(f'diep-fout {type(e).__name__}')
        # Gewone actie: een willekeurig klikbaar element, soms dubbel of driedubbel
        try:
            els = p.locator(KLIKBAAR)
            zichtbaar = [k for k in range(min(els.count(), 60)) if els.nth(k).is_visible()]
        except Exception:
            zichtbaar = []
        if not zichtbaar:
            if geen_klik_sinds is None: geen_klik_sinds = time.time()
            elif time.time() - geen_klik_sinds > 10:
                probleem('vast', 'Al 10 seconden geen klikbaar element: ' + p.inner_text('body')[:160].replace('\n', ' | '), p); geen_klik_sinds = None
                p.goto(f'http://127.0.0.1:{PORT}/index.html'); p.wait_for_timeout(1500)
            p.wait_for_timeout(500); continue
        geen_klik_sinds = None
        # Voorkeur voor de hoofdknop en antwoorden, zodat de aap ook diep in een level geraakt
        try:
            soorten = els.evaluate_all("(es) => es.map(e => (e.className && e.className.baseVal === undefined ? e.className : '') + '|' + (e.getAttribute('aria-label') || ''))")
        except Exception: soorten = []
        def gewicht(k):
            c = soorten[k] if k < len(soorten) else ''
            if 'sluit' in c or 'Terug' in c or 'Stoppen' in c: return 0.4
            if 'knop' in c and 'tweede' not in c and 'linkknop' not in c: return float(os.environ.get('VOORKEUR', '6'))
            if 'optie' in c: return 3
            return 1
        k = rnd.choices(zichtbaar, weights=[gewicht(k) for k in zichtbaar])[0]; el = els.nth(k)
        try:
            if not os.environ.get('UIT') and re.search(r'uitlog|verwijder|wis', (el.inner_text(timeout=300) or ''), re.I): continue
        except Exception: pass
        try:
            tag = el.evaluate("e => e.tagName.toLowerCase() + (e.type ? ':' + e.type : '')")
            label = (el.get_attribute('aria-label') or el.inner_text(timeout=500) or '')[:40].replace('\n', ' ')
        except Exception:
            continue
        keer = rnd.choice([1, 1, 1, 2, 3])
        try:
            if tag.startswith('input:range'):
                spoor.append(f'schuif {label}'); el.evaluate("(e, v) => { e.value = e.min ? +e.min + v * (e.max - e.min) : v * 100; e.dispatchEvent(new Event('input', {bubbles: true})); e.dispatchEvent(new Event('change', {bubbles: true})); }", rnd.random())
            elif tag.startswith('input') and not tag.endswith('checkbox') and not tag.endswith('radio'):
                spoor.append(f'typ in {tag}'); el.fill(rnd.choice(['', 'x', '0', '-5', '99999999', 'Lotte', 'a@b', '<b>hoi</b>']), timeout=800)
            elif tag.startswith('select'):
                spoor.append('kies select'); opts = el.locator('option'); el.select_option(index=rnd.randrange(max(1, opts.count())), timeout=800)
            elif tag.startswith('svg'):
                bb = el.bounding_box()
                if bb:
                    spoor.append('veeg wiel'); cx, cy = bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2
                    p.mouse.move(cx + bb['width'] * 0.4, cy); p.mouse.down()
                    for s in range(rnd.choice([3, 10, 25])):
                        a = s * rnd.choice([0.2, 0.6]); import math
                        p.mouse.move(cx + bb['width'] * 0.4 * math.cos(a), cy + bb['height'] * 0.4 * math.sin(a))
                    p.mouse.up()
            else:
                spoor.append(f'tik{"x" + str(keer) if keer > 1 else ""} {label or tag}')
                hnd = el.element_handle(timeout=800)  # hetzelfde element blijven aantikken, ook als het scherm intussen wisselt
                for _ in range(keer):
                    try: hnd.click(timeout=800, force=keer > 1, no_wait_after=True)
                    except Exception: break
        except Exception as e:
            spoor.append(f'  (lukte niet: {type(e).__name__})')
        p.wait_for_timeout(rnd.choice([0, 30, 120, 400, 900]))
        # Controles na de actie
        try:
            toestand = p.evaluate("""() => {
              const les = !!document.querySelector('.scherm.les, .ballon, .begeleider'); const kaart = !!document.querySelector('.persoonlijk-kaartje') || [...document.querySelectorAll('button')].some(b => /luister|beluister|^stop$/i.test(b.innerText.trim()));
              const spreekt = [...(window.__media || [])].some(m => !m.paused && !m.ended && m.src && !/\\.mp4/.test(m.src));
              const knop = document.querySelector('.scherm.les .knoppen'); const onder = knop ? Math.round(knop.getBoundingClientRect().bottom - innerHeight) : 0;
              const dialogen = document.querySelectorAll('.dialoog-achter').length;
              return { les, kaart, spreekt, onder, dialogen, scherm: (document.querySelector('#app h1, #app h2, .levelkop')?.innerText || '').slice(0, 40) };
            }""")
            if toestand['spreekt'] and not toestand['les'] and not toestand['kaart']:
                p.wait_for_timeout(1500)
                nog = p.evaluate("() => [...(window.__media || [])].some(m => !m.paused && !m.ended && m.src && !/\\.mp4/.test(m.src)) && !document.querySelector('.scherm.les, .ballon, .begeleider') && !document.querySelector('.persoonlijk-kaartje') && ![...document.querySelectorAll('button')].some(b => /luister|beluister|^stop$/i.test(b.innerText.trim()))")
                if nog: probleem('stem-buiten-level', 'Er speelt geluid buiten een level of kaartje, op: ' + toestand['scherm'], p)
            if p.locator('#email').count() and p.locator('#email').is_visible() and not os.environ.get('UIT'):
                probleem('uitgelogd', 'Plots het inlogscherm, zonder op Uitloggen te tikken', p)
                p.evaluate("() => localStorage.setItem('kdk-sessie', JSON.stringify({access_token:'x.eyJzdWIiOiIxIn0.y',token_type:'bearer',expires_in:3600,expires_at:Math.floor(Date.now()/1000)+3600,refresh_token:'r',user:{id:'%s',email:'b@x.be',aud:'authenticated',role:'authenticated',user_metadata:{voornaam:'Lotte',geboortejaar:2013}}}))" % UID)
                p.goto(f'http://127.0.0.1:{PORT}/index.html'); p.wait_for_timeout(1500)
            if toestand['onder'] > 2: probleem('knop-buiten-beeld', f"Knoppen {toestand['onder']} px onder het scherm op: {toestand['scherm']}", p)
            if toestand['dialogen'] > 1: probleem('dubbele-dialoog', f"{toestand['dialogen']} dialogen tegelijk op: {toestand['scherm']}", p)
        except Exception as e:
            spoor.append(f'controle-fout {type(e).__name__}')
    p.screenshot(path=f'{shots}/99-einde.png')
    if os.environ.get('DUMP'): json.dump({k: db.get(k, []) for k in ('gebeurtenissen', 'bezoeken', 'antwoorden', 'voortgang', 'feedback')}, open(os.environ['DUMP'], 'w'), default=str)
    eind = p.inner_text('body')[:120].replace('\n', ' | ')
    b.close()
httpd.shutdown()
diepte = f"afgewerkt={any(v.get('afgewerkt') and v.get('level') == N for v in db['voortgang'] if v.get('afgewerkt_op','') >= nu[:10])} gekraakt={[r['level'] for r in db['code'] if r.get('gekraakt') and r['level'] > AF]}"
print(f'== {naam}: {len(problemen)} problemen, {len(fouten)} consolefouten · {diepte} · einde: {eind[:80]}')
for s, t, pad, sp in problemen:
    print(f'  [{s}] {t}\n     beeld: {pad}\n     laatste acties: {" > ".join(sp[-25:])}')
