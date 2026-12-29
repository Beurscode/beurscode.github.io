"""'Beleg je startkapitaal': dagelijkse controle, gestart door de koersjob.

- Staat een belegging 10% of meer onder haar hoogste stand sinds de aankoop, dan krijgt de speler één korte e-mail
  (per top één keer). De details staan in de app.
- In de eerste dagen van een nieuwe maand: een e-mail dat het maandrapport klaarstaat.
- Herinnering (pushmelding) als een speler 3 dagen geen nieuw level afwerkte, zolang de eindtest niet gehaald is.

Sleutels komen uit GitHub Secrets en worden nooit getoond. Zonder mailinstellingen (MAIL_SMTP_*) wordt er niets
verstuurd en ook niets als verstuurd genoteerd, zodat het later alsnog kan.
"""
import push
import datetime, json, os, smtplib, ssl, sys, urllib.request, urllib.error
from email.message import EmailMessage

URL = os.environ.get('SUPABASE_URL', '').rstrip('/')
SLEUTEL = os.environ.get('SUPABASE_SECRET_KEY', '')
APP = 'https://beurscode.github.io/'
HIER = os.path.dirname(__file__)
MAANDEN = ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus', 'september', 'oktober', 'november', 'december']


def api(pad, methode='GET', body=None):
    req = urllib.request.Request(URL + pad, method=methode, data=json.dumps(body).encode() if body is not None else None,
                                 headers={'apikey': SLEUTEL, 'Authorization': f'Bearer {SLEUTEL}', 'Content-Type': 'application/json',
                                          'Prefer': 'return=minimal'})
    with urllib.request.urlopen(req, timeout=60) as r:
        tekst = r.read().decode('utf-8')
        return json.loads(tekst) if tekst else None


def mail_klaar():
    return all(os.environ.get(k) for k in ('MAIL_SMTP_HOST', 'MAIL_SMTP_USER', 'MAIL_SMTP_PASS'))


def stuur(aan, onderwerp, tekst):
    if not mail_klaar():
        print(f'  (geen mailinstellingen: niet verstuurd) {onderwerp}')
        return False
    m = EmailMessage()
    m['Subject'] = onderwerp
    m['From'] = os.environ.get('MAIL_VAN') or os.environ['MAIL_SMTP_USER']
    m['To'] = aan
    m.set_content(tekst)
    poort = int(os.environ.get('MAIL_SMTP_PORT') or 465)
    if poort == 465:
        with smtplib.SMTP_SSL(os.environ['MAIL_SMTP_HOST'], poort, context=ssl.create_default_context()) as s:
            s.login(os.environ['MAIL_SMTP_USER'], os.environ['MAIL_SMTP_PASS']); s.send_message(m)
    else:
        with smtplib.SMTP(os.environ['MAIL_SMTP_HOST'], poort) as s:
            s.starttls(context=ssl.create_default_context())
            s.login(os.environ['MAIL_SMTP_USER'], os.environ['MAIL_SMTP_PASS']); s.send_message(m)
    print(f'  verstuurd: {onderwerp}')
    return True


def zoek_ouders(uitnodigingen, leden, gebruikers):
    """Per kind de ouders die de mails krijgen: die van de gezinslink, en elke speler die als ouder aan het gezin gekoppeld is.
    Wie zelf als ouder speelt, staat hier niet in: die krijgt de mails over de eigen portefeuille op het eigen adres."""
    uit = {}
    for u in uitnodigingen:
        van_gezin = [g for g in leden if g['code'] == u['code']]
        adressen = {u['email'].lower(): u.get('voornaam_ouder') or ''}
        for g in van_gezin:
            adres = (gebruikers.get(g['speler']) or {}).get('email')
            if g.get('ouder') and adres:
                adressen.setdefault(adres.lower(), g['voornaam'])
        tweede = (u.get('tweede_email') or '').lower()
        extra = tweede if tweede and tweede not in adressen else None
        if extra:
            adressen[extra] = ''
        for g in van_gezin:
            if not g.get('ouder'):
                uit[g['speler']] = [{'email': a, 'ouder': naam, 'kind': g['voornaam'], 'tweede': a == extra} for a, naam in adressen.items()]
    return uit


