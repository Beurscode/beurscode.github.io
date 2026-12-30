# Speelt één level volledig door als beheerder (vorige levels al afgewerkt). Gebruik: LEVEL=5 python3 run_level.py
import json, re, sys, threading, http.server, socketserver, functools, os, time, glob
from playwright.sync_api import sync_playwright
APP = '/home/claude/beleggingsapp/app'; PORT = int(os.environ.get('POORT', '8775'))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(Q, directory=APP))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
N = int(os.environ.get('LEVEL', '2')); VW = int(os.environ.get('VW', '375')); VH = int(os.environ.get('VH', '667'))
UID = '11111111-1111-1111-1111-111111111111'
GET = [38,71,12,55,23,90,14,67,45,31,82,19,60,27,73,48]
db = {'profielen': [{'id': UID, 'rol': 'beheerder', 'weergavenaam': None, 'niveau': os.environ.get('NIVEAU','basis'), 'thema': os.environ.get('THEMA','goud'), 'begeleider': 'vrouw', 'begeleider_naam': 'Noor', 'onboarding_klaar': True}],
  'voortgang': [{'speler': UID, 'level': k, 'sterren': 3, 'basis_juist': 5, 'basis_totaal': 5, 'extra_juist': 0, 'extra_totaal': 0, 'herhalingen': 0, 'afgewerkt': True} for k in range(1, 18)],
  'antwoorden': [], 'bonus_portefeuille': json.load(open(os.environ['PORT_JSON'])) if os.environ.get('PORT_JSON') else [], 'eindtest': [], 'gezin_leden': [{'speler': UID, 'code': 'g1', 'voornaam': 'Lotte', 'ouder': False}, {'speler': '22222222-2222-2222-2222-222222222222', 'code': 'g1', 'voornaam': 'Els', 'ouder': True}, {'speler': '33333333-3333-3333-3333-333333333333', 'code': 'g1', 'voornaam': 'Tom', 'ouder': False}, {'speler': '44444444-4444-4444-4444-444444444444', 'code': 'g1', 'voornaam': 'Lou', 'ouder': False}] if os.environ.get('GEZIN') else [], 'code': [{'speler': UID, 'level': k, 'getal': GET[k-1], 'gekraakt': k < N} for k in range(1,17)]}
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
        mq = re.search(r'speler=eq\.([0-9a-f-]+)', url)
        if mq and tbl in ('bonus_portefeuille',): out = [r for r in out if r.get('speler') == mq.group(1)]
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
shots = '/home/claude/test/bonus'; os.system(f'rm -rf {shots}'); os.makedirs(shots)
errors, overloop = [], []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    ctx = b.new_context(viewport={'width': VW, 'height': VH}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme=os.environ.get('KLEUR','light'))
    ctx.add_init_script("localStorage.setItem('sb-hijzhdwcoybapwswkvws-auth-token', JSON.stringify({access_token:'x.eyJzdWIiOiIxIn0.y',token_type:'bearer',expires_in:3600,expires_at:Math.floor(Date.now()/1000)+3600,refresh_token:'r',user:{id:'%s',email:'b@x.be',aud:'authenticated',role:'authenticated',user_metadata:{voornaam:'%s',geboortejaar:%s}}}));" % (UID, os.environ.get('VOORNAAM','Lotte'), os.environ.get('GEBOORTEJAAR','2013')))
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
    if p.locator('.tevreden').count(): p.get_by_role('button', name='Overslaan').click(); p.wait_for_timeout(500)
    shot('leerpad'); p.evaluate("scrollTo(0, 99999)"); shot('leerpad-onder')
    p.locator('.levelrij', has_text='Beleg je startkapitaal').first.click(); p.wait_for_timeout(1500); shot('bonus-start')
    if p.locator('input[type=range]').count():
        r = p.locator('input[type=range]')
        for i, v in enumerate([100, 100, 600, 100, 80, 20][:r.count()]):
            r.nth(i).evaluate("(e, v) => { e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); }", v)
        shot('verdeeld'); p.screenshot(path=shots + '/verdeeld-vol.png', full_page=True); p.get_by_text('Bevestig mijn verdeling').click(); p.wait_for_timeout(400); shot('bevestigvraag'); p.locator('.dialoog').get_by_role('button', name='Bevestigen').click(); p.wait_for_timeout(1500); shot('dashboard')
        print('BEWAARD', json.dumps(db['bonus_portefeuille'])[:600])
    p.evaluate("scrollTo(0, 420)"); shot('dashboard-midden'); p.evaluate("scrollTo(0, 99999)"); shot('dashboard-onder'); (p.get_by_text('Je gezin', exact=True).scroll_into_view_if_needed() if p.get_by_text('Je gezin', exact=True).count() else None); p.wait_for_timeout(300); p.screenshot(path=shots + '/gezin1.png'); p.mouse.wheel(0, 500); p.wait_for_timeout(300); p.screenshot(path=shots + '/gezin2.png')
    for d in p.locator('details').all()[:2]: d.click()
    shot('rapport-open')
    print('FOUTEN', errors)
