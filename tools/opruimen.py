"""Gebeurtenissen (gebruik van de app) ouder dan 12 maanden anonimiseren: de koppeling met de speler verdwijnt,
de cijfers blijven. Draait elke dag mee met de koersjob. De sleutel komt uit GitHub Secrets en wordt nooit getoond."""
import json, os, urllib.request, urllib.error

URL = os.environ.get('SUPABASE_URL', '').rstrip('/')
SLEUTEL = os.environ.get('SUPABASE_SECRET_KEY', '')

if not URL or not SLEUTEL:
    print('anonimiseren: geen sleutel, overgeslagen')
else:
    req = urllib.request.Request(f'{URL}/rest/v1/rpc/anonimiseer_gebeurtenissen', method='POST', data=json.dumps({'p_dagen': 365}).encode(),
                                 headers={'apikey': SLEUTEL, 'Authorization': f'Bearer {SLEUTEL}', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            print(f'anonimiseren: {r.read().decode()} gebeurtenissen van meer dan 12 maanden geleden geanonimiseerd')
    except urllib.error.HTTPError as e:
        print(f'anonimiseren: overgeslagen ({e.code}: statistieken.sql nog niet uitgevoerd?)')
    except Exception as e:
        print(f'anonimiseren: overgeslagen ({type(e).__name__})')
    # Meldingen van de feedbackknop (supabase/feedback.sql)
    req = urllib.request.Request(f'{URL}/rest/v1/rpc/anonimiseer_feedback', method='POST', data=json.dumps({'p_dagen': 365}).encode(),
                                 headers={'apikey': SLEUTEL, 'Authorization': f'Bearer {SLEUTEL}', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            print(f'anonimiseren: {r.read().decode()} feedbackmeldingen van meer dan 12 maanden geleden losgekoppeld')
    except Exception as e:
        print(f'anonimiseren feedback: overgeslagen ({type(e).__name__})')
