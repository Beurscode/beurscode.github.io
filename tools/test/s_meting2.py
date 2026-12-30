exec(open('s_wiel.py').read())
p.wait_for_timeout(1000); verberg(True); p.wait_for_timeout(2500)
g = db['gebeurtenissen']
print('SOORTEN:', sorted({x['soort'] for x in g}))
for x in g:
    if x['soort'] in ('level_afgewerkt', 'sim_klaar', 'sim_gestart', 'getal_ontcijferd') or (x['soort'] == 'animatie'): print('  ', x['soort'], json.dumps(x.get('waarde'))[:300])
print('ANTWOORDEN:', [(a['vraag'], a['soort'], a.get('poging'), a.get('duur_ms')) for a in db['antwoorden']][:12])
