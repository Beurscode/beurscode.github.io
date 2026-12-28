"""Gebeurtenissen (gebruik van de app) ouder dan 12 maanden wissen. Draait elke dag mee met de koersjob.
De sleutel komt uit GitHub Secrets en wordt nooit getoond."""
import datetime, os, urllib.request, urllib.error

URL = os.environ.get('SUPABASE_URL', '').rstrip('/')
SLEUTEL = os.environ.get('SUPABASE_SECRET_KEY', '')

if not URL or not SLEUTEL:
    print('opruimen: geen sleutel, overgeslagen')
else:
    grens = (datetime.datetime.utcnow() - datetime.timedelta(days=365)).strftime('%Y-%m-%dT%H:%M:%SZ')
    req = urllib.request.Request(f'{URL}/rest/v1/gebeurtenissen?tijd=lt.{grens}', method='DELETE',
                                 headers={'apikey': SLEUTEL, 'Authorization': f'Bearer {SLEUTEL}', 'Prefer': 'return=minimal'})
    try:
        urllib.request.urlopen(req, timeout=60)
        print(f'opruimen: gebeurtenissen van vóór {grens[:10]} gewist')
    except urllib.error.HTTPError as e:
        print(f'opruimen: overgeslagen ({e.code}: tabel nog niet klaar?)')
    except Exception as e:
        print(f'opruimen: overgeslagen ({type(e).__name__})')
