"""Zet elke open melding uit de app in een kaartje (issue) en houdt 'opgelost' aan beide kanten gelijk.
Werkt enkel in een privé-repo. In het logboek komen enkel aantallen."""
import json, os, re, sys, urllib.error, urllib.request

SB = os.environ.get('SUPABASE_URL', 'https://hijzhdwcoybapwswkvws.supabase.co')
SLEUTEL = 'sb_publishable_MS90vllrEn3B7QB3tkAIiw_uNNSxe6B'  # openbare sleutel, staat ook in de app
GH = os.environ.get('GITHUB_API_URL', 'https://api.github.com'); REPO = os.environ['GITHUB_REPOSITORY']
CODE = os.environ.get('FEEDBACK_CODE', '').strip()
SOORT = {'tekst': 'Tekst', 'werkt_niet': 'Werkt niet', 'geluid': 'Geluid', 'te_moeilijk': 'Te moeilijk', 'te_makkelijk': 'Te makkelijk', 'idee': 'Idee'}


def vraag(url, koppen, data=None, methode=None):
    r = urllib.request.Request(url, None if data is None else json.dumps(data).encode(), {'Content-Type': 'application/json', **koppen}, method=methode)
    with urllib.request.urlopen(r, timeout=30) as a:
        return json.loads(a.read() or b'null')


def sb(functie, **data):
    try:
        return vraag(f'{SB}/rest/v1/rpc/{functie}', {'apikey': SLEUTEL}, {'p_code': CODE, **data})
    except urllib.error.HTTPError as e:
        t = e.read().decode(errors='replace')
        sys.exit('De code klopt niet: kijk het geheim FEEDBACK_CODE na.' if 'Code klopt niet' in t else 'Voer eerst feedback_doorgeefluik.sql uit.' if e.code == 404 else f'Databank antwoordt met fout {e.code}.')


def gh(pad, data=None, methode=None):
    return vraag(f'{GH}/repos/{REPO}{pad}', {'Authorization': f"Bearer {os.environ['GITHUB_TOKEN']}", 'Accept': 'application/vnd.github+json'}, data, methode)


def kaartje(f):
    tekst = (f.get('tekst') or '(geen uitleg)').replace('`', "'")
    regel = lambda naam, *w: f"- **{naam}:** {' · '.join(str(x) for x in w if x)}" if any(w) else None
    lijf = ['Wat de speler schreef:', '', '```text', tekst, '```', '', regel('Plaats', f.get('plaats') or f.get('scherm')), regel('Wie', f.get('wie'), f.get('niveau')),
            regel('Toestel', f.get('toestel'), f.get('os'), f.get('browser'), f.get('kleur')), regel('Versie', f.get('versie')), regel('Tijd', (f.get('tijd') or '')[:16].replace('T', ' ') + ' UTC'), '', f"<!-- melding:{f['id']} -->"]
    soort = SOORT.get(f['soort'], f['soort']); kort = ' '.join(tekst.split())
    titel = f"{soort} · {f.get('plaats') or f.get('scherm') or 'app'} · {kort[:60]}{'…' if len(kort) > 60 else ''}".replace('@', '(at)')
    return {'title': titel, 'body': '\n'.join(r for r in lijf if r is not None), 'labels': [x for x in ['melding', soort, f.get('wie'), f.get('niveau')] if x]}


def main():
    if not CODE: sys.exit('Het geheim FEEDBACK_CODE ontbreekt.')
    if not gh('')['private']: sys.exit('Deze repo is openbaar. Zet ze eerst op privé: spelers typen de tekst zelf.')
    bestaand, blad = {}, 1
    while True:
        deel = gh(f'/issues?state=all&labels=melding&per_page=100&page={blad}')
        for i in deel:
            m = re.search(r'<!-- melding:([0-9a-f-]+) -->', i.get('body') or '')
            if m: bestaand[m[1]] = i
        if len(deel) < 100: break
        blad += 1
    nieuw = dicht = 0; klaar = []
    for f in sb('feedback_ophalen'):
        i = bestaand.get(str(f['id']))
        if f['opgelost']:
            if i and i['state'] == 'open': gh(f"/issues/{i['number']}", {'state': 'closed'}, 'PATCH'); dicht += 1
        elif not i: gh('/issues', kaartje(f)); nieuw += 1
        elif i['state'] == 'closed': klaar.append(str(f['id']))
    af = sb('feedback_afvinken', p_ids=klaar) if klaar else 0
    print(f'{nieuw} nieuwe kaartjes, {dicht} kaartjes gesloten, {af} meldingen afgevinkt')


if __name__ == '__main__':
    main()
