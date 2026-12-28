"""Tabel 'Wat het verleden toont' in level 16: jaarcijfers in euro over 20 jaar (2006–2025).

Bronnen per rij (zie ook de tab 'Bronnen en berekeningen'):
- Wereldaandelen: MSCI World in euro, netto, eindstanden per jaar uit tools/data/msci_world_eur_netr_maand.json.
- Wereldobligaties: 2016–2025 de jaarcijfers van de Bloomberg Global Aggregate in euro afgedekt zoals Vanguard ze
  publiceert (dezelfde reeks als KOERSEN.mixJaren); 2006–2015 de teruggerekende historiek van iShares Core Global
  Aggregate Bond EUR Hedged (EUNA) volgens lazyportfolioetf.com (dividenden herbelegd), nog na te kijken.
- Goud: LBMA-goudprijs in euro (Icaria Capital), zoals in de goudsimulatie.
- Nasdaq-100: totaalrendement in dollar per jaar. 2015–2024: Nasdaq-100 Index (XNDX) volgens de factsheet van Invesco QQQ.
  2025: Invesco QQQ +20,77% plus de kost van het fonds (0,18%). 2006–2014: koersverandering van de index plus het
  dividendrendement op het einde van het jaar, beide uit het prospectus van Invesco QQQ bij de SEC (bron: Nasdaq):
  totaal ≈ koers + dividendrendement × (1 + koers). Omgerekend naar euro met de ECB-koers euro-dollar eind elk jaar.
- Spaarrekening: gemiddelde Belgische spaarrente per jaar (ECB, MIR); vóór juli 2016 alleen de basisrente.
- Bitcoin: bestaat niet lang genoeg; enkel 2016–2025 (10 jaar).
"""
import json, os

HIER = os.path.dirname(__file__)
JAREN = list(range(2006, 2026))


def _eurusd():
    d = json.load(open(os.path.join(HIER, 'data', 'ecb_eurusd_maandeinde.json'), encoding='utf-8'))
    return {int(k[:4]): float(v) for k, v in d['punten'] if k.endswith('-12')}


def aandelen():
    d = json.load(open(os.path.join(HIER, 'data', 'msci_world_eur_netr_maand.json'), encoding='utf-8'))
    reeks = d['reeks'] if isinstance(d, dict) and 'reeks' in d else d
    eind = {}
    for p in reeks:
        dt, v = (p['datum'], p['stand']) if isinstance(p, dict) else (p[0], p[1])
        if str(dt)[4:6] == '12':
            eind[int(str(dt)[:4])] = float(v)
    return {j: (eind[j] / eind[j - 1] - 1) * 100 for j in JAREN}


OBLIGATIES_WAARDE = {2005: 9671.59, 2006: 9793.34, 2007: 10174.31, 2008: 10788.85, 2009: 11343.39, 2010: 11876.52,
                     2011: 12592.67, 2012: 13289.05, 2013: 13245.19, 2014: 14247.85, 2015: 14344.75, 2016: 14694.73,
                     2017: 14850.51, 2018: 14642.22, 2019: 15383.41, 2020: 15951.91, 2021: 15574.50, 2022: 13469.02,
                     2023: 14056.51, 2024: 14281.12, 2025: 14657.65}


# Vanguard, Bloomberg Global Aggregate in euro afgedekt, 2016–2025 (zie KOERSEN.mixJaren in app/js/koersen.js).
OBLIGATIES_VANGUARD = {2016: 2.45, 2017: 1.16, 2018: -1.14, 2019: 5.47, 2020: 4.92, 2021: -2.61, 2022: -14.95, 2023: 4.76,
                       2024: 0.92, 2025: 3.04}


def obligaties():
    w = OBLIGATIES_WAARDE
    return {j: OBLIGATIES_VANGUARD.get(j, (w[j] / w[j - 1] - 1) * 100) for j in JAREN}


GOUD = {2006: 10.4, 2007: 18.0, 2008: 10.3, 2009: 20.8, 2010: 39.3, 2011: 12.5, 2012: 6.2, 2013: -30.5, 2014: 13.7, 2015: -2.0,
        2016: 11.7, 2017: -1.0, 2018: 3.8, 2019: 20.7, 2020: 14.1, 2021: 3.7, 2022: 6.7, 2023: 10.6, 2024: 33.5, 2025: 48.0}


def goud():
    return dict(GOUD)


# Prospectus Invesco QQQ (SEC, 2024), bron Nasdaq: koersverandering en dividendrendement eind van het jaar, in %.
NASDAQ_KOERS = {2006: (6.79, 0.51), 2007: (18.67, 0.44), 2008: (-41.89, 0.93), 2009: (53.54, 0.65), 2010: (19.22, 0.81),
                2011: (2.70, 1.04), 2012: (16.82, 1.48), 2013: (34.99, 1.25), 2014: (17.94, 1.99)}
# Factsheet Invesco QQQ: Nasdaq-100 Index (XNDX), totaalrendement in dollar.
NASDAQ_XNDX = {2015: 9.75, 2016: 7.27, 2017: 32.99, 2018: 0.04, 2019: 39.46, 2020: 48.88, 2021: 27.51, 2022: -32.38,
               2023: 55.13, 2024: 25.88, 2025: 20.77 + 0.18}
NASDAQ_USD = {**{j: k + d * (1 + k / 100) for j, (k, d) in NASDAQ_KOERS.items()}, **NASDAQ_XNDX}


def nasdaq():
    fx = _eurusd()
    return {j: ((1 + r / 100) * fx[j - 1] / fx[j] - 1) * 100 for j, r in NASDAQ_USD.items()}


def spaar():
    d = json.load(open(os.path.join(HIER, 'data', 'ecb_spaarrente_be.json'), encoding='utf-8'))
    w = {m[:7]: float(v) for m, v in d['reeksen']['MIR.M.BE.B.L23.A.R.A.2250.EUR.N']['punten']}
    return {j: sum(w[f'{j}-{m:02d}'] for m in range(1, 13)) / 12 for j in JAREN}


# Bitcoin in euro: slotkoers in dollar (CoinMarketCap) gedeeld door de ECB-koers op het einde van het jaar.
BITCOIN_EUR_2016_2025 = {'eind 2015': 395, 'eind 2025': 74500, '2017': (998.33, 13657.23), '2018': -72.1}


def per_jaar(r):
    p = 1.0
    for v in r.values():
        p *= 1 + v / 100
    return (p ** (1 / len(r)) - 1) * 100


def slechtste(r):
    j = min(r, key=r.get)
    return j, r[j]


def beste(r):
    j = max(r, key=r.get)
    return j, r[j]


def bitcoin_beste():
    fx = _eurusd()
    a, b = BITCOIN_EUR_2016_2025['2017']
    return ((b / fx[2017]) / (a / fx[2016]) - 1) * 100


if __name__ == '__main__':
    import sys
    sys.path.insert(0, HIER)
    for naam, f in (('spaar', spaar), ('obligaties', obligaties), ('aandelen', aandelen), ('goud', goud), ('nasdaq', nasdaq)):
        r = f()
        print(f'{naam:10s} per jaar {per_jaar(r):6.2f}  slechtste {slechtste(r)}  beste {beste(r)}')
    print('bitcoin beste 2017', bitcoin_beste())
