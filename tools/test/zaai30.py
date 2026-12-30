"""Verzint 30 spelers met zes weken gebruik en schrijft SQL (voor een lokale Postgres, zie LEESMIJ.md). Alles is verzonnen."""
import json, random, datetime as dt
random.seed(7); L = {n: json.load(open(f'/home/claude/beleggingsapp/app/content/level{n}.json')) for n in range(1, 17)}; E = json.load(open('/home/claude/beleggingsapp/app/content/eindtest.json'))
q = lambda x: 'null' if x is None else ('true' if x is True else 'false' if x is False else str(x) if isinstance(x, (int, float)) else "'" + (json.dumps(x, ensure_ascii=False) if isinstance(x, (dict, list)) else str(x)).replace("'", "''") + "'")
nu = dt.datetime.now(dt.timezone.utc); T = {k: [] for k in ('auth.users(id,email,raw_user_meta_data)', 'public.profielen(id,rol,niveau,aangemaakt)', 'public.uitnodigingen(code,voornaam_ouder,email)', 'public.gezin_leden(code,speler,ouder,geboortejaar,voornaam,login)', 'public.voortgang(speler,level,sterren,basis_juist,basis_totaal,extra_juist,extra_totaal,herhalingen,afgewerkt,afgewerkt_op)',
  'public.antwoorden(speler,level,vraag,soort,gekozen,juist,poging,duur_ms,tijd)', 'public.gebeurtenissen(speler,soort,level,waarde,tijd,versie,os,browser)', 'public.bezoeken(id,speler,begin_server,laatst_server,actief_s,laatste_scherm,schermen,toestel,os,browser,versie,laadtijd_ms,beginscherm)', 'public.feedback(id,speler,soort,tekst,plaats,level,onderdeel,zin,vraag,tijd,opgelost)')}
V = lambda t, *r: next(T[k] for k in T if k.split('(')[0] == 'public.' + t or k.split('(')[0] == t).append('(' + ','.join(q(x.isoformat() if isinstance(x, dt.datetime) else x) for x in r) + ')')
namen = 'Lotte Sam Noor Finn Emma Jef Mila Stan Anna Wout Julie Seppe Fien Milan Elise Arne Lina Tuur Roos Lars Amber Kobe Nina Vic Hanne Bram Jules Marie Wim Els'.split()
moeilijk = {}
def vraag(u, t, n, c, soort, kan, poging=1):
    v = (L[n]['vragen'] if n < 17 else None); vv = v[c] if v else next(x for th in E['themas'] for x in th['basis'] + th['verdieping'] if x['code'] == c)
    m = moeilijk.setdefault((n, c), random.uniform(-.35, .2)); juist = random.random() < min(.98, max(.1, kan + m)); o = vv['opties']
    g = o[vv['juist']] if juist else random.choices([x for i, x in enumerate(o) if i != vv['juist']], [5, 1] if len(o) > 2 else [1])[0]
    V('antwoorden', u, n, c if soort != 'terugblik' else f'L{n}-{c}', soort, g, juist, poging, random.randint(4000, 38000), t); return juist
