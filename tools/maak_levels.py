"""Maakt app/content/level2.json t.e.m. level16.json uit de export van het document (lesteksten, vragenbank,
kraakteksten), aangevuld met wat het document niet bevat: de beelden per zin, rustpunten, de simulaties,
en tekstverbeteringen volgens de feedback op level 1 (geen verwijzingen naar latere levelnummers,
begrippen uitleggen voor ze in een vraag opduiken, ...).

Gebruik: python3 tools/maak_levels.py /pad/naar/export.md
Schrijft ook tools/tekstwijzigingen.json: welke zinnen veranderden, om het document mee bij te werken.
"""
import json, os, re, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import lees_document as ld

HIER = os.path.dirname(os.path.abspath(__file__))
UIT = os.path.join(HIER, '..', 'app', 'content')

# ---------- Hulpjes voor beelden ----------
def emoji(icoon, titel, tekst=None): return {'type': 'emoji', 'icoon': icoon, 'titel': titel, **({'tekst': tekst} if tekst else {})}
def kaarten(items, titel=None, kolommen=None, opeenvolgend=False, voetnoot=None):
    d = {'type': 'kaarten', 'items': [dict(zip(('icoon', 'titel', 'tekst'), it)) if isinstance(it, tuple) else it for it in items]}
    if titel: d['titel'] = titel
    if kolommen: d['kolommen'] = kolommen
    if opeenvolgend: d['opeenvolgend'] = True
    if voetnoot: d['voetnoot'] = voetnoot
    return d
def vergelijk(links, rechts, titel=None, voetnoot=None):
    k = lambda t: {'icoon': t[0], 'titel': t[1], 'regels': t[2], **({'accent': True} if len(t) > 3 and t[3] else {})}
    return {'type': 'vergelijk', 'links': k(links), 'rechts': k(rechts), **({'titel': titel} if titel else {}), **({'voetnoot': voetnoot} if voetnoot else {})}
def lijst(titel, regels, totaal=None, voetnoot=None):
    return {'type': 'lijst', 'titel': titel, 'regels': [{'label': a, 'waarde': b} for a, b in regels],
            **({'totaal': {'label': totaal[0], 'waarde': totaal[1]}} if totaal else {}), **({'voetnoot': voetnoot} if voetnoot else {})}
def teller(titel, stappen, **kw): return {'type': 'teller', 'titel': titel, 'stappen': stappen, **kw}
def staven(titel, items, **kw): return {'type': 'staven', 'titel': titel, 'items': items, **kw}
def stroom(titel, stappen): return {'type': 'stroom', 'titel': titel, 'stappen': [dict(zip(('icoon', 'titel', 'tekst'), s)) | ({'accent': True} if len(s) > 3 else {}) for s in stappen]}
def keuze(titel, opties, **kw): return {'type': 'keuze', 'titel': titel, 'opties': [{'label': a, 'resultaat': b, **({'kleur': c} if c else {})} for a, b, c in opties], **kw}
def afr1(x):
    """Afronden op één decimaal, een 5 naar boven (6,25 → 6,3)."""
    from decimal import Decimal, ROUND_HALF_UP
    return float(Decimal(str(round(x, 6))).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))


BENADERING = 'In euro, benadering op basis van jaarcijfers. Het verleden is geen garantie voor de toekomst.'
import corona as _corona
_cr, _ct, _cd = _corona.reeks()
CORONA_DAL = _cd / (len(_cr) - 1)
CORONA_VERKOCHT = [round(v / _cr[0]['stand'] * 1000, 1) for v in _corona.verkocht()]
CORONA_JAN2020 = next(i for i, p in enumerate(_cr) if p['datum'] >= '20200101') / (len(_cr) - 1)
CORONA_JAN2021 = next(i for i, p in enumerate(_cr) if p['datum'] >= '20210101') / (len(_cr) - 1)
MAANDSTANDEN = 'MSCI World in euro, met dividenden, stand op het einde van elke maand. Het verleden is geen garantie voor de toekomst.'

# Reeksen die in de beelden nodig zijn
WJ = {2016: 10.73, 2017: 7.51, 2018: -4.11, 2019: 30.02, 2020: 6.33, 2021: 31.07, 2022: -12.78, 2023: 19.60, 2024: 26.60, 2025: 6.77}  # MSCI World in euro, netto (factsheets MSCI)
OJ = {2016: 2.45, 2017: 1.16, 2018: -1.14, 2019: 5.47, 2020: 4.92, 2021: -2.61, 2022: -14.95, 2023: 4.76, 2024: 0.92, 2025: 3.04}  # Bloomberg Global Aggregate Float Adjusted and Scaled, in euro afgedekt (factsheet Vanguard Global Bond Index Fund)
def cum(jaar):
    v, out = 100, [100]
    for j in range(2016, 2026): v *= 1 + jaar[j] / 100; out.append(round(v, 1))
    return out
pos = lambda i, n: round(i / (n - 1), 3)
# Landen van de MSCI-indexen (indeling van MSCI), met de namen van de wereldkaart
ONTWIKKELD = ['Australia', 'Austria', 'Belgium', 'Canada', 'Denmark', 'Finland', 'France', 'Germany', 'Hong Kong', 'Ireland', 'Israel', 'Italy', 'Japan',
              'Netherlands', 'New Zealand', 'Norway', 'Portugal', 'Singapore', 'Spain', 'Sweden', 'Switzerland', 'United Kingdom', 'United States of America']
GROEILANDEN = ['Brazil', 'Chile', 'China', 'Colombia', 'Czechia', 'Egypt', 'Greece', 'Hungary', 'India', 'Indonesia', 'South Korea', 'Kuwait', 'Malaysia',
               'Mexico', 'Peru', 'Philippines', 'Poland', 'Qatar', 'Saudi Arabia', 'South Africa', 'Taiwan', 'Thailand', 'Turkey', 'United Arab Emirates']
# Nikkei 225, slotstand op het einde van elk jaar, 1989–2024 (afgerond)
NIKKEI = [38916, 23849, 22984, 16925, 17417, 19723, 19868, 19361, 15259, 13842, 18934, 13786, 10543, 8579, 10677, 11489, 16111, 17226,
          15308, 8860, 10546, 10229, 8455, 10395, 16291, 17451, 19034, 19114, 22765, 20015, 23657, 27444, 28792, 26095, 33464, 39895]
def maand50(pct, jaren=40):
    m, v, uit = (1 + pct / 100) ** (1 / 12) - 1, 0.0, [0]
    for k in range(1, 12 * jaren + 1):
        v = v * (1 + m) + 50
        if k % 12 == 0: uit.append(round(v))
    return uit

# ---------- Per level: beelden bij zin-index, rustpunten, simulatie, tekstverbeteringen ----------
C = {}
C[2] = dict(
    start=emoji('❄️', 'De rentesneeuwbal', 'Hij rolt vanzelf verder.'),
    badge='❄️',
    beelden={1: {0: staven('Winst per jaar op € 100 aan 7%', [{'label': f'j{k}', 'waarde': round(7 * 1.07 ** (k - 1), 2), 'deel': 7, 'tekst': f'{7 * 1.07 ** (k - 1):.0f}'} for k in range(1, 11)],
                          eenheid='€', opeenvolgend=True, tempo=300, hoogte=110, onder=[{'label': 'start', 'waarde': '€ 100'}, {'label': 'na 10 jaar', 'waarde': '± € 197'}],
                          legende=[{'kleur': 'grijs', 'tekst': 'de vaste € 7'}, {'kleur': 'accent', 'tekst': 'winst op winst'}],
                          voetnoot='Winst in euro, jaar 1 tot 10. Het gekleurde stuk wordt elk jaar groter.'),
                 5: {'type': 'lijnen', 'titel': '€ 100 aan 7% over 30 jaar', 'yAs': '€', 'series': [
                     {'naam': 'rente op rente', 'groei': 7, 'start': 100, 'jaren': 30, 'eindLabel': '€ 761'},
                     {'naam': 'enkelvoudige rente', 'punten': [100 + 7 * j for j in range(31)], 'kleur': 'grijs', 'stippel': True, 'eindLabel': '€ 310'}],
                     'xLabels': ['start', '15 jaar', '30 jaar']}},
             2: {0: {'type': 'lijnen', 'titel': 'Anna en Ben: allebei € 100 aan 7%', 'yAs': '€', 'series': [
                     {'naam': 'Anna (start op 15)', 'punten': [0 if a < 15 else round(100 * 1.07 ** (a - 15), 1) for a in range(66)], 'boven': True, 'eindLabel': '± € 2.950'},
                     {'naam': 'Ben (start op 35)', 'punten': [0 if a < 35 else round(100 * 1.07 ** (a - 35), 1) for a in range(66)], 'kleur': 'navy', 'eindLabel': '± € 760'}],
                     # Vanaf de geboorte: zo zie je wanneer elk van de twee begint. De y-as groeit mee, zodat ook de start zichtbaar is.
                     'xLabels': [{'tekst': '0', 'positie': 0}, {'tekst': '15: Anna start', 'positie': round(15 / 65, 4)}, {'tekst': '35: Ben start', 'positie': round(35 / 65, 4)}, {'tekst': '65 jaar', 'positie': 1}],
                     'waarden': [{'reeks': 0, 'positie': round(15 / 65, 4), 'tekst': ''}, {'reeks': 1, 'positie': round(35 / 65, 4), 'tekst': ''}],
                     'meeschalen': True, 'schaalMin': 200, 'duur': 5000},
                 3: {'type': 'lijnen', 'titel': 'Elke maand € 50, vanaf je 15de', 'yAs': '€', 'series': [
                     {'naam': 'aandelen (7%)', 'punten': maand50(7), 'eindLabel': '± € 124.000'},
                     {'naam': 'obligaties (3%)', 'punten': maand50(3), 'kleur': 'navy', 'eindLabel': '± € 46.000', 'eindOnder': True},
                     {'naam': 'spaarrekening (1%)', 'punten': maand50(1), 'kleur': 'grijs'},
                     {'naam': 'zelf ingelegd', 'punten': [600 * j for j in range(41)], 'kleur': 'grijs', 'stippel': True, 'dik': 1.6}],
                     'xLabels': ['15', '25', '35', '45', '55 jaar'], 'duur': 3200, 'markers': [
                         {'reeks': 0, 'positie': 0.5, 'label': '20 jaar', 'tekst': 'Na 20 jaar (12.000 ingelegd): spaarrekening ± € 13.000, obligaties ± € 16.000, aandelen ± € 25.000.'},
                         {'reeks': 0, 'positie': 0.75, 'label': '30 jaar', 'tekst': 'Na 30 jaar (18.000 ingelegd): spaarrekening ± € 21.000, obligaties ± € 29.000, aandelen ± € 58.000.'},
                         {'reeks': 0, 'positie': 1, 'label': '40 jaar', 'tekst': 'Na 40 jaar (24.000 ingelegd): spaarrekening ± € 29.000, obligaties ± € 46.000, aandelen ± € 124.000.'}],
                     'voetnoot': 'Rekenvoorbeeld met 1%, 3% en 7% per jaar. Geen voorspelling: echte rendementen gaan op en neer.'}}},
    sim=dict(type='sneeuwbal', sleutels={'Coach': 'start', 'Coach als de jaren boven 30 gaan': 'steil', 'Coach als de schakelaar op winst opnemen staat': 'opnemen',
                                         'Coach als het rendement op 0 staat': 'nul', 'Coach als iemand de jaren verdubbelt': 'verdubbel'}),
    fixes=[])