def stuur_allen(lezers, maak):
    """Elke lezer een eigen mail. Lukt er één niet, dan gaan de andere toch door."""
    gelukt = False
    for l in lezers:
        try:
            onderwerp, tekst = maak(l)
            if l.get('tweede'):
                tekst += '\n\nJe krijgt deze mail omdat je opgegeven bent als tweede ouder. Liever geen rapporten meer? Antwoord dan op deze mail.'
            gelukt = stuur(l['email'], onderwerp, tekst) or gelukt
        except Exception as e:
            print(f'  niet verstuurd ({type(e).__name__})')
    return gelukt


def dalingen(port, koersen):
    """Per belegging: (sleutel, naam, daling t.o.v. de top sinds aankoop, datum van de top) als die daling >= 10%."""
    uit = []
    for k, a in port['aankoop'].items():
        b = koersen['beleggingen'].get(k)
        if k == 'spaar' or not b or not a.get('stukken'):
            continue
        reeks = [(d, v) for d, v in b['punten'] if d >= a['datum']]
        if not reeks:
            continue
        top_d, top = max([(a['datum'], a['koers'])] + reeks, key=lambda x: x[1])
        nu = reeks[-1][1]
        if nu <= top * 0.9:
            uit.append((k, b.get('zin', b['naam']), 1 - nu / top, top_d))
    return uit


def herinneringen():
    """Pushmelding als een speler 3 dagen geen nieuw level afwerkte en de eindtest nog niet haalde.
    Eén keer per pauze (sleutel: de dag van het laatste level), enkel op toestellen waar de speler meldingen aanzette."""
    geheim, toestellen = push.laad(api)
    if not geheim or not toestellen:
        return
    gemeld = {(m['speler'], m['sleutel']) for m in (api('/rest/v1/bonus_meldingen?select=speler,sleutel&soort=eq.herinnering') or [])}
    per = {}
    for r in api('/rest/v1/voortgang?select=speler,level,afgewerkt_op&afgewerkt=eq.true') or []:
        per.setdefault(r['speler'], []).append(r)
    vandaag = datetime.date.today()
    for speler, rijen in per.items():
        levels = {r['level'] for r in rijen if 1 <= r['level'] <= 16}
        if not toestellen.get(speler) or not levels or any(r['level'] == 17 for r in rijen):
            continue
        data = [datetime.datetime.fromisoformat(r['afgewerkt_op'].replace('Z', '+00:00')).date() for r in rijen if r.get('afgewerkt_op') and r['level'] <= 17]
        if not data:
            continue
        laatste = max(data)
        if (vandaag - laatste).days < 3 or (speler, laatste.isoformat()) in gemeld:
            continue
        tekst = 'Je volgende level staat klaar. Speel verder aan je code.' if len(levels) < 16 else 'Je hebt alle 16 getallen. De eindtest wacht op je.'
        print(f'herinnering {speler[:8]}…')
        if push.stuur_push(api, geheim, toestellen[speler], 'Beurscode', tekst):
            api('/rest/v1/bonus_meldingen', 'POST', {'speler': speler, 'soort': 'herinnering', 'sleutel': laatste.isoformat(), 'verstuurd': True})


