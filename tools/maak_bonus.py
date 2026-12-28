"""Koersen voor het bonuslevel 'Beleg je € 1.000' (app/data/bonus.json).

In de achtergrond volgen we een echte ETF of ETP in euro: de jaarlijkse kost zit dan al in de koers.
De gebruiker ziet enkel de index of de belegging, geen ticker. Spaarrekening: gemiddelde Belgische spaarrente (ECB).
"""
import json, os

HIER = os.path.dirname(__file__)
DATA = os.path.join(HIER, 'data')
UIT = os.path.join(HIER, '..', 'app', 'data', 'bonus.json')

# Producten (beslist door de beheerder): IMIE, AEGE, SGLD (ETC), CNDX en BITC (CoinShares Physical Bitcoin, een ETN).
# Wat de gebruiker ziet, en welke beurstaks er geldt bij aankoop (Belgische TOB): 0,12% voor Ierse kapitalisatie-ETF's
# en ETN's (de bitcoin-ETP's zijn ETN's), 0,35% voor een goud-ETC. Bron: Wikifin en Test Aankoop (zie getallen.py).
INFO = {
    'spaar':      {'zin': 'je spaarrekening', 'naam': 'Spaarrekening', 'icoon': '🏦', 'uitleg': 'gemiddelde Belgische spaarrente', 'taks': 0.0, 'broker': 0},
    'obligaties': {'zin': 'wereldobligaties', 'naam': 'Wereldobligaties', 'icoon': '📄', 'uitleg': 'obligaties van landen en bedrijven uit de hele wereld', 'taks': 0.0012, 'broker': 2},
    'aandelen':   {'zin': 'wereldaandelen', 'naam': 'Wereldaandelen', 'icoon': '🌍', 'uitleg': 'volgt de MSCI ACWI IMI: duizenden bedrijven uit de hele wereld', 'taks': 0.0012, 'broker': 2},
    'goud':       {'zin': 'goud', 'naam': 'Goud', 'icoon': '🪙', 'uitleg': 'volgt de goudprijs', 'taks': 0.0035, 'broker': 2},
    'nasdaq':     {'zin': 'de Nasdaq-100', 'naam': 'Nasdaq-100', 'icoon': '💻', 'uitleg': 'volgt de Nasdaq-100', 'taks': 0.0012, 'broker': 2},
    'bitcoin':    {'zin': 'bitcoin', 'naam': 'Bitcoin', 'icoon': '₿', 'uitleg': 'volgt de bitcoinprijs', 'taks': 0.0012, 'broker': 2},
}


def maak():
    etf = json.load(open(os.path.join(DATA, 'bonus_etf_dag.json'), encoding='utf-8'))
    spaar = json.load(open(os.path.join(DATA, 'ecb_spaarrente_be.json'), encoding='utf-8'))['reeksen']['MIR.M.BE.B.L23.A.R.A.2250.EUR.N']['punten']
    uit = {'opgehaald': etf['opgehaald'], 'beleggingen': {}}
    for sleutel, info in INFO.items():
        rij = dict(info)
        if sleutel == 'spaar':
            rij['rente'] = [[m[:7], float(v)] for m, v in spaar if m >= '2024-01']  # % per jaar, per maand
        else:
            r = etf['reeksen'].get(sleutel)
            if not r or r.get('munt') not in ('EUR', None):
                continue
            rij['punten'] = [p for p in r['punten'] if p[0] >= '2025-06-01']
            rij['product'] = r['ticker']  # niet getoond; zo weten we achteraf welk product gevolgd werd
        uit['beleggingen'][sleutel] = rij
    os.makedirs(os.path.dirname(UIT), exist_ok=True)
    with open(UIT, 'w', encoding='utf-8') as f:
        json.dump(uit, f, ensure_ascii=False, separators=(',', ':'))
    print('bonus.json:', ', '.join(f"{k} ({len(v.get('punten', v.get('rente', [])))})" for k, v in uit['beleggingen'].items()))


if __name__ == '__main__':
    maak()
