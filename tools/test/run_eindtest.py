# Speelt één level volledig door als beheerder (vorige levels al afgewerkt). Gebruik: LEVEL=5 python3 run_level.py
import json, re, sys, threading, http.server, socketserver, functools, os, time, glob
from playwright.sync_api import sync_playwright
APP = '/home/claude/beleggingsapp/app'; PORT = int(os.environ.get('POORT', '8772'))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):  # met Range-ondersteuning voor video, zoals GitHub Pages
        rng = self.headers.get('Range'); pad = self.translate_path(self.path.split('?')[0])
        if not rng or not pad.endswith('.mp4') or not os.path.exists(pad): return super().do_GET()
        data = open(pad, 'rb').read(); a, _, b = rng.replace('bytes=', '').partition('-')
        a = int(a or 0); b = int(b) if b else len(data) - 1; deel = data[a:b + 1]
        self.send_response(206); self.send_header('Content-Type', 'video/mp4'); self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Content-Range', f'bytes {a}-{b}/{len(data)}'); self.send_header('Content-Length', str(len(deel))); self.end_headers()
        try: self.wfile.write(deel)
        except BrokenPipeError: pass
socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(Q, directory=APP))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
N = int(os.environ.get('LEVEL', '2')); VW = int(os.environ.get('VW', '375')); VH = int(os.environ.get('VH', '667'))
UID = '11111111-1111-1111-1111-111111111111'
GET = [38,71,12,55,23,90,14,67,45,31,82,19,60,27,73,48]
db = {'profielen': [{'id': UID, 'rol': 'beheerder', 'weergavenaam': None, 'niveau': os.environ.get('NIVEAU','basis'), 'thema': os.environ.get('THEMA','goud'), 'begeleider': 'vrouw', 'begeleider_naam': 'Noor', 'onboarding_klaar': True}],
  'voortgang': [{'speler': UID, 'level': k, 'sterren': 3, 'basis_juist': 5, 'basis_totaal': 5, 'extra_juist': 0, 'extra_totaal': 0, 'herhalingen': 0, 'afgewerkt': True} for k in range(1, N)],
  'antwoorden': [], 'gebeurtenissen': [], 'kaartjes': [], 'push_toestellen': [], 'gezin_leden': [], 'uitnodigingen': [], 'code': [{'speler': UID, 'level': k, 'getal': GET[k-1], 'gekraakt': k < N} for k in range(1,17)]}
SB = 'https://hijzhdwcoybapwswkvws.supabase.co'
def handle(route):
    req = route.request; url = req.url; m = req.method
    if '/auth/v1/token' in url:
        return route.fulfill(status=200, content_type='application/json', body=json.dumps({'access_token': 'x.eyJzdWIiOiIxIn0.y', 'token_type': 'bearer', 'expires_in': 3600, 'expires_at': int(time.time())+3600, 'refresh_token': 'r', 'user': {'id': UID, 'email': 'b@x.be', 'aud': 'authenticated', 'role': 'authenticated', 'user_metadata': {'voornaam': os.environ.get('VOORNAAM', 'Lotte'), 'geboortejaar': int(os.environ.get('GEBOORTEJAAR', '2013'))}}}))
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
    if 'levels.json' in f: continue
    for c, v in json.load(open(f))['vragen'].items(): alle[v['vraag']] = v
shots = f'/home/claude/test/eind'; os.system(f'rm -rf {shots}'); os.makedirs(shots)
errors, overloop = [], []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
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
    p.goto(f'http://127.0.0.1:{PORT}/index.html'); p.wait_for_timeout(1000)
    if p.locator('#email').count():
        p.fill('#email', 'b@x.be'); p.fill('#ww', 'geheim'); p.get_by_role('button', name='Inloggen').click(); p.wait_for_timeout(1200)
    p.get_by_role('button', name=re.compile(f'^{N} ')).first.click() if False else None
    et = json.load(open(APP + '/content/eindtest.json'))
    alleT = {q['vraag']: q for t in et['themas'] for q in t['basis'] + t['verdieping']}
    FOUT = int(os.environ.get('FOUT', '0'))
    for ronde in range(int(os.environ.get('RONDES', '1'))):
        p.locator('.levelrij', has_text='Eindtest').click(); p.wait_for_timeout(900); shot(f'intro{ronde}')
        if ronde == 0 and os.environ.get('HERHAAL'):
            p.get_by_role('button', name='Eerst de thema’s herhalen').click(); p.wait_for_timeout(500); shot('herhaling'); p.get_by_role('button', name='Start de eindtest').click()
        else:
            p.get_by_role('button', name='Start de eindtest').click()
        p.wait_for_timeout(500)
        codes = []
        for i in range(20):
            ballon = p.inner_text('.ballon').replace('\xa0', ' '); q = next((alleT[k] for k in alleT if k in ballon), None)
            if not q: print('niet gevonden', ballon); break
            codes.append(q['code'])
            goed = q['opties'][q['juist']]
            if i < FOUT: kies = next(o for o in q['opties'] if o != goed)
            else: kies = goed
            p.locator('.optie', has_text=kies).first.click()
            if i in (0, 7): shot(f'vraag{i}')
            p.locator('.knoppen .knop').click(); p.wait_for_timeout(120)
        p.wait_for_timeout(900); shot(f'resultaat{ronde}')
        print('ronde', ronde, 'themas', sorted(set(c.split('-')[0] for c in codes)).__len__(), 'uniek', len(set(codes)), 'ballon:', p.inner_text('.ballon').replace('\xa0', ' ')[:90].replace(chr(10),' '))
        alle_codes = globals().setdefault('ALLE', []); overlap = len(set(codes) & set(alle_codes)); alle_codes += codes; print('   overlap met vorige rondes:', overlap)
        if p.get_by_role('button', name='Open de kluis').count():
            p.get_by_role('button', name='Open de kluis').click(); p.wait_for_timeout(1500); shot('kluis-start')
            bb = p.locator('.kluis-video').bounding_box(); X = lambda f: bb['x'] + f * bb['width']; Y = lambda f: bb['y'] + f * bb['height']
            # eerst te vroeg loslaten: de sleutel moet terug
            p.mouse.move(X(0.153), Y(0.458)); p.mouse.down(); p.mouse.move(X(0.3), Y(0.455), steps=8); p.wait_for_timeout(300); shot('kluis-halfweg'); print('halfweg', p.evaluate("[document.querySelector('.kluis-video video').readyState, document.querySelector('.kluis-video video').currentTime, document.querySelector('.kluis-hint').style.opacity]")); p.mouse.up(); p.wait_for_timeout(700); shot('kluis-terug')
            print('na loslaten halfweg, tijd', p.evaluate("document.querySelector('.kluis-video video').currentTime"))
            p.mouse.move(X(0.153), Y(0.458)); p.mouse.down(); p.mouse.move(X(0.45), Y(0.452), steps=12); p.wait_for_timeout(200); p.mouse.up()
            p.wait_for_timeout(2500); shot('kluis-opent'); p.wait_for_timeout(3500); shot('kluisopen')
            print('bedrag:', p.locator('.kluis-bedrag').inner_text().replace(chr(10), ' '), '| titel:', p.locator('h1').first.inner_text())
            p.get_by_role('button', name='Naar het leerpad').click(); p.wait_for_timeout(900)
        else:
            p.get_by_role('button', name='Later').click(); p.wait_for_timeout(900)
    shot('leerpad'); print('voortgang17', [v for v in db['voortgang'] if v['level'] == 17])
    b.close()
print('FOUTEN:', errors[:8]); print('OVERLOOP:', overloop[:10])
httpd.shutdown()