C[3] = dict(
    start=emoji('🍟', 'Frituur De Gouden Friet'), badge='🍟',
    beelden={1: {0: {'type': 'raster', 'titel': 'De frituur in 100 stukjes van € 1.000', 'totaal': 100, 'kolommen': 10, 'aan': 40, 'jij': 0,
                     'legende': [{'kleur': 'accent', 'tekst': 'te koop'}, {'kleur': 'navy', 'tekst': 'jouw stukje'}, {'kleur': 'zacht', 'tekst': 'houdt de eigenares'}]},
                 2: kaarten([('🍟', 'De Gouden Friet', '100 stukjes'), ('🏢', 'Groot bedrijf', 'miljoenen stukjes'), ('🏛️', 'De beurs', 'waar je ze koopt en verkoopt')], 'Van frituur tot beurs', opeenvolgend=True),
                 3: kaarten([('🏠', 'Huizen', 'om in te wonen'), ('🏬', 'Winkels', 'verhuurd aan een zaak'), ('🏢', 'Kantoren', 'verhuurd aan bedrijven')], 'Vastgoed via de beurs', opeenvolgend=True,
                            voetnoot='Een bedrijf op de beurs koopt en verhuurt de gebouwen. Jij koopt een aandeel van dat bedrijf.'),
                 4: {'type': 'pizza', 'titel': 'Twee even grote pizza’s van € 16', 'links': {'stukken': 8, 'aan': 1, 'label': '8 stukken van € 2'},
                     'rechts': {'stukken': 80, 'aan': 10, 'label': '80 stukjes van € 0,20'},
                     'conclusie': 'Voor € 2 krijg je 1 groot stuk of 10 kleine stukjes: evenveel pizza.'}},
             2: {0: stroom('Van friet tot winst', [('💶', 'Omzet', 'alles wat binnenkomt'), ('🥔', 'Kosten', 'aardappelen, olie, loon, huur'),
                                                 ('⭐', 'Winst', 'wat overblijft', 1), ('🔀', 'Twee keuzes', 'dividend voor de aandeelhouders, of terug in de frituur')]),
                 3: vergelijk(('📈', 'Voor het dividend', ['aandeel € 100', 'op je rekening € 0']), ('💶', 'Na het dividend', ['aandeel ± € 98', 'op je rekening € 2']),
                              'Een dividend is geen gratis geld', 'In beide gevallen heb je samen € 100.')},
             3: {0: {'type': 'verloop', 'titel': 'Wat jouw aandeel waard was', 'tempo': 2300, 'punten': [
                     {'waarde': 1000, 'label': 'je koopt\n1 aandeel'}, {'waarde': 600, 'label': '2de frituur:\nweinig klanten'},
                     {'waarde': 200, 'label': 'schulden\nbij de bank'}, {'waarde': 0, 'label': 'failliet'}],
                     'vloerTekst': 'Lager dan € 0 kan niet: je verliest hooguit je € 1.000. De schulden betaal jij niet.'}}},
    sim=dict(type='frituur', start='Nu ben jij aandeelhouder. Je hebt één aandeel van 1.000 euro in De Gouden Friet. Vijf jaar lang gebeurt er van alles, en twee keer mag jij mee stemmen.',
             sleutels={'Coach na een dividend': 'dividend', 'Coach na een investering': 'investering', 'Coach bij een faillissement': 'failliet', 'Coach als de frituur groeit': 'groei', 'Coach als de frituur klein blijft': 'klein'}),
    fixes=[])
C[4] = dict(
    start=emoji('📈', 'Koersen op het scherm', 'Ze gaan op en neer.'), badge='📈',
    beelden={1: {0: kaarten([('🙋', 'Verkopers', 'willen verkopen'), ('🏛️', 'Euronext Brussel', 'de markt in het midden'), ('🛒', 'Kopers', 'willen kopen')], 'De beurs is een markt',
                            opeenvolgend=True, voetnoot='Andere beurzen: Amsterdam, Parijs, Frankfurt, New York.')},
             2: {0: vergelijk(('🛒', 'Kopers bieden', ['€ 980', '€ 990', '€ 1.000']), ('🙋', 'Verkopers vragen', ['€ 1.000', '€ 1.010', '€ 1.020']), 'Een veiling van het aandeel',
                              'Ze raken elkaar bij € 1.000: dat is de koers.'),
                 2: {'type': 'koersbord', 'titel': 'Zo stijgt een koers', 'naam': 'De Gouden Friet', 'tempo': 1700, 'stappen': [
                     {'koers': 1000, 'kopers': '1 koper', 'tekst': 'Elke verkoper vraagt een eigen prijs. De koper neemt de laagste.'},
                     {'koers': 1010, 'kopers': '3 nieuwe kopers', 'nieuw': True, 'tekst': 'Het goedkoopste aandeel is weg. De volgende koper betaalt meer.'},
                     {'koers': 1020, 'kopers': 'nog 2 kopers', 'tekst': 'Weer een aandeel weg. De volgende koper betaalt opnieuw meer.'},
                     {'koers': 1030, 'kopers': 'nog 1 koper', 'tekst': 'De koers steeg. Aan de frituur zelf veranderde niets.'}]}},
             3: {0: kaarten([('🧑', 'Jij', 'geeft een opdracht'), ('🚪', 'De broker', 'brengt ze naar de beurs'), ('🏛️', 'De beurs', 'koper en verkoper vinden elkaar')], 'Zo koop je', opeenvolgend=True),
                 1: lijst('Voorbeeld: je koopt voor € 300 van een ETF', [('Aankoop', '€ 300,00'), ('Transactiekost broker', '€ 1,00'), ('Beurstaks 0,12%', '€ 0,36')], ('Samen', '€ 301,36'),
                          voetnoot='De kost van € 1 is een voorbeeld: elke broker rekent zijn eigen kosten. Beurstaks: 0,12% voor de meeste ETF’s, 0,35% voor losse aandelen.')}},
    sim=dict(type='broker', start='Nu koop je zelf een wereldaandelen-ETF in een broker-app: IMIE. Dat is zijn ticker, zijn korte beursnaam. Met één aankoop krijg je een stukje van duizenden bedrijven. Volg telkens het knipperende knopje.',
             sleutels={'Coach bij stap 2': 'beurs', 'Coach bij stap 3': 'biedLaat', 'Coach bij de marktorder': 'markt', 'Coach bij de limiet van €10,95': 'limietLaag', 'Coach bij de limiet van €11,05': 'limietHoog',
                       'Coach bij stap 6': 'overzicht', 'Coach na stap 6': 'na'}),
    fixes=[])
