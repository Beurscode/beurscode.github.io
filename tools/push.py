"""Pushmeldingen naar toestellen waarop een speler ze zelf aanzette (zie supabase/pushmeldingen.sql).

Het sleutelpaar wordt één keer gemaakt en staat enkel in de databank; niets ervan wordt getoond."""
import base64, json
from urllib.parse import urlparse

# Enkel de meldingsdiensten van de browsers zelf: het adres komt van het toestel van de speler.
DIENSTEN = ('fcm.googleapis.com', '.push.apple.com', '.push.services.mozilla.com', '.notify.windows.com')
AFZENDER = 'https://vangoolpieter.github.io'  # wie de meldingen stuurt (verplicht veld; geen mailadres in de openbare code)


def toegelaten(endpoint):
    u = urlparse(endpoint)
    return u.scheme == 'https' and u.port in (None, 443) and any(u.hostname == d or (d[0] == '.' and (u.hostname or '').endswith(d)) for d in DIENSTEN)


def b64(b):
    return base64.urlsafe_b64encode(b).rstrip(b'=').decode()


def sleutel(api):
    """Het geheime deel van het sleutelpaar; maakt het paar de eerste keer aan."""
    rij = api('/rest/v1/push_sleutel?select=geheim')
    if rij:
        return rij[0]['geheim']
    from cryptography.hazmat.primitives import serialization as s
    from cryptography.hazmat.primitives.asymmetric import ec
    k = ec.generate_private_key(ec.SECP256R1())
    geheim = b64(k.private_numbers().private_value.to_bytes(32, 'big'))
    publiek = b64(k.public_key().public_bytes(s.Encoding.X962, s.PublicFormat.UncompressedPoint))
    api('/rest/v1/push_sleutel', 'POST', {'id': 1, 'publiek': publiek, 'geheim': geheim})
    print('push: sleutelpaar aangemaakt')
    return geheim


def laad(api):
    """(geheim, toestellen per speler), of (None, {}) als de tabellen er nog niet zijn."""
    try:
        geheim = sleutel(api)
        per = {}
        for t in api('/rest/v1/push_toestellen?select=*') or []:
            per.setdefault(t['speler'], []).append(t)
        return geheim, per
    except Exception as e:
        print(f'push: nog niet klaar ({type(e).__name__}), overgeslagen')
        return None, {}


def stuur_push(api, geheim, toestellen, titel, tekst):
    """Naar elk toestel van één speler. True als er minstens één aankwam bij de meldingsdienst."""
    from urllib.parse import quote
    from pywebpush import webpush, WebPushException
    gelukt = False
    for t in toestellen:
        if not toegelaten(t['endpoint']):
            continue
        try:
            webpush({'endpoint': t['endpoint'], 'keys': {'p256dh': t['p256dh'], 'auth': t['auth']}}, json.dumps({'titel': titel, 'tekst': tekst}),
                    vapid_private_key=geheim, vapid_claims={'sub': AFZENDER}, ttl=3 * 86400, timeout=20)
            gelukt = True
        except WebPushException as e:
            code = e.response.status_code if e.response is not None else 0
            if code in (404, 410):  # app verwijderd of meldingen uitgezet: toestel vergeten
                api('/rest/v1/push_toestellen?endpoint=eq.' + quote(t['endpoint'], safe=''), 'DELETE')
            print(f'  push niet aangekomen ({code})')
        except Exception as e:
            print(f'  push niet aangekomen ({type(e).__name__})')
    if gelukt:
        print('  push verstuurd')
    return gelukt
