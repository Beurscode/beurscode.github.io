"""Haalt echte koershistoriek op bij MSCI (officiële index-eindstanden per maand) en bewaart die in tools/data.
Draait in GitHub Actions (workflow 'Koersen ophalen'); de app zelf leest niets van buiten.
Bron: MSCI End of Day Index Data (app2.msci.com), index 990100 = MSCI World, 664204 = MSCI ACWI IMI, netto (NETR), in euro."""
import json, os, sys, urllib.request, datetime

# Sinds 30 december 2026 staat het ophalen bij MSCI, Yahoo en Stooq STIL: hun voorwaarden laten automatisch ophalen of
# doorgeven niet zomaar toe. De bestaande reeksen in tools/data blijven staan. Pas weer aanzetten met een bron (of een
# toestemming) die hergebruik toelaat. De cijfers van de ECB (spaarrente, wisselkoers) worden wel nog opgehaald.
STIL = True

INDEXEN = {'msci_world_eur_netr': '990100', 'msci_acwi_imi_eur_netr': '664204'}
EINDE = datetime.date.today().strftime('%Y%m%d')
URL = ('https://app2.msci.com/products/service/index/indexmaster/getLevelDataForGraph?currency_symbol=EUR'
       '&index_variant=NETR&start_date=19991231&end_date={einde}&data_frequency=END_OF_MONTH&index_codes={code}')
MAP = os.path.join(os.path.dirname(__file__), 'data')

def haal(code, url=None):
    url = url or URL.format(einde=EINDE, code=code)
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (beleggingsapp koersjob)', 'Accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    reeks = data['indexes']['INDEX_LEVELS']
    return url, [{'datum': str(p['calc_date']), 'stand': p['level_eod']} for p in reeks]

os.makedirs(MAP, exist_ok=True)
fout = False
for naam, code in ({} if STIL else INDEXEN).items():
    try:
        url, reeks = haal(code)
    except Exception as e:  # geen geheimen in deze job; toon enkel het soort fout
        print(f'{naam}: ophalen mislukt ({type(e).__name__}: {e})'); fout = True; continue
    if len(reeks) < 100:
        print(f'{naam}: te weinig punten ({len(reeks)})'); fout = True; continue
    pad = os.path.join(MAP, f'{naam}_maand.json')
    with open(pad, 'w', encoding='utf-8') as f:
        json.dump({'bron': 'MSCI End of Day Index Data', 'url': url, 'opgehaald': datetime.date.today().isoformat(),
                   'index': code, 'munt': 'EUR', 'variant': 'netto (NETR)', 'frequentie': 'einde van de maand', 'reeks': reeks},
                  f, ensure_ascii=False, indent=0)
    print(f'{naam}: {len(reeks)} maandstanden, van {reeks[0]["datum"]} tot {reeks[-1]["datum"]}')
# Dagstanden rond corona (juni 2019 tot juni 2021), voor de grafiek 'Beurs zakt 30%' in level 14:
# met maandstanden zie je de laagste dag van maart 2020 niet.
DAG = URL.replace('start_date=19991231', 'start_date=20190531').replace('end_date={einde}', 'end_date=20210630').replace('END_OF_MONTH', 'DAILY')
try:
    if STIL: raise InterruptedError('staat stil')
    url, reeks = haal('990100', DAG.format(code='990100'))
    if len(reeks) < 400:
        raise ValueError(f'te weinig punten ({len(reeks)})')
    with open(os.path.join(MAP, 'msci_world_eur_netr_dag_2019_2021.json'), 'w', encoding='utf-8') as f:
        json.dump({'bron': 'MSCI End of Day Index Data', 'url': url, 'opgehaald': datetime.date.today().isoformat(),
                   'index': '990100', 'munt': 'EUR', 'variant': 'netto (NETR)', 'frequentie': 'elke beursdag', 'reeks': reeks},
                  f, ensure_ascii=False, indent=0)
    print(f'msci_world dagstanden: {len(reeks)}, van {reeks[0]["datum"]} tot {reeks[-1]["datum"]}')
except InterruptedError:
    print('MSCI, Yahoo en Stooq: ophalen staat stil, bestaande reeksen blijven staan')
except Exception as e:
    print(f'dagstanden: ophalen mislukt ({type(e).__name__}: {e})'); fout = True
# Spaarrente in België (ECB, MIR-statistiek): deposito's met opzegtermijn tot 3 maanden (= spaarrekeningen), gezinnen.
# Alle reeksen die passen worden bewaard, met hun sleutel; maak_koersen.py kiest de juiste.
try:
    ecb = 'https://data-api.ecb.europa.eu/service/data/MIR/M.BE.B.L23.....EUR.?format=csvdata&startPeriod=2003-01'
    req = urllib.request.Request(ecb, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'text/csv'})
    with urllib.request.urlopen(req, timeout=60) as r:
        tekst = r.read().decode('utf-8')
    import csv, io
    rijen = list(csv.DictReader(io.StringIO(tekst)))
    reeksen = {}
    for rij in rijen:
        reeksen.setdefault(rij['KEY'], {'titel': rij.get('TITLE', ''), 'punten': []})['punten'].append([rij['TIME_PERIOD'], rij['OBS_VALUE']])
    if not reeksen:
        raise ValueError('geen reeksen')
    with open(os.path.join(MAP, 'ecb_spaarrente_be.json'), 'w', encoding='utf-8') as f:
        json.dump({'bron': 'ECB Data Portal, MFI interest rate statistics (MIR)', 'url': ecb, 'opgehaald': datetime.date.today().isoformat(), 'reeksen': reeksen},
                  f, ensure_ascii=False, indent=0)
    print('spaarrente: ' + ', '.join(f'{k} ({len(v["punten"])})' for k, v in reeksen.items()))