n240 = 240
C[5] = dict(
    start=emoji('🌊', 'Op en neer, en toch vooruit'), badge='🌊',
    beelden={1: {0: keuze('Je wereldaandelen-ETF na een maand', [('Verkopen', 'Je hebt nu € 800 cash. Het verlies van € 200 staat vast.', 'fout'),
                                                                  ('Laten staan', 'Je bezit is nu € 800 waard, maar het verlies staat nog niet vast. De koers kan ook weer stijgen.', None)],
                          icoon='📉', waarde='€ 1.000 → € 800', tekst='Wat doe je?')},
             2: {0: {'type': 'lijnen', 'titel': 'Twintig jaar wereldaandelen (start € 1.000)', 'yAs': '€', 'eindWaarde': True, 'series': [{'bron': 'wereldMaand', 'van': [2006, 1], 'tot': [2025, 12], 'start': 1000}],
                     'xLabels': ['2006', '2015', '2025'], 'duur': 3000, 'markers': [
                         {'positie': pos(37, n240), 'label': '2008', 'tekst': '2008, bankencrisis: veel Amerikanen konden hun huislening niet meer betalen. Banken kwamen in de problemen en Lehman Brothers ging failliet. Van de top in mei 2007 tot februari 2009: ongeveer de helft lager. Pas in februari 2013, bijna 6 jaar na de top, stond de koers terug op het oude niveau.'},
                         {'positie': pos(170, n240), 'label': '2020', 'tekst': '2020, corona: winkels en fabrieken gingen dicht en niemand wist hoe lang het zou duren. In een paar weken ongeveer een derde lager. De grafiek toont de stand op het einde van elke maand, daarom zie je hier een kleinere daling. Binnen het jaar was het oude niveau terug.'},
                         {'positie': pos(200, n240), 'label': '2022', 'tekst': '2022, inflatie: de prijzen stegen snel, onder meer door dure energie, en daarom ging de rente snel omhoog. Over het hele jaar ongeveer 13% lager. Halfweg 2023, anderhalf jaar na de top van eind 2021, stond de koers terug op het oude niveau.'}], 'voetnoot': MAANDSTANDEN},
                 3: {'type': 'bereik', 'titel': 'Slechtste en beste rendement per jaar, naargelang je belegd bleef', 'eenheid': '%', 'items': [
                     {'label': '1 jaar', 'min': -39, 'max': 47}, {'label': '5 jaar', 'min': -3, 'max': 28}, {'label': '10 jaar', 'min': -1, 'max': 19}, {'label': '20 jaar', 'min': 6, 'max': 17}],
                     'voetnoot': 'S&P 500 met dividenden, in dollar, 1950–2021. Bron: J.P. Morgan Asset Management, Guide to the Markets. Het verleden is geen garantie voor de toekomst.'},
                 5: vergelijk(('🐂', 'Stierenmarkt', ['minstens 20% boven het dieptepunt', 'de stier stoot zijn hoorns omhoog']), ('🐻', 'Berenmarkt', ['minstens 20% onder de top', 'de beer slaat zijn klauwen omlaag']), 'Een weetje')},
             3: {0: staven('Hoeveel schommelt het meestal per jaar?', [{'label': 'spaargeld', 'waarde': 0.5, 'tekst': '± 0%'}, {'label': 'obligaties', 'waarde': 5, 'tekst': '± 5%'},
                                                                        {'label': 'aandelen', 'waarde': 13, 'tekst': '± 13%'}, {'label': 'bitcoin', 'waarde': 57, 'tekst': '± 57%', 'accent': True}],
                         voetnoot='Afgeronde voorbeelden van de normale schommeling per jaar.'),
                 1: emoji('💰', 'Geld dat je lang kan missen', 'Alleen dat geld beleg je.')}},
    sim=dict(type='blijven', start='Nu speel je twintig jaar af als een film. Je start met 1.000 euro. Bij elke grote daling pauzeert de film en kies jij: blijven of verkopen.',
             sleutels={'Coach bij de eerste pauze': 'pauze', 'Coach als iemand verkoopt': 'verkoopt', 'Coach als iemand blijft': 'blijft', 'Coach op het einde': 'einde'}),
    fixes=[])
C[6] = dict(
    start=emoji('🧺', 'Alle eieren in één mand?'), badge='🥚',
    beelden={1: {0: {'type': 'manden', 'titel': 'Eén mand of tien manden?'}},
             2: {0: kaarten([('🇧🇪', 'BEL20', '20 grote bedrijven op de beurs van Brussel'), ('🇪🇺', 'Euro Stoxx 50', '50 grote bedrijven uit de eurozone'),
                             ('🇺🇸', 'S&P 500', '500 grote Amerikaanse bedrijven'), ('🌍', 'Wereldaandelen-ETF', '± 8.000 bedrijven uit de hele wereld')],
                            'Indexen: lijsten van bedrijven', kolommen=2, opeenvolgend=True)},
             3: {0: vergelijk(('✨', 'Glimmend product', ['Hoe verdient dit geld?', 'Snel gestegen, iemand raadt het aan']), ('🌍', 'Brede ETF', ['Een stukje van ± 8.000 bedrijven', 'In een paar zinnen uit te leggen']),
                              'Snap je het?'),
                 2: {'type': 'raster', 'titel': 'Ongeveer 4 op de 100 aandelen waren steraandelen', 'totaal': 100, 'kolommen': 20, 'aan': 4,
                     'legende': [{'kleur': 'accent', 'tekst': 'steraandeel'}], 'voetnoot': 'Amerikaanse beursbedrijven van 1926 tot 2016 (onderzoek van Hendrik Bessembinder).'}}},
    sim=dict(type='spreiding', sleutels={'Coach bij het kiezen': 'start', 'Coach op het einde': 'einde', 'Coach na een paar keer': 'naPaarKeer'}),
    fixes=[])
C[7] = dict(
    start=emoji('🌍', 'Wat zit er in het mandje?'), badge='🌍',
    beelden={1: {0: {'type': 'wereld', 'titel': 'Twee keer ‘wereld’', 'groepen': [
                         {'naam': '23 ontwikkelde landen: in IWDA én IMIE', 'kleur': 'accent', 'landen': ONTWIKKELD},
                         {'naam': '24 groeilanden: enkel in IMIE', 'kleur': 'navy', 'landen': GROEILANDEN}],
                     'feiten': [{'titel': 'MSCI World (IWDA)', 'tekst': '23 landen · ruim 1.200 bedrijven'},
                                {'titel': 'MSCI ACWI IMI (IMIE)', 'tekst': '47 landen · ± 8.000 bedrijven, ook kleinere'}]}},
             2: {0: staven('Waar gaat € 100 in de wereldaandelen-ETF naartoe?', [{'label': 'VS', 'waarde': 63, 'accent': True}, {'label': 'Europa', 'waarde': 14},
                                                                                {'label': 'Japan', 'waarde': 6}, {'label': 'Canada', 'waarde': 3}, {'label': 'Taiwan', 'waarde': 3}, {'label': 'rest', 'waarde': 11}],
                           eenheid='€', voetnoot='Afgerond. Europa: de landen van de Europese Unie, samen met het Verenigd Koninkrijk, Zwitserland en Noorwegen.'),
                 2: {'type': 'honderd', 'titel': 'Waar gaat je € 100 naartoe?', 'tempo': 3600, 'lagen': [
                     {'knop': 'per land', 'aan': 63, 'aanTekst': 'VS: ± € 63', 'restTekst': '46 andere landen', 'tekst': 'Ongeveer € 63 gaat naar bedrijven uit de VS. De rest verdeelt zich over 46 andere landen.'},
                     {'knop': 'per bedrijf', 'aan': 24, 'kleur': 'navy', 'aanTekst': 'de 10 grootste: ± € 24', 'restTekst': 'duizenden andere', 'tekst': 'Ongeveer € 24 gaat naar de 10 grootste bedrijven. De rest verdeelt zich over duizenden andere.'},
                     {'knop': 'per munt', 'aan': 63, 'kleur': 'juist', 'aanTekst': 'dollar: ± € 63', 'restTekst': 'euro, yen, pond en andere', 'tekst': 'Ongeveer € 63 zit in bedrijven die in dollar rekenen. Schommelt de dollar tegenover de euro, dan schommelt dat deel mee.'}],
                     'voetnoot': 'Ook met duizenden aandelen neem je een paar keuzes mee. Landen en munt: MSCI ACWI IMI (30 juni 2026). De 10 grootste: MSCI ACWI (31 juli 2026). Afgerond; de weging verandert elke dag.'},
                 3: {'type': 'lijnen', 'titel': 'De Japanse beurs, 1989–2024', 'duur': 3500, 'vanNul': True, 'series': [
                         {'naam': 'Japanse beurs', 'punten': NIKKEI},
                         {'naam': 'de top van 1989', 'punten': [NIKKEI[0]] * len(NIKKEI), 'kleur': 'grijs', 'stippel': True, 'dik': 1.4}],
                     'xLabels': ['1989', '2024'], 'markers': [
                         {'positie': 0, 'label': 'top 1989', 'tekst': 'Eind 1989 was Japan de grootste beurs ter wereld.'},
                         {'positie': 13 / 35, 'label': '−78%', 'tekst': 'Eind 2002 stond de Japanse beurs 78% lager dan op de top van 1989.'},
                         {'positie': 1, 'label': '2024', 'tekst': 'Pas in 2024, 34 jaar later, stond ze weer even hoog als in 1989.'}],
                     'voetnoot': 'Nikkei 225 in yen, stand op het einde van elk jaar, zonder dividenden. Afgerond.'},
                 5: kaarten([('🇧🇪', 'België', 'zit erin, met een klein stukje'), ('🇪🇺', 'Een Europa-ETF erbij?', 'extra gewicht op Europa, geen extra spreiding')], 'Spreiden gaat over wat erin zit')},
             3: {0: kaarten([('🌍', 'Wereldaandelen-ETF', 'een index van aandelen uit de hele wereld'), ('📄', 'Obligatie-ETF', 'een index van obligaties'),
                             ('💻', 'ETF op de Nasdaq-100', '100 grote bedrijven op de Amerikaanse technologiebeurs'), ('🪙', 'Goud', 'volgt de goudprijs'), ('₿', 'Bitcoin', 'volgt de bitcoinprijs')],
                            'Wat volgt elke belegging?', voetnoot='Er bestaan duizenden ETF’s; dit zijn maar voorbeelden.') | {'rijen': True},
                 2: kaarten([('🌱', 'Milieu', 'hoeveel vervuilt het bedrijf?'), ('👥', 'Maatschappij', 'hoe behandelt het zijn werknemers?'), ('⚖️', 'Goed bestuur', 'wordt het eerlijk geleid?')], 'Waar kijkt ESG naar?', kolommen=1, opeenvolgend=True),
                 4: vergelijk(('💵⬇️', 'De dollar daalt', ['de ETF is in euro minder waard']), ('💵⬆️', 'De dollar stijgt', ['de ETF is in euro meer waard']), 'Dollar en euro')}},
    sim=dict(type='wereldkaart', sleutels={'Coach bij de start': 'start', 'Coach na de opdrachten': 'na'}),
    fixes=[])
