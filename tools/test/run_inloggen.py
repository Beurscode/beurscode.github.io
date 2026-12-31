# Inloggen: bekende gezinslink, foute login, uitloggen enkel op dit toestel, geen verbinding met een verlopen aanmelding.
import json, threading, http.server, socketserver, functools, os, time
from playwright.sync_api import sync_playwright
APP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../app'); PORT = int(os.environ.get('POORT', '8791'))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(Q, directory=APP)); threading.Thread(target=httpd.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{PORT}/index.html'; UID = '11111111-1111-1111-1111-111111111111'
U = {'id': UID, 'email': 'b@x.be', 'aud': 'authenticated', 'role': 'authenticated', 'user_metadata': {'voornaam': 'Mila', 'geboortejaar': 2013}}
def sessie(over): return {'access_token': 'x.eyJzdWIiOiIxIn0.y', 'token_type': 'bearer', 'expires_in': 3600, 'expires_at': int(time.time()) + over, 'refresh_token': 'r', 'user': U}
KIDS = [{'voornaam': 'Mila', 'login': 'els+kdk-mila-ab12cd@voorbeeld.be'}]
uit = {'net': True, 'info': 'een', 'logins': [], 'logout': []}
def handle(r):
    u = r.request.url; j = lambda s, b: r.fulfill(status=s, content_type='application/json', body=json.dumps(b))
    if not uit['net']: return r.abort()
    if '/auth/v1/logout' in u: uit['logout'].append(u.split('?')[-1]); return j(204, {})
    if '/auth/v1/token' in u:
        b = json.loads(r.request.post_data)
        if 'password' not in b: return j(200, sessie(3600))
        uit['logins'].append(b['email'])
        return j(200, sessie(3600)) if b['email'] == KIDS[0]['login'] else j(400, {'code': 400, 'error_code': 'invalid_credentials', 'msg': 'Invalid login credentials'})
    if '/auth/v1/' in u: return j(200, U)
    if 'uitnodiging_info' in u: return j(200, [] if uit['info'] == 'weg' else [{'email': 'els@voorbeeld.be', 'voornaam_ouder': 'Els', 'geldig': True, 'max_kinderen': 3, 'kinderen': KIDS}])
    if '/profielen' in u: return j(200, {'id': UID, 'rol': 'speler', 'niveau': 'basis', 'thema': 'goud', 'begeleider': 'vrouw', 'begeleider_naam': 'Noor', 'onboarding_klaar': True})
    return j(200, [])
fouten = []
def ok(naam, w): print('OK  ' if w else 'FOUT', naam); w or fouten.append(naam)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    def pagina(**ls):
        c = b.new_context(viewport={'width': 320, 'height': 568}, device_scale_factor=2, is_mobile=True, has_touch=True, service_workers='block')
        c.add_init_script("if(!sessionStorage.k){sessionStorage.k=1;const o=%s;for(const k in o)localStorage.setItem(k,o[k])}" % json.dumps(ls))
        c.route('https://hijzhdwcoybapwswkvws.supabase.co/**', handle); p = c.new_page(); p.on('pageerror', lambda e: fouten.append(str(e))); return p
    foto = lambda p, n: p.screenshot(path=f'/tmp/inlog-{n}.png')
    zie = lambda p, t: p.get_by_text(t).count() > 0
    G = {'kdk-gezinscode': 'eencode1', 'kdk-installeren-later': '1'}
    p = pagina(); p.goto(URL); p.wait_for_timeout(900); ok('zonder link: e-mailscherm', p.locator('#email').count() == 1)
    p.fill('#email', 'els@voorbeeld.be'); p.fill('#ww', 'x'); p.get_by_role('button', name='Inloggen', exact=True).click(); p.wait_for_timeout(700)
    ok('tip gezinslink', zie(p, 'Tik dan op ‘Ik heb een gezinslink’')); foto(p, 'fout')
    p = pagina(**G); p.goto(URL); p.wait_for_timeout(900); ok('met link: namen', zie(p, 'Wie speelt op deze telefoon?')); foto(p, 'namen')
    p.get_by_role('button', name='Inloggen met e-mailadres').click(); p.wait_for_timeout(300); ok('naar e-mail', p.locator('#email').count() == 1)
    p.fill('#email', 'els@voorbeeld.be'); p.fill('#ww', 'x'); p.get_by_role('button', name='Inloggen', exact=True).click(); p.wait_for_timeout(700); ok('tip naam', zie(p, 'Tik dan op ‘Kies je naam’'))
    p.get_by_role('button', name='Kies je naam').click(); p.wait_for_timeout(500); p.get_by_role('button', name='Mila').click(); p.fill('#ww-kind', 'x'); p.get_by_role('button', name='Start voor Mila').click(); p.wait_for_timeout(1500)
    ok('ingelogd met naam', uit['logins'][-1] == KIDS[0]['login'] and p.locator('nav.nav').count() == 1)
    p.evaluate("import('./js/data.js').then(d => d.uitloggen())"); p.wait_for_timeout(500); ok('uitloggen enkel hier', uit['logout'] == ['scope=local'] and not p.evaluate("localStorage.getItem('kdk-sessie')"))
    uit['info'] = 'weg'; p = pagina(**G); p.goto(URL); p.wait_for_timeout(900); ok('link bestaat niet meer: e-mailscherm', p.locator('#email').count() == 1); uit['info'] = 'een'
    uit['net'] = False; p = pagina(**G); p.goto(URL); p.wait_for_timeout(4000); ok('namen zonder internet', zie(p, 'De namen konden niet geladen worden'))
    p = pagina(**G, **{'kdk-sessie': json.dumps(sessie(-100))}); p.goto(URL); p.wait_for_timeout(9500); ok('verlopen zonder internet', zie(p, 'Je bent nog ingelogd')); foto(p, 'geen')
    ok('aanmelding bewaard', bool(p.evaluate("localStorage.getItem('kdk-sessie')")))
    uit['net'] = True; p.get_by_role('button', name='Opnieuw proberen').click(); p.wait_for_timeout(2500); ok('daarna meteen verder', p.locator('nav.nav').count() == 1)
    b.close()
print('FOUTEN:', fouten); httpd.shutdown()
