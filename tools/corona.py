"""Dagstanden van MSCI World in euro (netto) rond corona, per week, met de top en de laagste dag erbij.
Gebruikt door maak_koersen.py (de reeks in de app) en maak_levels.py (waar het rode bolletje staat)."""
import json, os

PAD = os.path.join(os.path.dirname(__file__), 'data', 'msci_world_eur_netr_dag_2019_2021.json')


def reeks():
    dagen = json.load(open(PAD, encoding='utf-8'))['reeks']
    top = max((p for p in dagen if p['datum'] < '20200301'), key=lambda p: p['stand'])
    dal = min(dagen, key=lambda p: p['stand'])
    verk = verkoopdag(dagen, top)
    gekozen = [p for i, p in enumerate(dagen) if i % 5 == 0 or p in (top, dal, verk) or i == len(dagen) - 1]
    return gekozen, gekozen.index(top), gekozen.index(dal)


TERUG = '20200605'  # begin juni 2020: terug ingestapt
DREMPEL = 0.80  # verkopen zodra de koers 20% onder de top staat


def verkoopdag(dagen, top):
    """De eerste dag na de top waarop de koers 20% of meer onder de top sloot (9 maart 2020)."""
    return next(p for p in dagen if p['datum'] > top['datum'] and p['stand'] <= top['stand'] * DREMPEL)


def verkocht():
    """Dezelfde reeks voor wie verkoopt zodra de koers 20% onder de top staat en begin juni 2020 terug instapt (zonder kosten en taks)."""
    r, t, _ = reeks()
    v = r.index(verkoopdag(r, r[t]))
    terug = next(i for i, p in enumerate(r) if p['datum'] == TERUG)
    prijs = r[v]['stand']
    return [p['stand'] if i <= v else prijs if i <= terug else prijs * p['stand'] / r[terug]['stand'] for i, p in enumerate(r)]