# Beginnen met beleggen: er komt telkens een kaartje bij als de begeleider erover vertelt
BEGIN = [('📅', 'Beleggingsplan', 'elke maand een vast bedrag, vanaf 25 euro of minder'), ('🧾', 'Kosten', 'per aankoop, per maand of verwerkt in het fonds'),
         ('🐷', 'Spaarbuffer', 'eerst spaargeld achter de hand')]
C[8] = dict(
    start=emoji('🍰', 'Telkens een klein hapje', 'Kosten komen elk jaar terug.'), badge='🔍',
    beelden={1: {0: lijst('Aankoop van € 300 in een ETF', [('Transactiekost → broker', '€ 1,00'), ('Beurstaks → overheid', '€ 0,36'), ('Jaarlijkse kost (TER) → beheerder', '± € 0,60 per jaar')],
                          voetnoot='Voorbeeld: de kosten verschillen per broker en per ETF.')},
             2: {0: {'type': 'lijnen', 'titel': '€ 10.000, 30 jaar, 7% per jaar vóór kosten', 'yAs': '€', 'series': [
                     {'naam': 'brede ETF (0,2% per jaar)', 'groei': 7, 'kost': 0.2, 'start': 10000, 'jaren': 30, 'eindLabel': '± € 72.000'},
                     {'naam': 'fonds via de bank (1,8% per jaar en 2% instap)', 'groei': 7, 'kost': 1.8, 'instap': 2, 'start': 10000, 'jaren': 30, 'kleur': 'fout', 'eindLabel': '± € 45.000'}],
                     'xLabels': ['start', '30 jaar'], 'duur': 3000, 'voetnoot': 'Rekenvoorbeeld, geen voorspelling.'}},
             3: {0: vergelijk(('🏦', 'Fonds via de bank', ['instapkost, bv. 2%', 'jaarlijks meestal 1 à 2%']), ('💻', 'Brede ETF via een broker', ['€ 1 à € 3 per aankoop', 'beurstaks 0,12%', 'jaarlijks vaak 0,1 à 0,3%']),
                              'Twee manieren om te beleggen'),
                 2: vergelijk(('📈', 'Vooral aandelen', ['schommelt meer', 'kans op meer opbrengst']), ('📄', 'Vooral obligaties', ['schommelt minder', 'meestal minder opbrengst']), 'Een gemengd fonds: wat zit erin?'),
                 3: kaarten([('🏦', 'Via de bank', 'advies en service, meestal hogere kosten'), ('💻', 'Zelf via een broker', 'je doet het werk zelf, meestal lagere kosten')], 'Twee manieren om te beleggen'),
                 5: kaarten([('🧮', '€ 3 op € 50', '6% gaat meteen naar kosten'), ('🧮', '€ 3 op € 300', '1% gaat naar kosten')], 'Vaste kosten bij kleine bedragen'),
                 6: kaarten(BEGIN[:1], 'Beginnen met beleggen') | {'rijen': True},
                 7: kaarten(BEGIN[:2], 'Beginnen met beleggen') | {'rijen': True},
                 8: kaarten(BEGIN, 'Beginnen met beleggen') | {'rijen': True}}},
    sim=dict(type='kostenschuif', sleutels={'Coach bij de start': 'start', 'Coach na de opdracht': 'na'}),
    fixes=[])
C[9] = dict(
    start=dict(emoji('🚴', 'Beheerder tegen index', 'Wie wint de wedstrijd?'), spiegel=True), badge='🌴',
    beelden={1: {0: vergelijk(('🧑‍💼', 'Actief beheerd fonds', ['een beheerder kiest', 'meer werk, meer kosten', 'jaarlijks ± 1 à 2%']), ('📋', 'Indexfonds of index-ETF', ['passief: volgt een index', 'niemand kiest, lage kosten', 'jaarlijks ± 0,1 à 0,3%']), 'Actief of passief')},
             2: {0: {'type': 'periodes', 'titel': 'Hoeveel fondsen versloegen hun index?',
                     'stappen': [{'label': '1 jaar', 'wint': 21}, {'label': '5 jaar', 'wint': 11}, {'label': '15 jaar', 'wint': 10}, {'label': '20 jaar', 'wint': 7}],
                     'voetnoot': 'Bron: SPIVA, S&P Dow Jones Indices, Amerikaanse fondsen voor grote bedrijven, tot eind 2025.'},
                 2: {'type': 'ranglijst', 'titel': 'Tien beheerders: wie staat bovenaan?',
                     'deelnemers': {'Vos': '🦊', 'Uil': '🦉', 'Beer': '🐻', 'Hert': '🦌', 'Kat': '🐱', 'Haas': '🐰', 'Egel': '🦔', 'Pinguïn': '🐧', 'Panda': '🐼', 'Wolf': '🐺'},
                     'jaren': [['Vos', 'Uil', 'Beer', 'Hert', 'Kat', 'Haas', 'Egel', 'Pinguïn', 'Panda', 'Wolf'],
                               ['Panda', 'Haas', 'Wolf', 'Egel', 'Hert', 'Vos', 'Beer', 'Kat', 'Uil', 'Pinguïn'],
                               ['Kat', 'Beer', 'Pinguïn', 'Vos', 'Uil', 'Wolf', 'Panda', 'Hert', 'Haas', 'Egel'],
                               ['Hert', 'Egel', 'Uil', 'Haas', 'Pinguïn', 'Panda', 'Kat', 'Vos', 'Wolf', 'Beer'],
                               ['Egel', 'Wolf', 'Panda', 'Kat', 'Vos', 'Hert', 'Beer', 'Uil', 'Haas', 'Pinguïn']],
                     'markt': [12, -4, 18, 7, 9]}},
             3: {0: kaarten([('🌍', 'Brede ETF’s'), ('📅', 'Regelmatig bijleggen'), ('🙉', 'Niet verkopen door nieuws'), ('⏳', 'Vele jaren laten groeien')], '🌴 De hangmatbelegger', kolommen=2, opeenvolgend=True)}},
    sim=dict(type='beheerders', start='Tien beheerders en de index starten elk met 1.000 euro. Kijk hoe ze het jaar na jaar doen.',
             sleutels={'Coach bij de pauze': 'pauze', 'Coach op het einde': 'einde'}),
    fixes=[])
C[10] = dict(
    start=emoji('📝', 'Ik beloof terug te betalen'), badge='📜',
    beelden={1: {0: kaarten([('↗️', 'Jaar 0', '− € 1.000: je leent uit'), ('💶', 'Jaar 1', '+ € 30'), ('💶', 'Jaar 2', '+ € 30'), ('💶', 'Jaar 3', '+ € 30'), ('💶', 'Jaar 4', '+ € 30'),
                             {'icoon': '🎉', 'titel': 'Jaar 5', 'tekst': '+ € 30 en je € 1.000 terug', 'accent': True}], 'Een obligatie van € 1.000 aan 3%, op 5 jaar', kolommen=3, opeenvolgend=True)},
             2: {0: kaarten([('🏛️', 'Sterk land', 'veilig · lage rente'), ('🏢', 'Stabiel bedrijf', 'iets meer risico · iets hogere rente'), ('🏚️', 'Bedrijf met veel schulden', 'meer risico · hogere rente')], 'Aan wie leen je?',
                            opeenvolgend=True, voetnoot='Meer kans dat je je geld niet terugkrijgt → meer rente.')},
             3: {0: {'type': 'lijnen', 'titel': '€ 100 over 10 jaar', 'yAs': '€', 'eindWaarde': True, 'series': [{'naam': 'wereldaandelen', 'punten': cum(WJ)}, {'naam': 'wereldobligaties', 'punten': cum(OJ), 'kleur': 'navy'}],
                     'xLabels': ['2015', '2020', '2025'], 'voetnoot': 'In euro, met dividenden, op basis van de jaarcijfers van de indexen. Het verleden is geen garantie voor de toekomst.'}},
             4: {0: kaarten([('⬆️', 'De rente stijgt', 'bestaande obligaties dalen in waarde'), ('⬇️', 'De rente daalt', 'bestaande obligaties stijgen in waarde')], '⚖️ De rentewip')}},
    sim=dict(type='rentewip', sleutels={'Coach bij de start': 'start', 'Coach na het schuiven': 'naSchuiven', 'Coach op het einde': 'einde'}),
    fixes=[])
