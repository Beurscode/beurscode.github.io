# Speelt één level volledig door als beheerder (vorige levels al afgewerkt). Gebruik: LEVEL=5 python3 run_level.py
import json, re, sys, threading, http.server, socketserver, functools, os, time, glob
from playwright.sync_api import sync_playwright
APP = '/home/claude/beleggingsapp/app'; PORT = int(os.environ.get('POORT', '8776'))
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
  'antwoorden': [], 'bonus_portefeuille': json.load(open(os.environ['PORT_JSON'])) if os.environ.get('PORT_JSON') else [], 'eindtest': [], 'code': [{'speler': UID, 'level': k, 'getal': GET[k-1], 'gekraakt': k < N} for k in range(1,17)]}
SB = 'https://hijzhdwcoybapwswkvws.supabase.co'
def handle(route):
    req = route.request; url = req.url; m = req.method
    if '/auth/v1/token' in url:
        return route.fulfill(status=200, content_type='application/json', body=json.dumps({'access_token': 'x.eyJzdWIiOiIxIn0.y', 'token_type': 'bearer', 'expires_in': 3600, 'expires_at': int(time.time())+3600, 'refresh_token': 'r', 'user': {'id': UID, 'email': 'b@x.be', 'aud': 'authenticated', 'role': 'authenticated', 'user_metadata': {'voornaam': os.environ.get('VOORNAAM', 'Lotte'), 'geboortejaar': int(os.environ.get('GEBOORTEJAAR', '2013'))}}}))
    if '/auth/v1/signup' in url:
        b = json.loads(req.post_data); db['signup'] = b
        if b['data'].get('uitnodiging') not in ('leeg', 'een', 'vol'): return route.fulfill(status=500, content_type='application/json', body=json.dumps({'code': 500, 'msg': 'Database error saving new user'}))
        return route.fulfill(status=200, content_type='application/json', body=json.dumps({'access_token': 'x.eyJzdWIiOiIyIn0.y', 'token_type': 'bearer', 'expires_in': 3600, 'expires_at': int(time.time())+3600, 'refresh_token': 'r', 'user': {'id': '22222222-2222-2222-2222-222222222222', 'email': b['email'], 'aud': 'authenticated', 'role': 'authenticated', 'user_metadata': b['data']}}))
    if '/auth/v1/' in url: return route.fulfill(status=200, content_type='application/json', body='{}')
    mm = re.search(r'/rest/v1/(rpc/)?(\w+)', url); tbl = mm.group(2)
    if mm.group(1):
        if tbl == 'uitnodiging_info':
            c = json.loads(req.post_data)['p_code']
            kids = {'leeg': [], 'een': [{'voornaam': 'Mila', 'login': 'els+kdk-mila-ab12cd@voorbeeld.be'}], 'vol': [{'voornaam': 'Els', 'login': 'els@voorbeeld.be', 'ouder': True}] + [{'voornaam': n, 'login': f'els+kdk-{n.lower()}-1@voorbeeld.be', 'ouder': False} for n in ('Mila', 'Tom', 'Lou')], 'oud': []}
            out = [{'email': 'els@voorbeeld.be', 'voornaam_ouder': 'Els', 'geldig': c != 'oud', 'max_kinderen': 3, 'kinderen': kids[c]}] if c in kids else []
            return route.fulfill(status=200, content_type='application/json', body=json.dumps(out))
        return route.fulfill(status=200, content_type='application/json', body='null')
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
        if tbl == 'uitnodigingen':
            body.update({'geldig_tot': '2027-01-27T12:00:00Z', 'max_kinderen': 3}); db['uitnodigingen'][-1:] = [body]
            return route.fulfill(status=201, content_type='application/json', body=json.dumps(body if 'vnd.pgrst.object' in req.headers.get('accept','') else [body]))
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
shots = '/home/claude/test/uitn'; os.system(f'rm -rf {shots}'); os.makedirs(shots)
errors, overloop = [], []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    ctx = b.new_context(viewport={'width': VW, 'height': VH}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme=os.environ.get('KLEUR','light'))
    if os.environ.get('BEHEER'): ctx.add_init_script("localStorage.setItem('sb-hijzhdwcoybapwswkvws-auth-token', JSON.stringify({access_token:'x.eyJzdWIiOiIxIn0.y',token_type:'bearer',expires_in:3600,expires_at:Math.floor(Date.now()/1000)+3600,refresh_token:'r',user:{id:'%s',email:'b@x.be',aud:'authenticated',role:'authenticated',user_metadata:{voornaam:'%s',geboortejaar:%s}}}));" % (UID, os.environ.get('VOORNAAM','Lotte'), os.environ.get('GEBOORTEJAAR','2013')))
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
    if os.environ.get('BEHEER'):
        p.goto(f'http://127.0.0.1:{PORT}/index.html'); p.wait_for_timeout(1200)
        p.fill('#email', 'b@x.be'); p.fill('#ww', 'geheim'); p.get_by_role('button', name='Inloggen').click(); p.wait_for_timeout(1500)
        p.locator('nav button').last.click(); p.wait_for_timeout(500)
        p.get_by_role('button', name='Beheer').click(); p.wait_for_timeout(1200); shot('beheer')
        p.fill('#ui-email', 'els@voorbeeld.be'); p.fill('#ui-ouder', 'Els')
        p.get_by_role('button', name='Maak uitnodiging').click(); p.wait_for_timeout(800); shot('uitnodiging-gemaakt')
        href = p.locator('a', has_text='Mail versturen').first.get_attribute('href'); print('MAIL', __import__('urllib.parse').parse.unquote(href)[:1500])
    else:
        code = os.environ.get('CODE', 'leeg')
        p.goto(f'http://127.0.0.1:{PORT}/index.html?uitnodiging={code}'); p.wait_for_timeout(1200); shot('start')
        p.screenshot(path=shots + '/start-vol.png', full_page=True)
        if os.environ.get('OUDER'):
            p.get_by_text(os.environ['OUDER']).first.click(); p.wait_for_timeout(500); shot('ouder-form')
            p.select_option('#jaar-ouder', '1980'); p.fill('#ww1', 'geheim12'); p.fill('#ww2', 'geheim12'); p.check('#akkoord')
            p.get_by_role('button', name='Account maken').click(); p.wait_for_timeout(1200); shot('ouder-klaar')
            sg = db.get('signup') or {}; print('SIGNUP', sg.get('email'), json.dumps(sg.get('data'))[:200])
        if code == 'een' and os.environ.get('NIEUW'):
            p.get_by_text('Nog een kind').click(); p.wait_for_timeout(500); shot('toevoegen'); p.get_by_role('button', name='Ja, ik geef toestemming').click(); p.wait_for_timeout(400)
        if code == 'een' and not os.environ.get('NIEUW'):
            p.get_by_role('button', name='Mila').click(); p.wait_for_timeout(400); shot('kies-mila')
            p.fill('#ww-kind', 'geheim12'); p.get_by_role('button', name='Start voor Mila').click(); p.wait_for_timeout(1500); shot('na-login')
        if code == 'leeg' and not os.environ.get('OUDER'): p.get_by_role('button', name='Mijn kind').click(); p.wait_for_timeout(500); p.get_by_role('button', name='Ja, ik geef toestemming').click(); p.wait_for_timeout(400); shot('kind-form')
        if p.locator('#naam-kind').count():
            p.fill('#naam-kind', 'Tom'); p.select_option('#jaar-kind', '2011'); p.fill('#ww1', 'geheim12'); p.fill('#ww2', 'geheim12')
            p.get_by_role('button', name='Account maken').click(); p.wait_for_timeout(400); shot('zonder-toestemming')
            p.get_by_role('button', name='Account maken').click(); p.wait_for_timeout(1200); shot('klaar')
            sg = db.get('signup') or {}; print('SIGNUP', sg.get('email'), json.dumps(sg.get('data'))[:300]); print('URL', p.url)
    print('FOUTEN', errors)