except Exception as e:
    print(f'spaarrente: ophalen mislukt ({type(e).__name__}: {e})'); fout = True
# Wisselkoers euro-dollar (ECB, referentiekoers), stand op het einde van elke maand: om dollarcijfers om te rekenen naar euro.
try:
    url = 'https://data-api.ecb.europa.eu/service/data/EXR/M.USD.EUR.SP00.E?format=csvdata&startPeriod=2004-12'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'text/csv'})
    with urllib.request.urlopen(req, timeout=60) as r:
        tekst = r.read().decode('utf-8')
    import csv, io
    punten = [[rij['TIME_PERIOD'], rij['OBS_VALUE']] for rij in csv.DictReader(io.StringIO(tekst))]
    if not punten:
        raise ValueError('geen punten')
    with open(os.path.join(MAP, 'ecb_eurusd_maandeinde.json'), 'w', encoding='utf-8') as f:
        json.dump({'bron': 'ECB Data Portal, EXR.M.USD.EUR.SP00.E (dollar per euro, einde maand)', 'url': url, 'opgehaald': datetime.date.today().isoformat(), 'punten': punten},
                  f, ensure_ascii=False, indent=0)
    print(f'eurusd: {len(punten)} maanden, van {punten[0][0]} tot {punten[-1][0]}')
except Exception as e:
    print(f'eurusd: ophalen mislukt ({type(e).__name__}: {e})'); fout = True
# Bonuslevel: dagkoersen van echte ETF's in euro (de jaarlijkse kost zit al in de koers). Aan de gebruiker tonen we
# enkel de index. Eerst Yahoo Finance, anders Stooq.
BONUS = {'aandelen': ['IMIE.PA'], 'obligaties': ['AEGE.DE'], 'goud': ['SGLD.AS', 'SGLD.L'],
         'nasdaq': ['CNDX.AS', 'CNDX.L'], 'bitcoin': ['BITC.PA', 'BITC.AS', 'BITC.DE', 'BITC.SW']}
def yahoo(t):
    url = f'https://query1.finance.yahoo.com/v8/finance/chart/{t}?range=2y&interval=1d'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        d = json.loads(r.read().decode('utf-8'))['chart']['result'][0]
    munt = d['meta'].get('currency')
    tijd = d['timestamp']; slot = d['indicators'].get('adjclose', [{}])[0].get('adjclose') or d['indicators']['quote'][0]['close']
    punten = [[datetime.datetime.utcfromtimestamp(a).strftime('%Y-%m-%d'), round(b, 4)] for a, b in zip(tijd, slot) if b]
    return munt, punten
def stooq(t):
    url = f'https://stooq.com/q/d/l/?s={t.lower().replace(".as", ".nl").replace(".de", ".de")}&i=d'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        rijen = r.read().decode('utf-8').strip().split('\n')[1:]
    return None, [[x.split(',')[0], float(x.split(',')[4])] for x in rijen if x.count(',') >= 4]
# Lukt een ophaling niet, dan blijft de vorige reeks staan. De ticker van vorige keer gaat voor, zodat aankopen
# en latere koersen van hetzelfde product komen (behalve als die niet in euro was).
VORIG_PAD = os.path.join(MAP, 'bonus_etf_dag.json')
try:
    vorig = json.load(open(VORIG_PAD, encoding='utf-8'))['reeksen']
except Exception:
    vorig = {}
bonus = {}
for naam, tickers in ({} if STIL else BONUS).items():
    oud = vorig.get(naam, {})
    if oud.get('ticker') in tickers and oud.get('munt') in ('EUR', None):
        tickers = [oud['ticker']] + [t for t in tickers if t != oud['ticker']]
    for t in tickers:
        for bron, f in (('yahoo', yahoo), ('stooq', stooq)):
            try:
                munt, punten = f(t)
                if len(punten) > 100 and munt in ('EUR', None):
                    bonus[naam] = {'ticker': t, 'bron': bron, 'munt': munt, 'punten': punten}
                    print(f'bonus {naam}: {t} via {bron} ({munt}), {len(punten)} dagen, laatste {punten[-1]}')
                    break
                print(f'bonus {naam}: {t} via {bron}: te weinig punten ({len(punten)})')
            except Exception as e:
                print(f'bonus {naam}: {t} via {bron} mislukt ({type(e).__name__}: {e})')
        if naam in bonus: break
    if naam not in bonus and oud.get('ticker') in BONUS[naam] and oud.get('munt') in ('EUR', None) and oud.get('punten'):
        bonus[naam] = oud
        print(f'bonus {naam}: vorige reeks behouden ({oud.get("ticker")})')
if bonus:
    with open(os.path.join(MAP, 'bonus_etf_dag.json'), 'w', encoding='utf-8') as f:
        json.dump({'opgehaald': datetime.date.today().isoformat(), 'reeksen': bonus}, f, ensure_ascii=False, indent=0)
sys.exit(1 if fout else 0)