C[11] = dict(
    start=emoji('img/goudstaven.svg', 'Al duizenden jaren gewild'), badge='img/goudstaven.svg',
    beelden={1: {0: vergelijk(('🏭', 'Een bedrijf', ['maakt producten', 'maakt winst, betaalt soms dividend']), ('🪙', 'Goud', ['ligt stil in een kluis', 'geen winst, geen rente']), 'Werkt het?')},
             2: {0: {'type': 'plusmin', 'titel': 'Wereldaandelen en goud in drie jaren', 'eenheid': '%',
                     'reeksen': [{'naam': 'wereldaandelen', 'kleur': 'navy'}, {'naam': 'goud', 'kleur': 'accent'}],
                     'groepen': [{'label': '2008', 'waarden': [-38, 10]}, {'label': '2013', 'waarden': [21, -31]}, {'label': '2022', 'waarden': [-13, 7]}],
                     'voetnoot': 'Rendement over het hele jaar, in euro, met dividenden, afgerond.'}},
             3: {0: {'type': 'lijnen', 'titel': '€ 100 in goud, gekocht op de top van 1980', 'yAs': '€', 'series': [{'bron': 'goud'}], 'xLabels': ['1980', {'tekst': '2000', 'positie': 20 / 46}, '2026'], 'duur': 3000,
                     'waarden': [{'positie': 0, 'tekst': '€ 100'}, {'positie': 20 / 46, 'tekst': '± € 32', 'onder': False}, {'positie': 45 / 46, 'tekst': '± € 510'}], 'markers': [
                     {'positie': pos(10, 47), 'label': '1980–2000', 'tekst': '1980–2000: twintig jaar na de top was goud nog ongeveer een derde waard. Wie op de top kocht, wachtte meer dan 25 jaar.'},
                     {'positie': pos(45, 47), 'label': '2024–2026', 'tekst': '2024 en 2025: ± +34% en ± +48% in euro, tot een record eind januari 2026. In december 2026 in dollar ongeveer een derde lager dan dat record.'}],
                     'voetnoot': 'December 2026: ± € 430. Goudprijs in dollar op het einde van elk jaar (LBMA), omgerekend naar € 100 aan de start.'}},
             4: {0: kaarten([('🪙', 'Goud-ETC', 'volgt de goudprijs · kleine jaarlijkse kost · schommelt ongeveer even sterk als aandelen'), ('🏦', 'Bij een bewaarder', 'echte goudstaven in een kluis')], 'Goud zonder goudstaaf')}},
    sim=dict(type='goudcrisis', sleutels={'Coach bij de start': 'start', 'Coach na een paar keer': 'naPaarKeer'}),
    fixes=[])
# Beleggen, gokken, speculeren: er komt telkens een kaartje bij als de begeleider erover vertelt
DRIE = [('🌱', 'Beleggen', 'een stukje van iets dat geld kan opbrengen, met een plan en met spreiding'), ('🎰', 'Gokken', 'het toeval beslist, meestal meteen'),
        ('🎢', 'Speculeren', 'hopen dat de prijs stijgt, zonder winst of rente erachter')]
C[12] = dict(
    start=emoji('img/bitcoin.svg', 'Bitcoin', 'Een munt die op en neer stuitert'), badge='img/bitcoin.svg',
    beelden={1: {0: kaarten([('🖥️', 'Duizenden computers', 'houden samen bij wie wat heeft'), ('🔢', 'Maximaal 21 miljoen', 'er kunnen er nooit meer bestaan'), ('🪙', 'Zoals goud', 'geen winst, geen rente')],
                            'Wat is bitcoin?', opeenvolgend=True)},
             2: {0: {'type': 'lijnen', 'titel': 'De bitcoinprijs sinds 2015', 'meeschalen': True, 'yAs': '€', 'yBreed': 52, 'series': [{'bron': 'bitcoin'}], 'xLabels': [{'tekst': '2015', 'positie': 0}, {'tekst': '2020', 'positie': 11 / 30}, {'tekst': '2026', 'positie': 1}], 'duur': 6000, 'markers': [
                     {'positie': pos(6, 31), 'label': '2017', 'tekst': 'Begin 2015 tot eind 2017: ruim 60 keer hoger, in dollar. Een jaar later stond de prijs meer dan 80% lager dan die top.'},
                     {'positie': pos(16, 31), 'label': '2021', 'tekst': 'Eind 2018 tot eind 2021: ruim 20 keer hoger, in dollar. Een jaar later stond de prijs ongeveer driekwart lager dan die top.'},
                     {'positie': pos(27, 31), 'label': '2025', 'tekst': 'Eind 2022 tot oktober 2025: ongeveer 8 keer hoger, tot een record rond 126.000 dollar. In december 2026 stond de prijs meer dan 60% lager dan dat record.'}],
                     'voetnoot': 'In euro, benadering per kwartaal. Kijk naar de bedragen links: die schuiven mee omhoog naarmate de prijs stijgt.'},
                 3: kaarten(DRIE[:1], 'Wat is het verschil?') | {'rijen': True},
                 5: kaarten(DRIE[:2], 'Wat is het verschil?') | {'rijen': True},
                 7: kaarten(DRIE, 'Wat is het verschil?') | {'rijen': True},
                 9: vergelijk(('💶', 'Zonder hefboom', ['je legt € 100 in', 'bij +20%: € 120', 'bij −20%: € 80']), ('⚡', 'Hefboom van 5', ['je legt € 100 in', 'bij +20%: € 200', 'bij −20%: € 0']), 'Dezelfde koers, een ander resultaat', 'Rekenvoorbeeld, zonder kosten.'),
                 10: {'type': 'raster', 'titel': 'Turbo’s: ongeveer 68 op de 100 beleggers verloren geld', 'totaal': 100, 'kolommen': 20, 'aan': 68, 'kleur': 'fout',
                     'legende': [{'kleur': 'fout', 'tekst': 'verloor geld'}, {'kleur': 'zacht', 'tekst': 'verloor geen geld'}],
                     'voetnoot': 'Bron: de Nederlandse toezichthouder AFM, 35.000 beleggers, juni 2017 tot juli 2018. Risicoscore van een turbo: 7 op 7.'}},
             3: {0: kaarten([('₿', 'Bitcoin-ETP', 'volgt de bitcoinprijs · kleine jaarlijkse kost · risicoscore meestal 6 op 7')], 'Bitcoin via de beurs', kolommen=1)}},
    sim=dict(type='instap', sleutels={'Coach bij de start': 'start', 'Coach na een paar keer': 'naPaarKeer'}),
    fixes=[])
C[13] = dict(
    start=emoji('📱', '€ 300 wordt € 5.000!', 'Te mooi om waar te zijn?'), badge='🕵️',
    beelden={1: {0: kaarten([('🚨', 'Veel winst, geen risico'), ('⏰', 'Haast: beslis vandaag nog')], 'Twee alarmsignalen', kolommen=2, opeenvolgend=True)},
             2: {0: vergelijk(('✅', 'Goed teken', ['legt uit hoe iets werkt', 'vertelt ook over risico’s en kosten', 'toont ook verliezen', 'zegt wanneer hij betaald wordt']), ('🚩', 'Alarmsignaal', ['‘dit aandeel gaat zeker verdubbelen’', 'alleen winst en luxe', 'verzwijgt betalingen', '‘koop nu, samen met mij’']),
                              'Finfluencers: waar let je op?'),
                 2: kaarten([('💶', 'Wie betaalt hem?', 'betaalde reclame moet hij duidelijk vermelden'), ('🙈', 'Wat laat hij niet zien?', 'risico’s, kosten en verliezen'), ('👉', 'Wat wil hij dat ik doe?', 'snel beslissen of via zijn link kopen')],
                            'Drie vragen bij elke finfluencer', opeenvolgend=True) | {'rijen': True},
                 4: kaarten([('🗨️', '‘Ik won 40% met dat aandeel’'), ('🗨️', '‘Mijn crypto verdubbelde’'), ('🗨️', '‘Ik zat er net op tijd in’'),
                             {'icoon': '💭', 'titel': '‘Op dat andere aandeel verloor ik 500 euro’', 'tekst': 'zegt niemand'}, {'icoon': '💭', 'titel': '‘Ik verkocht te laat’', 'tekst': 'zegt niemand'}],
                            'Op een feest', opeenvolgend=True) | {'rijen': True}}},
    sim=dict(type='fraude', sleutels={'Coach bij de start': 'start', 'Coach na bericht 1': 'na1', 'Coach na bericht 2': 'na2', 'Coach na bericht 3': 'na3', 'Coach na bericht 4': 'na4', 'Coach na bericht 5': 'na5', 'Coach na bericht 6': 'na6'}),
    fixes=[])
C[14] = dict(
    start=emoji('🧠', 'Verkopen! Kopen!', 'Wat gebeurt er in je hoofd?'), badge='🧘',
    beelden={1: {0: {'type': 'lijnen', 'titel': '📱 De beurs zakt: blijven of verkopen?', 'yAs': '€',
                     'yMin': 500, 'hoogte': 140,
                     'series': [{'naam': 'Verkocht bij −20%, in juni terug', 'punten': CORONA_VERKOCHT, 'kleur': 'fout', 'eindLabel': '± € 1.240', 'eindOnder': True, 'eindAfstand': 27},
                                {'naam': 'Gebleven', 'bron': 'wereldCorona', 'start': 1000, 'eindLabel': '± € 1.430'}],
                     'verschil': 'Eén keer paniek: ± € 190 minder',
                     'xLabels': [{'tekst': 'januari 2020', 'positie': CORONA_JAN2020}, {'tekst': 'januari 2021', 'positie': CORONA_JAN2021}],
                     'markers': [{'positie': CORONA_DAL, 'reeks': 1, 'label': 'corona', 'tekst': 'Van 19 februari tot 23 maart 2020: ongeveer een derde lager. Begin januari 2021 stond de koers terug op het niveau van februari 2020.'}],
                     'voetnoot': 'Start: € 1.000 in wereldaandelen (MSCI World in euro, met dividenden), zonder kosten en taks. Verkocht op 9 maart, terug op 5 juni 2020. Het verleden is geen garantie voor de toekomst.'}},
             2: {0: {'type': 'fomo', 'titel': 'Wat je hoort, en wat je plan zegt',
                     'koppen': ['‘Stijgt al maanden!’', '‘Iedereen praat erover’', '‘Nieuw record!’', '‘Snel, voor het te laat is’'],
                     'plan': ['elke maand € 50', 'breed gespreid', 'verkopen voor een doel']},
                 2: {'type': 'records', 'titel': 'Hoe vaak een record?',
                     'vakken': [['Instappen op een record', '5 jaar later hoger in 96% van de gevallen'], ['Instappen in een willekeurige maand', '5 jaar later hoger in 81% van de gevallen']],
                     'voetnoot': 'MSCI World in euro, met dividenden, eind van elke maand sinds december 2000 (vlak na de top van 2000). Het verleden is geen garantie voor de toekomst.'}},
             3: {0: staven('Elke maand € 50: bij een lage koers meer stukjes', [{'label': f'{m}\n€ {k}', 'waarde': afr1(50 / k), 'tekst': f"{f'{afr1(50 / k):.1f}'.replace('.', ',')} st."}
                                                                               for m, k in [('jan', 10), ('feb', 8), ('maa', 6), ('apr', 8), ('mei', 10), ('jun', 12)]],
                         opeenvolgend=True, tempo=450, voetnoot='Onder elke balk: de maand en de koers van één stukje.'),
                 3: 'strategieen',
                 5: vergelijk(('🚀', 'Alles meteen beleggen', ['bracht ± 2 keer op 3 het meest op', 'in het middelste geval ± 1% meer na een jaar']),
                              ('📅', 'Gespreid over 3 maanden', ['bracht ± 1 keer op 3 het meest op', 'meestal meer dan op de bank laten staan', 'in het Engels: dollar cost averaging']),
                              'Een grote som: meteen of gespreid?', 'In 8 op 10 gevallen was het verschil na een jaar hooguit 4%, in het voordeel van de ene of de andere manier (wereldaandelen in euro sinds 2001). Vanguard: wereldaandelen 1976–2022. Het verleden is geen garantie voor de toekomst.')},
             4: {1: vergelijk(('💸', 'Verkopen zonder doel', ['geld terug op de bank', 'de rentesneeuwbal stopt', 'kosten en beurstaks']), ('❄️', 'Laten staan tot je het nodig hebt', ['de rentesneeuwbal rolt verder', '🏠 verkopen voor een doel']),
                              'Je ETF staat 30% hoger') | {'naZin': True}}},
    sim=None, fixes=[])