def main():
    if not URL or not SLEUTEL:
        print('bonus: geen Supabase-sleutel, overgeslagen'); return
    try:
        porten = api('/rest/v1/bonus_portefeuille?select=*')
    except urllib.error.HTTPError as e:
        print(f'bonus: tabel nog niet klaar of geen toegang ({e.code}), overgeslagen'); return
    try:
        herinneringen()
    except Exception as e:
        print(f'herinnering: overgeslagen ({type(e).__name__})')
    if not porten:
        print('bonus: nog geen verdelingen'); return
    koersen = json.load(open(os.path.join(HIER, '..', 'app', 'data', 'bonus.json'), encoding='utf-8'))
    try:
        gebruikers = {u['id']: {'email': u.get('email'), 'kind': (u.get('user_metadata') or {}).get('voornaam') or ''}
                      for u in api('/auth/v1/admin/users?per_page=200').get('users', [])}
    except Exception as e:
        print(f'bonus: e-mailadressen niet op te halen ({type(e).__name__})'); gebruikers = {}
    ouders_van = {}
    try:
        ouders_van = zoek_ouders(api('/rest/v1/uitnodigingen?select=*') or [],
                                 api('/rest/v1/gezin_leden?select=speler,code,voornaam,ouder') or [], gebruikers)
    except Exception as e:
        print(f'bonus: gezinslinks niet op te halen ({type(e).__name__})')
    gemeld = {(m['speler'], m['soort'], m['sleutel']) for m in (api('/rest/v1/bonus_meldingen?select=speler,soort,sleutel&verstuurd=eq.true') or [])}
    push_sleutel, toestellen = push.laad(api)
    vandaag = datetime.date.today()
    for p in porten:
        g = gebruikers.get(p['speler'])
        lezers = ouders_van.get(p['speler']) or ([g] if g and g.get('email') else [])
        start = datetime.date.fromisoformat(p['start'])
        if vandaag > start + datetime.timedelta(days=400):
            continue
        print(f'speler {p["speler"][:8]}…')
        # Maandrapport: de eerste dagen van een nieuwe maand, over de vorige maand, als de speler toen al belegde.
        vorige = (vandaag.replace(day=1) - datetime.timedelta(days=1))
        maand = vorige.strftime('%Y-%m')
        rapport = vandaag.day <= 5 and start <= vorige
        # Pushmelding naar de speler zelf, enkel als die dat aanzette. Geen bedragen: ze is zichtbaar op een vergrendeld scherm.
        if rapport and push_sleutel and toestellen.get(p['speler']) and (p['speler'], 'push_rapport', maand) not in gemeld:
            if push.stuur_push(api, push_sleutel, toestellen[p['speler']], 'Beurscode', f'Je rapport van {MAANDEN[vorige.month - 1]} staat klaar.'):
                api('/rest/v1/bonus_meldingen', 'POST', {'speler': p['speler'], 'soort': 'push_rapport', 'sleutel': maand, 'verstuurd': True})
        if not lezers:
            continue
        for k, naam, daling, top_d in dalingen(p, koersen):
            sleutel = f'{k}:{top_d}'
            if (p['speler'], 'daling10', sleutel) in gemeld:
                continue
            if stuur_allen(lezers, lambda l: mail_daling(l, naam, daling)):
                api('/rest/v1/bonus_meldingen', 'POST', {'speler': p['speler'], 'soort': 'daling10', 'sleutel': sleutel, 'verstuurd': True,
                                                         'inhoud': {'belegging': k, 'daling': round(daling, 4), 'top': top_d}})
        if rapport and (p['speler'], 'maandrapport', maand) not in gemeld:
            if stuur_allen(lezers, lambda l: mail_rapport(l, vorige, maand_nr(start, vorige))):
                api('/rest/v1/bonus_meldingen', 'POST', {'speler': p['speler'], 'soort': 'maandrapport', 'sleutel': maand, 'verstuurd': True})


# Gespreksideeën voor de ouder, één per maand van het bonusjaar. Neutraal: vragen stellen, geen advies.
GESPREKSIDEEEN = [
    'Vraag waarom {kind} de € 1.000 zo verdeelde. Zou {kind} na een maand nog hetzelfde kiezen?',
    'Welke belegging steeg of daalde deze maand het meest? Vraag of {kind} dat had verwacht, en waarom wel of niet.',
    'Laat {kind} uitleggen hoe de rentesneeuwbal werkt, en reken samen uit wat een bedrag na veertig jaar kan worden.',
    'Vertel eens over je eigen eerste ervaringen met geld of beleggen. Wat zou je nu anders doen?',
    'Kijk samen wat je vandaag kan kopen met € 100, en wat dat een paar jaar geleden was. Hoe komt het verschil?',
    'Vraag hoe het voelt als een belegging daalt. Wat zou {kind} doen als het echt geld was?',
    'Zoek samen de kosten op van een rekening of product dat jullie zelf hebben. Wat kost het per jaar?',
    'Bekijk samen een reclame of bericht over snel rijk worden. Welke signalen van oplichting herkent {kind}?',
    'Welke bedrijven gebruikt {kind} elke dag? Zoek samen op of ze op de beurs staan.',
    'Praat over doelen: waarvoor zou {kind} later willen sparen, en hoeveel tijd is er nog?',
    'Vergelijk samen jullie portefeuilles in de app. Wie zakte het diepst onderweg, en hoe voelde dat? Laat {kind} uitleggen wat spreiden daarmee te maken heeft.',
    'Kijk samen terug op het jaar. Wat verraste het meest? Wat zou {kind} volgende keer anders doen?',
]


