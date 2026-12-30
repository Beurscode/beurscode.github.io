# Cijferpagina met verzonnen gegevens. Verwacht het antwoord van public.cijfers() als JSON (lokale Postgres): DATA=/tmp/cijfers.json
import json, os, threading, http.server, socketserver, functools, time
from playwright.sync_api import sync_playwright
APP = '/home/claude/beleggingsapp/app'; UIT = os.environ.get('UIT', '/home/claude/test/cijfers'); os.makedirs(UIT, exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
s = socketserver.ThreadingTCPServer(('127.0.0.1', 8791), functools.partial(Q, directory=APP)); threading.Thread(target=s.serve_forever, daemon=True).start()
DATA = open(os.environ.get('DATA', '/tmp/cijfers.json')).read(); stand = {'mode': 'ok'}
def sb(route):
    u = route.request.url; j = lambda b, st=200: route.fulfill(status=st, content_type='application/json', body=b if isinstance(b, str) else json.dumps(b))
    if '/token' in u: return j({'access_token': 'x.eyJzdWIiOiIxIn0.y', 'token_type': 'bearer', 'expires_in': 3600, 'expires_at': int(time.time()) + 3600, 'refresh_token': 'r', 'user': {'id': '1', 'aud': 'authenticated'}})
    if '/rpc/cijfers' in u:
        if stand['mode'] == 'geen_sql': return j({'code': 'PGRST202', 'message': 'Could not find the function'}, 404)
        if stand['mode'] == 'speler': return j({'code': 'P0001', 'message': 'Alleen voor de beheerder'}, 400)
        if stand['mode'] == 'leeg': return j({k: [] for k in json.loads(DATA)})
        return j(DATA)
    j({})
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    for naam, w, hh, kleur in (('pc', 1280, 900, 'light'), ('gsm', 384, 780, 'dark')):
        c = b.new_context(viewport={'width': w, 'height': hh}, color_scheme=kleur, locale='nl-BE', timezone_id='Europe/Brussels'); c.route('https://hijzhdwcoybapwswkvws.supabase.co/**', sb)
        p = c.new_page(); fouten = []; p.on('pageerror', lambda e: fouten.append(str(e))); p.on('console', lambda m: fouten.append(m.text) if m.type == 'error' and '40' not in m.text else None)
        def inlog():
            p.fill('#mail', 'b@x.be'); p.fill('#ww', 'proef'); p.click('button.hoofd'); p.wait_for_timeout(1500)
        p.goto('http://127.0.0.1:8791/cijfers/'); p.wait_for_selector('form')
        stand['mode'] = 'speler'; inlog(); print(naam, 'speler:', p.locator('.fout').inner_text())
        stand['mode'] = 'geen_sql'; inlog(); print(naam, 'geen sql:', p.locator('.fout').inner_text())
        stand['mode'] = 'leeg'; p.click('button.hoofd'); p.wait_for_timeout(800); print(naam, 'leeg: kaarten', p.locator('.kaart').count())
        stand['mode'] = 'ok'; p.click('button.hoofd'); p.wait_for_timeout(1200); p.locator('tr.klik').first.click()
        print(naam, 'kaarten', p.locator('.kaart').count(), '| breder dan scherm:', p.evaluate('document.documentElement.scrollWidth > innerWidth'), '| fouten:', fouten)
        p.screenshot(path=f'{UIT}/{naam}.png', full_page=True); c.close()