C[15] = dict(
    start=emoji('🥧', 'Wie krijgt welk stukje?', 'jij · broker · fonds · overheid'), badge='🧮',
    beelden={1: {0: lijst('Aankoop en verkoop van € 300 in een ETF', [('Aankoop: beurstaks 0,12%', '€ 0,36'), ('Verkoop: beurstaks 0,12%', '€ 0,36')], ('Samen naar de overheid', '€ 0,72'))},
             3: {0: vergelijk(('💶', 'Uitkerende ETF', ['dividend op je rekening', '30% roerende voorheffing']), ('❄️', 'Kapitaliserende ETF', ['dividend terug in het mandje', 'geen roerende voorheffing']), 'Wat gebeurt er met het dividend?')},
             4: {0: 'samHanne', 3: {'type': 'samHanne', 'opdracht': 'vrij'}}},
    sim=None,
    fixes=[])
C[16] = dict(
    start=emoji('🪜', 'De risicoladder', 'Van sparen tot bitcoin'), badge='⚖️',
    beelden={1: {0: {'type': 'ladder', 'titel': 'De risicoladder', 'treden': [
                     {'icoon': '🏦', 'naam': 'Spaarrekening', 'score': 0}, {'icoon': '📄', 'naam': 'Wereldobligaties', 'score': 2},
                     {'icoon': '🌍', 'naam': 'Wereldaandelen', 'score': 4}, {'icoon': '🪙', 'naam': 'Goud', 'score': 4},
                     {'icoon': '💻', 'naam': 'Nasdaq-100', 'score': 5}, {'icoon': '₿', 'naam': 'Bitcoin', 'score': 6}],
                     'voetnoot': 'Bron: het essentiële-informatiedocument (EID) van elke belegging.'}},
             2: {0: {'type': 'tabel', 'titel': 'Wat het verleden toont (20 jaar)', 'kolommen': ['', 'Score', 'Opbrengst per jaar', 'Slecht\u00adste jaar', 'Beste jaar'],
                     'rijen': [[a, b, c.replace(' ', '\u00a0'), d.replace(' ', '\u00a0'), e.replace(' ', '\u00a0')] for a, b, c, d, e in [
                         ['Spaar\u00adrekening', 'geen', '± 1%', '+0%', '+2%'], ['Obligaties', '2/7', '± 2%', '−15%', '+8%'], ['Aandelen', '4/7', '± 9%', '−38%', '+31%'],
                         ['Goud', '4/7', '± 11%', '−31%', '+48%'], ['Nasdaq-100', '5/7', '± 16%', '−38%', '+50%'], ['Bitcoin*', '6/7', '± 69%', '−72%', '+1.102%']]],
                     'voetnoot': 'In euro, 2006–2025, met dividenden en rente, zonder kosten. *Bitcoin bestaat niet zo lang: 2016–2025. Het verleden is geen garantie voor de toekomst.'},
                 1: {'type': 'puntenwolk', 'titel': 'Wie meer opbracht, schommelde ook meer', 'xLabel': 'verschil tussen beste en slechtste jaar', 'yLabel': 'opbrengst per jaar', 'xMax': 100, 'yMax': 20, 'xStap': 25, 'yStap': 5, 'punten': [
                     {'icoon': '🏦', 'label': 'sparen', 'x': 2, 'y': 1, 'dx': 4, 'dy': -34}, {'icoon': '📄', 'label': 'obligaties', 'x': 23, 'y': 2}, {'icoon': '🌍', 'label': 'aandelen', 'x': 69, 'y': 9, 'dx': -6, 'dy': 14},
                     {'icoon': '🪙', 'label': 'goud', 'x': 79, 'y': 11, 'dx': -14, 'dy': -8}, {'icoon': '💻', 'label': 'Nasdaq-100', 'x': 88, 'y': 16, 'dx': -18}],
                     'buiten': {'icoon': '₿', 'tekst': 'bitcoin (2016–2025): ± 69% per jaar, beste jaar +1.102%, ver buiten de grafiek'},
                     'voetnoot': 'Lees zo: bij aandelen was het slechtste jaar −38% en het beste +31%, samen 69% uit elkaar. Zelfde cijfers als in de tabel. Het verleden is geen garantie voor de toekomst.'}},
             },
    sim=dict(type='daling', sleutels={'Coach bij de start': 'start', 'Coach na een paar keer': 'naPaarKeer'}), fixes=[])


# ---------- Bonuslevels (openen na de eindtest, geen getal van de code) ----------
def _maandpos(j, m, start=(2001, 1), eind=(2026, 11)):
    n = (eind[0] - start[0]) * 12 + eind[1] - start[1]
    return round(((j - start[0]) * 12 + m - start[1]) / n, 3)