for i, naam in enumerate(namen):
    u = f'00000000-0000-0000-0000-{i + 1:012d}'; ouder = i >= 28; jaar = random.randint(1975, 1985) if ouder else random.randint(2009, 2014); niv = 'verdieping' if (jaar <= 2011 and not ouder) else 'basis'
    start = nu - dt.timedelta(days=random.randint(2, 42), hours=random.randint(0, 12)); code = f'gezin{i // 2:02d}'
    V('auth.users', u, f's{i}@x.be', {'voornaam': naam, 'geboortejaar': jaar, 'rol': 'ouder' if ouder else 'kind'}); V('profielen', u, 'speler', niv, start)
    if i % 2 == 0: V('uitnodigingen', code, f'Ouder{i // 2}', f'o{i // 2}@x.be')
    V('gezin_leden', code, u, ouder, jaar, naam, f's{i}')
    kan = random.uniform(.6, .95); doel = min(16, int(random.expovariate(1 / 8)) + (0 if random.random() < .1 else 1)); os_, br, toe = random.choice([('iOS 18', 'Safari 18', 'iphone'), ('Android 14', 'Chrome 131', 'android'), ('Android 10', 'Chrome 130', 'android'), ('iPadOS', 'Safari 18', 'ipad')])
    ev = lambda s, n, w, t: V('gebeurtenissen', u, s, n, w, t, 'kdk-abc', os_, br)
    t = start; ev('rondleiding', None, {'deel': 'thuis', 'hoe': random.choice(['klaar', 'klaar', 'overgeslagen']), 'stap': 2, 'stappen': 4, 'gevraagd': False}, t); n = 1; b = 0
    while n <= doel and t < nu:
        b += 1; begin = t; act = 0; sch = [['leerpad', random.randint(5000, 40000)]]
        for _ in range(random.choice([1, 1, 2, 3])):
            if n > doel: break
            d = L[n]; ev('level_gestart', n, {'hervat': False}, t); ond = {'start': 15, 'terugblik': 40}
            for j, bl in enumerate(d['blokjes'], 1):
                ond[f'blok{j}'] = random.randint(50, 190) + (60 if (n, j) in ((5, 2), (9, 2)) else 0)
                for k in bl['kaarten']:
                    vis = k.get('visual'); 
                    if vis: ev('animatie', n, {'beeld': (vis if isinstance(vis, str) else vis.get('type', 'beeld'))[:40], 'volledig': random.random() < .85, 'duur_s': random.randint(3, 40)}, t + dt.timedelta(seconds=30 * j))
                if random.random() < (.1 if (n, j) == (5, 2) else .015): ev('level_gestopt', n, {'onderdeel': f'blok{j}', 'actief_s': random.randint(60, 400)}, t); ev('level_verder', n, {'keuze': random.choice(['verder', 'verder', 'opnieuw']), 'dagen': 1, 'onderdeel': f'blok{j}'}, t)
            sim = (d.get('simulatie') or {}).get('type', 'gsm'); ev('sim_gestart', n, {'sim': sim}, t); ond['simulatie'] = random.randint(40, 160); ev('sim_klaar', n, {'sim': sim, 'keuzes': [random.choice(list((d.get('simulatie') or {'coach': {'start': 1}})['coach']))], 'duur_s': ond['simulatie']}, t)
            ond['vragen'] = 0; bj = bt = ej = et = 0; bezig = t + dt.timedelta(seconds=400)
            if n > 1:
                for _ in range(2): m = random.randint(1, n - 1); vraag(u, t, m, random.choice([c for c in L[m]['vragen'] if c[0] == 'B']), 'terugblik', kan - .05)
            for bl in d['blokjes']:
                for c in bl['vragen']: bt += 1; ok = vraag(u, bezig, n, c, 'basis', kan); bj += ok; ond['vragen'] += 18
                if niv == 'verdieping':
                    for c in bl.get('extra') or []: et += 1; ej += vraag(u, bezig, n, c, 'extra', kan - .1); ond['vragen'] += 22
            s = sum(ond.values()); act += s; t += dt.timedelta(seconds=s + 30); sch += [[f'L{n}-blok1', 90000], [f'L{n}-vragen', 80000]]
            V('voortgang', u, n, 3 if bj == bt else 2 if bj / bt >= .7 else 1, bj, bt, ej, et, int(bj / bt < .7), True, t); ev('level_afgewerkt', n, {'actief_s': s, 'duur_s': s, 'herhalingen': int(bj / bt < .7), 'stem_aan': random.random() < .7, 'terug': random.randint(0, 4), 'vooruit': 0, 'overslaan': random.randint(0, 8), 'onderdelen': ond}, t); ev('getal_ontcijferd', n, {'duur_s': random.randint(6, 40)}, t)
            if n in (2, 9): ev('tevreden', n, {'score': random.choices([1, 2, 3, 4, 5], [1, 3, 8, 9, 5] if n == 2 else [2, 5, 8, 6, 2])[0]}, t)
            ev('knop', n, {'knop': random.choice(['volgend_level', 'pauze_nemen', 'toch_verder'])}, t); n += 1
        if n == 17 and random.random() < .9:
            sc = 0
            for th in E['themas']:
                for x in (random.sample(th['basis'], 1) + random.sample(th['verdieping'], 1)) if niv == 'verdieping' else random.sample(th['basis'], 2): sc += vraag(u, t, 17, x['code'], 'basis', kan)
            ev('eindtest_poging', 17, {'score': sc, 'geslaagd': sc >= 14, 'duur_s': 420}, t); V('voortgang', u, 17, 0, sc, 20, 0, 0, 1, sc >= 14, t)
            if sc >= 14: ev('kluis_geopend', None, None, t); ev('tevreden', 17, {'score': random.choice([3, 4, 5, 5])}, t)
        if random.random() < .05: ev('fout', n if n < 17 else 16, {'soort': random.choice(['js', 'audio', 'traag']), 'bericht': random.choice(['Opname ontbreekt', 'x is niet gedefinieerd']), 'bron': 'level.js:12', 'scherm': 'L3-blok1'}, t)
        V('bezoeken', f'bezoek-{i}-{b}', u, begin, t, act + 40, random.choice(['leerpad', 'leerpad', f'L{min(n, 16)}-blok1', 'ik']), sch, toe, os_, br, 'kdk-abc', random.randint(600, 4200), random.random() < .6)
        t += dt.timedelta(days=random.choice([1, 1, 2, 3, 6]), hours=random.randint(-3, 3))
for k in range(14):
    n, z = random.choice([(5, 'l5-b2-2'), (5, 'l5-b2-2'), (3, 'l3-b1-2'), (9, 'l9-b2-1')]); V('feedback', f'10000000-0000-0000-0000-{k:012d}', f'00000000-0000-0000-0000-{random.randint(1, 28):012d}', random.choice(['te_moeilijk', 'te_moeilijk', 'tekst', 'idee', 'werkt_niet']), random.choice(['Ik snap dit niet goed', 'Te veel cijfers <b>na elkaar</b>', 'Mag dit trager?']), f'L{n} · blok{z[4]} · zin {z}', n, f'blok{z[4]}', z, None, nu - dt.timedelta(days=random.randint(0, 20)), k % 3 == 0)
print("truncate auth.users, public.uitnodigingen, public.gebeurtenissen, public.bezoeken cascade; set session_replication_role = replica;")
for k, r in T.items():
    for a in range(0, len(r), 400): print(f'insert into {k} values {",".join(r[a:a + 400])};')
print("insert into auth.users(id,email) values ('99999999-0000-0000-0000-000000000009','b@x.be'); insert into public.profielen(id,rol) values ('99999999-0000-0000-0000-000000000009','beheerder'); set session_replication_role = origin;")