def maand_nr(start, maand):
    """Hoeveelste maand van het bonusjaar (1 tot 12) het rapport over 'maand' is."""
    return max(1, min(12, (maand.year - start.year) * 12 + maand.month - start.month + 1))


def mail_daling(g, naam, daling):
    """Mail als een belegging 10% of meer onder haar top staat. Via een gezinslink: aan de ouder; anders: aan de speler."""
    pct = round(daling * 100)
    if 'ouder' in g:
        kind = g['kind']
        return (f'Beurscode: bij {kind} staat {naam} 10% onder de top',
                f'Hallo{(" " + g["ouder"]) if g["ouder"] else ""},\n\n'
                f'De belegging van {kind} in {naam} staat nu {pct}% onder haar hoogste stand sinds de aankoop.\n\n'
                f'Dalingen van 10% of meer komen geregeld voor. De verdeling ligt vast voor een jaar, dus {kind} hoeft niets te doen. '
                f'Misschien een goed moment om samen even in de app te kijken:\n{APP}\n\n'
                f'Gespreksidee: vraag hoe {kind} zich voelt bij deze daling, en wat {kind} zou doen als het echt geld was. Er is geen goed of fout antwoord.\n\nTot in de app!')
    return (f'Beurscode: {naam[0].upper() + naam[1:]} staat 10% onder de top',
            f'Hallo{(" " + g["kind"]) if g.get("kind") else ""},\n\nJe belegging in {naam} in de portefeuille van je startkapitaal staat nu {pct}% onder haar hoogste stand '
            f'sinds je aankoop.\n\nDalingen van 10% of meer komen geregeld voor. Je verdeling ligt vast voor een jaar, '
            f'dus je hoeft niets te doen. In de app zie je hoe je hele portefeuille ervoor staat:\n{APP}\n\nTot in de app!')


def mail_rapport(g, maand, nr=1):
    """Mail dat het maandrapport klaarstaat."""
    m = f'{MAANDEN[maand.month - 1]} {maand.year}'
    if 'ouder' in g:
        kind = g['kind']
        return (f'Beurscode: het rapport van {MAANDEN[maand.month - 1]} van {kind} staat klaar',
                f'Hallo{(" " + g["ouder"]) if g["ouder"] else ""},\n\n'
                f'Het rapport van {m} over de portefeuille van het startkapitaal van {kind} staat klaar in de app:\n{APP}\n\n'
                f'Je ziet er hoeveel elke belegging waard is, en hoe dat veranderde. Misschien leuk om het samen te bekijken.\n\n'
                f'Gespreksidee van de maand: {GESPREKSIDEEEN[nr - 1].format(kind=kind)}\n\nPraat er samen over verder.')
    return (f'Beurscode: je rapport van {MAANDEN[maand.month - 1]} staat klaar',
            f'Hallo{(" " + g["kind"]) if g.get("kind") else ""},\n\nJe rapport van {m} over de portefeuille van je startkapitaal staat klaar in de app:\n{APP}\n\n'
            f'Je ziet er hoeveel elke belegging waard is, en hoe dat veranderde.\n\nTot in de app!')

if __name__ == '__main__':
    try:
        main()
    except Exception as e:  # de koersjob mag hier niet op mislukken
        print(f'bonus: fout ({type(e).__name__}: {e})'); sys.exit(0)