CB = {
 'Het beursnieuws ontcijferd': dict(level=101, sleutel='nieuws', badge='📰',
    start=emoji('📰', 'Het beursnieuws ontcijferd', 'ECB verhoogt de rente · Dow Jones −600 punten'),
    beelden={1: {0: kaarten([('🇧🇪', 'BEL20', 'België'), ('🇳🇱', 'AEX', 'Nederland'), ('🇩🇪', 'DAX', 'Duitsland'), ('🇺🇸', 'S&P 500 · Dow Jones · Nasdaq', 'de VS'), ('🇯🇵', 'Nikkei', 'Japan')],
                             'Indexen in het nieuws', kolommen=2, opeenvolgend=True),
                 2: vergelijk(('📉', 'Dow Jones', ['−600 punten', 'van 50.000: −1,2%']), ('📉', 'BEL20', ['−60 punten', 'van 5.000: −1,2%']), 'Punten of procent?', 'Allebei even veel gezakt. Kijk altijd naar het procent.'),
                 3: kaarten([('🏆', 'Record', 'de hoogste stand ooit'), ('↘️', 'Correctie', '10 tot 20% onder de top'), ('🐻', 'Berenmarkt', 'minstens 20% onder de top')], 'Drie woorden uit het nieuws', opeenvolgend=True)},
             2: {0: kaarten([('🇪🇺', 'ECB', 'waakt over de euro'), ('🇺🇸', 'Fed', 'waakt over de dollar'), ('🎯', 'Het doel', 'inflatie rond 2% per jaar')], 'De centrale banken'),
                 1: stroom('Als de rente stijgt', [('⬆️', 'Rente hoger', 'de centrale bank beslist'), ('🏦', 'Lenen duurder', 'sparen brengt meer op'), ('🛒', 'Minder uitgeven', 'mensen en bedrijven'), ('🏷️', 'Prijzen stijgen trager', 'de inflatie remt af', 1)]),
                 3: vergelijk(('✅', 'Zoals verwacht', ['zat al in de koers', 'de koersen bewegen weinig']), ('❗', 'Een verrassing', ['zat nog niet in de koers', 'de koersen bewegen meer']), 'Waarom reageert de beurs vooraf?')},
             3: {0: stroom('Bedrijfsresultaten, vier keer per jaar', [('💶', 'Omzet', 'alles wat verkocht is'), ('➖', 'Kosten', 'loon, grondstoffen, huur'), ('⭐', 'Winst', 'wat overblijft'), ('🔭', 'Vooruitzicht', 'wat het bedrijf verwacht', 1)]),
                 1: vergelijk(('📈', 'Winst dit jaar', ['hoger dan vorig jaar']), ('🔭', 'Wat beleggers verwachtten', ['nog hoger'], 1), 'Meer winst, toch een lagere koers', 'Het verschil met de verwachting doet de koers bewegen.'),
                 2: emoji('⚠️', 'Winstwaarschuwing', 'het bedrijf verwacht minder winst dan het eerder zei')},
             4: {0: kaarten([('📱', 'Apple', 'iPhone'), ('💻', 'Microsoft', 'Windows, Office'), ('🧠', 'Nvidia', 'chips voor AI'), ('🔎', 'Alphabet', 'Google, YouTube'),
                             ('📦', 'Amazon', 'webwinkel, cloud'), ('💬', 'Meta', 'Facebook, Instagram'), ('🚗', 'Tesla', 'elektrische auto’s')], 'De Magnificent 7', opeenvolgend=True),
                 1: emoji('🧮', 'Beurswaarde', 'de koers van één aandeel × het aantal aandelen'),
                 2: lijst('Hoe zwaar de grootste wegen', [('De Magnificent 7 in de S&P 500', '± een derde'), ('De 10 grootste bedrijven in de wereldlijst MSCI ACWI', '± een kwart')],
                          voetnoot='S&P 500: december 2026 (32,6%). MSCI ACWI: 31 juli 2026 (24,2%). De weging verandert elke dag.'),
                 4: kaarten([('🇯🇵', '1989', 'Japan: bijna de helft van de wereldwijde beurswaarde'), ('📉', 'Daarna', 'zakte dat sterk'), ('⚖️', 'Een index', 'past zich vanzelf aan')], 'De grootste blijven niet altijd de grootste', opeenvolgend=True)},
             5: {0: kaarten([('🛢️', 'Energie', 'duurdere olie en gas'), ('🚧', 'Invoertarieven', 'extra belasting op spullen uit het buitenland'), ('📰', 'Oorlog', 'onzekerheid'), ('🏭', 'Recessie', 'de economie krimpt')],
                             'Nieuws dat de beurs beweegt', kolommen=2, opeenvolgend=True),
                 2: {'type': 'lijnen', 'titel': 'Wereldaandelen sinds 2001: € 100', 'yAs': '€', 'series': [{'naam': 'wereldaandelen', 'bron': 'wereldMaand', 'start': 100}],
                     'xLabels': ['2001', '2013', '2026'], 'duur': 3000, 'markers': [
                         {'reeks': 0, 'positie': _maandpos(2003, 3), 'label': '2003', 'tekst': 'Na de internetbubbel: het dieptepunt kwam pas in maart 2003.'},
                         {'reeks': 0, 'positie': _maandpos(2009, 2), 'label': '2009', 'tekst': 'De financiële crisis van 2008: begin 2009 het dieptepunt.'},
                         {'reeks': 0, 'positie': _maandpos(2020, 3), 'label': 'corona', 'tekst': 'Maart 2020: corona. Begin 2021 stond de koers terug op het niveau van februari 2020.'},
                         {'reeks': 0, 'positie': _maandpos(2022, 9), 'label': '2022', 'tekst': '2022: hoge inflatie en stijgende rente.'}],
                     'voetnoot': MAANDSTANDEN}},
             6: {0: stroom('Zo groeit een bubbel', [('📈', 'De prijs stijgt', 'mensen merken het'), ('👥', 'Meer mensen kopen', 'omdat de prijs stijgt'), ('🚀', 'Nog hoger', 'nieuwe kopers duwen'), ('💥', 'Geen nieuwe kopers', 'de bel knapt', 1)]),
                 1: staven('De Nasdaq rond de internetbubbel', [{'label': 'maart 2000', 'waarde': 5049, 'tekst': '5.049'}, {'label': 'oktober 2002', 'waarde': 1114, 'tekst': '1.114 (−78%)'},
                                                                 {'label': 'april 2015', 'waarde': 5056, 'tekst': '5.056'}], opeenvolgend=True, tempo=700, voetnoot='Nasdaq Composite, slotstand in punten.'),
                 3: vergelijk(('🫧', 'Wie aan een bubbel denkt', ['hoge prijzen', 'enorme investeringen in AI']), ('🏭', 'Wie dat niet doet', ['echte, grote winsten', 'anders dan veel bedrijven in 2000']), 'En AI?', 'Niemand weet het vooraf.')}},
    sim=dict(type='rentehendel', sleutels={'Coach bij de start': 'start', 'Coach na de opdracht': 'na'})),
 'Zelf aandelen kiezen?': dict(level=102, sleutel='aandelen', badge='🔍',
    start=emoji('🔍', 'Zelf aandelen kiezen?', 'twintig bedrijfjes, jij kiest er vijf'),
    beelden={1: {0: vergelijk(('⚖️', 'De balans', ['wat het bedrijf bezit', 'betaald met eigen geld of schulden']), ('🧾', 'De resultatenrekening', ['omzet min kosten', 'is de winst']), 'Het jaarverslag'),
                 1: lijst('Koers-winstverhouding (K/W)', [('Koers van één aandeel', '€ 20'), ('Winst per aandeel', '€ 1')], ('K/W: 20 ÷ 1', '20'), 'De hele wereldbeurs: rond 20 (eind 2026).'),
                 2: lijst('Dividendrendement', [('Dividend per jaar', '€ 0,60'), ('Koers van één aandeel', '€ 20')], ('0,60 ÷ 20', '3%'))},
             2: {0: stroom('Wat is een aandeel waard?', [('🪙', 'Winst volgend jaar', 'telt het meest'), ('🪙', 'Over 10 jaar', 'telt minder'), ('🌫️', 'Over 30 jaar', 'onzeker'), ('🏺', 'Alles samen', 'wat het aandeel waard is', 1)]),
                 1: vergelijk(('🅰️', 'Bedrijf A', ['30 keer de winst']), ('🅱️', 'Bedrijf B', ['15 keer de winst']), 'Vergelijken', 'Groeit A sneller? Heeft het minder schulden?'),
                 2: emoji('⚖️', 'Jouw schatting tegenover de koers', 'De koers is de schatting van alle kopers en verkopers samen.')},
             3: {0: kaarten([('🌱', 'Groei', 'snel groeiende bedrijven, hoge K/W'), ('🔍', 'Waarde', 'te goedkoop volgens de belegger, lage K/W'), ('🚰', 'Dividend', 'stabiele bedrijven, elk jaar dividend')],
                            'Drie stijlen', opeenvolgend=True, voetnoot='Geen enkele stijl wint altijd.'),
                 1: vergelijk(('📈', 'Voor het dividend', ['aandeel € 20', 'op je rekening € 0']), ('💶', 'Na het dividend', ['aandeel ± € 19,40', 'op je rekening € 0,60, min 30% roerende voorheffing']),
                              'Een dividend is geen extra geld', 'Rekenvoorbeeld.')},
             4: {0: kaarten([('📰', 'Wat iedereen weet', 'zit al in de koers'), ('⭐', 'Weinig steraandelen', '± 4 op 100 maakten alle meerwinst'), ('🧑‍💼', 'Ook profs', '± 9 op 10 deden het minder goed dan hun index')],
                            'Waarom is het moeilijk?', opeenvolgend=True),
                 2: lijst('Beurstaks op een aankoop van € 300', [('Los aandeel (0,35%)', '€ 1,05'), ('De meeste ETF’s (0,12%)', '€ 0,36')])},
             5: {0: emoji('🚀', 'GameStop, januari 2021', 'op een bepaald moment ± 1.600% hoger, begin februari weer diep gezakt')}},
    sim=dict(type='kiesVijf', sleutels={'Coach bij de start': 'start', 'Coach na een paar keer': 'naPaarKeer'})),
 'Bekende beleggers': dict(level=103, sleutel='beleggers', badge='📚',
    start=emoji('📚', 'Bekende beleggers', 'Graham · Buffett · Bogle · Lynch · Burry'),
    beelden={1: {0: emoji('📘', 'Benjamin Graham', 'De intelligente belegger, 1949'),
                 1: vergelijk(('😄', 'Mister Market is vrolijk', ['hij roept een hoge prijs']), ('😟', 'Mister Market is bang', ['hij roept een lage prijs']), 'Mister Market belt aan', 'Jij kiest zelf: kopen, verkopen of niets doen.')},
             2: {0: emoji('🏢', 'Warren Buffett', 'leerling van Graham, houdt bedrijven heel lang'),
                 1: vergelijk(('📊', 'Een goedkoop indexfonds', ['volgt de S&P 500', '± 7% per jaar'], 1), ('🎩', 'Vijf dure fondsen van fondsen', ['gekozen door een prof', '± 2% per jaar']),
                              'De weddenschap, 2008 tot 2017', 'Na alle kosten. Het verleden is geen garantie voor de toekomst.')},
             3: {0: kaarten([('📅', '1976', 'het eerste indexfonds voor gewone beleggers'), ('🎯', 'Het doel', '150 miljoen dollar'), ('💧', 'Opgehaald', '11 miljoen dollar'), ('😂', 'De bijnaam', 'Bogle’s Folly')],
                            'John Bogle', kolommen=2, opeenvolgend=True)},
             4: {0: emoji('🛒', 'Peter Lynch', '1977 tot 1990: gemiddeld ± 29% per jaar'),
                 1: emoji('🏠', 'Michael Burry', 'zag de crisis van 2008 vroeg aankomen'),
                 2: kaarten([('🔍', 'Lynch', 'begrijp waarin je belegt'), ('⏳', 'Burry', 'gelijk hebben vraagt geduld')], 'Wat leren ze ons?')}},
    sim=dict(type='wieZeiHet', sleutels={'Coach bij de start': 'start', 'Coach na het spel': 'na'})),
}

# Lange stukken in delen, telkens met een rustpunt ('Verder'): bij welke zin een nieuw deel begint (0 = de eerste zin).
# In het document blijft het één alinea; een stuk van meer dan 450 tekens zonder verdeling geeft een waarschuwing.
DELEN = {'l2-b2-4': [3], 'l4-b2-3': [2, 7], 'l5-b2-4': [3], 'l6-b2-3': [4], 'l6-b2-4': [3], 'l7-b2-3': [4, 7],
         'l9-b2-5': [3], 'l11-b4-1': [2], 'l16-b1-4': [2, 5], 'l16-b2-4': [3], 'l101-b2-4': [4]}
def verdeel(uit):
    for b in uit['blokjes']:
        for k in b['kaarten']:
            nieuw = []
            for r in k['coach']:
                if r['id'] not in DELEN:
                    if len(r['tekst']) > 450: print(f"!! {r['id']}: {len(r['tekst'])} tekens, verdeel dit stuk (DELEN)")
                    nieuw.append(r); continue
                zinnen = re.split(r'(?<=[.?!]) (?=[A-Z‘])', r['tekst']); grens = [0, *DELEN[r['id']], len(zinnen)]
                for d in range(len(grens) - 1):
                    deel = {**r, 'id': r['id'] + (f'-{d + 1}' if d else ''), 'tekst': ' '.join(zinnen[grens[d]:grens[d + 1]])}
                    if d: deel['wachtVoor'] = True
                    nieuw.append(deel)
            k['coach'] = nieuw


def maak_bonus(md):
    lessen, vragen = ld.lees_bonus_lessen(md), ld.lees_bonus_vragen(md)
    for titel, cfg in CB.items():
        L, V, n = lessen[titel], vragen[titel], cfg['level']
        uit = {'level': n, 'bonus': True, 'sleutel': cfg['sleutel'], 'titel': titel, 'badge': L.get('badge', ''), 'badgeIcoon': cfg['badge'], 'duur': L['duur'], 'stem': False,
               'start': {'visual': cfg['start'], 'coach': [{'id': f'l{n}-start-1', 'tekst': L['start']['coach']}]},
               'terugblik': {'id': f'l{n}-terug-1', 'tekst': L.get('terugblik', 'Eerst een paar vragen van de vorige levels.')}, 'blokjes': []}
        for b, B in enumerate(L['blokjes'], 1):
            zinnen = [z for K in B['kaarten'] for z in K['coach']]
            beelden = cfg['beelden'].get(b, {})
            kaarten_uit, huidige = [], None
            for i, z in enumerate(zinnen):
                if i in beelden or huidige is None:
                    huidige = {'visual': beelden.get(i), 'coach': []}; kaarten_uit.append(huidige)
                regel = {'id': f'l{n}-b{b}-{i + 1}', 'tekst': z['tekst']}
                if z['verdieping']: regel['verdieping'] = True
                huidige['coach'].append(regel)
            blok = {'titel': B['titel'], 'kaarten': kaarten_uit, 'vragen': B['vragen'], **({'verdieping': B['verdieping']} if B['verdieping'] else {})}
            uit['blokjes'].append(blok)
        S, sc = L['sim'], cfg['sim']
        coach = {}
        for k, r in enumerate(S['regels'], 1):
            if sc['sleutels'].get(r['label']): coach[sc['sleutels'][r['label']]] = {'id': f'l{n}-sim-{k}', 'tekst': r['tekst']}
        uit['simulatie'] = {'titel': S['titel'], 'type': sc['type'], 'coach': coach}
        uit['afsluiting'] = {'coach': {'id': f'l{n}-einde-1', 'tekst': L['afsluiting']}}
        uit['vragen'] = V
        uit['algemeen'] = {'vragenIntro': {'id': 'alg-vragen-1', 'tekst': 'Eens kijken of je alles goed onthouden hebt.'},
                           'herhaling': {'id': 'alg-herh-1', 'tekst': 'Nog niet genoeg juist voor dit level. We doen de blokjes met fouten nog eens, met dezelfde vragen in een andere volgorde.'},
                           'herkansing': {'id': 'alg-herk-1', 'tekst': 'Deze vraag kwam al eens. Probeer opnieuw.'}}
        for b in uit['blokjes']:
            for c in b['vragen']: assert c in V, f'{titel}: vraag {c} ontbreekt in de vragenbank'
        verdeel(uit)
        with open(os.path.join(UIT, f'level{n}.json'), 'w', encoding='utf-8') as f:
            json.dump(uit, f, ensure_ascii=False, indent=1); f.write('\n')
    with open(os.path.join(UIT, 'bonuslevels.json'), 'w', encoding='utf-8') as f:
        json.dump([{'level': c['level'], 'sleutel': c['sleutel'], 'titel': t, 'badge': lessen[t].get('badge', ''), 'badgeIcoon': c['badge'], 'duur': lessen[t]['duur']} for t, c in CB.items()], f, ensure_ascii=False, indent=1); f.write('\n')
    print(f'{len(CB)} bonuslevels gemaakt.')


def maak(md):
    lessen, vragen, kraken = ld.lees_lesteksten(md), ld.lees_vragen(md), ld.lees_kraken(md)
    wijzigingen = []
    for n in range(2, 17):
        L, cfg = lessen[n], C[n]
        def fix(t, waar):
            for oud, nieuw in cfg['fixes']:
                if oud in t:
                    t = t.replace(oud, nieuw); wijzigingen.append({'level': n, 'waar': waar, 'oud': oud, 'nieuw': nieuw})
            return t
        uit = {'level': n, 'titel': L['titel'], 'badge': L.get('badge', ''), 'badgeIcoon': cfg['badge'], 'duur': L['duur'],
               'start': {'visual': cfg['start'], 'coach': [{'id': f'l{n}-start-1', 'tekst': fix(L['start']['coach'], 'les')}]},
               'terugblik': {'id': f'l{n}-terug-1', 'tekst': L.get('terugblik', 'Eerst twee vragen van de vorige levels.')}, 'blokjes': []}
        for b, B in enumerate(L['blokjes'], 1):
            zinnen = [z for K in B['kaarten'] for z in K['coach']]
            beelden = cfg.get('beelden', {}).get(b, {})
            wacht = set(cfg.get('wacht', {}).get(b, []))
            kaarten_uit, huidige = [], None
            for i, z in enumerate(zinnen):
                # Na een tabel gaat de tekst niet vanzelf verder naar het volgende beeld: eerst rustig lezen, dan "Verder".
                if i in beelden and huidige is not None and isinstance(huidige['visual'], dict) and huidige['visual'].get('type') == 'tabel':
                    wacht.add(i)
                if i in beelden or huidige is None:
                    huidige = {'visual': beelden.get(i), 'coach': []}; kaarten_uit.append(huidige)
                regel = {'id': f'l{n}-b{b}-{i + 1}', 'tekst': fix(z['tekst'], 'les')}
                if z['verdieping']: regel['verdieping'] = True
                if i in wacht: regel['wachtVoor'] = True
                huidige['coach'].append(regel)
            blok = {'titel': B['titel'], 'kaarten': kaarten_uit, 'vragen': B['vragen'], **({'verdieping': B['verdieping']} if B['verdieping'] else {})}
            uit['blokjes'].append(blok)
        S, sc = L['sim'], cfg.get('sim')
        if S and sc:
            coach, k = {}, 0
            if sc.get('start'): coach['start'] = {'id': f'l{n}-sim-0', 'tekst': sc['start']}
            for r in S['regels']:
                sleutel = sc['sleutels'].get(r['label'])
                if sleutel:
                    k += 1; coach[sleutel] = {'id': f'l{n}-sim-{k}', 'tekst': fix(r['tekst'], 'les')}
            uit['simulatie'] = {'titel': S['titel'], 'type': sc['type'], 'coach': coach}
        uit['afsluiting'] = {'coach': {'id': f'l{n}-einde-1', 'tekst': fix(L['afsluiting'], 'les')}}
        K = kraken[n]
        uit['kraken'] = {'voorGetal': {'id': f'l{n}-kraak-1', 'tekst': K['voorGetal']}, 'titel': K['titel'], 'naKlik': {'id': f'l{n}-kraak-3', 'tekst': K['naKlik']},
                         **({'naGetal': {'id': f'l{n}-kraak-2', 'tekst': K['naGetal']}} if K['naGetal'] else {})}
        uit['vragen'] = {c: {**v, 'vraag': fix(v['vraag'], 'vragen'), 'uitleg': fix(v['uitleg'], 'vragen'), 'opties': [fix(o, 'vragen') for o in v['opties']]} for c, v in vragen[n].items()}
        uit['algemeen'] = {'vragenIntro': {'id': 'alg-vragen-1', 'tekst': 'Eens kijken of je alles goed onthouden hebt.'},
                           'herhaling': {'id': 'alg-herh-1', 'tekst': 'Nog niet genoeg juist voor dit level. We doen de blokjes met fouten nog eens, met dezelfde vragen in een andere volgorde.'},
                           'herkansing': {'id': 'alg-herk-1', 'tekst': 'Deze vraag kwam al eens. Probeer opnieuw.'}}
        # Controle: elke tekstverbetering moet ergens gebruikt zijn
        for oud, _ in cfg['fixes']:
            if not any(w['oud'] == oud and w['level'] == n for w in wijzigingen): print(f'!! level {n}: verbetering niet gevonden: {oud[:60]}')
        verdeel(uit)
        with open(os.path.join(UIT, f'level{n}.json'), 'w', encoding='utf-8') as f:
            json.dump(uit, f, ensure_ascii=False, indent=1); f.write('\n')
    # unieke wijzigingen voor het document
    uniek = []
    for w in wijzigingen:
        if not any(u['oud'] == w['oud'] and u['waar'] == w['waar'] for u in uniek): uniek.append(w)
    with open(os.path.join(HIER, 'tekstwijzigingen.json'), 'w', encoding='utf-8') as f:
        json.dump(uniek, f, ensure_ascii=False, indent=1)
    print(f'{len(range(2, 17))} levels gemaakt, {len(uniek)} tekstwijzigingen.')

if __name__ == '__main__':
    _md = open(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/doc.md', encoding='utf-8').read()
    maak(_md); maak_bonus(_md)
