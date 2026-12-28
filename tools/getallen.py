"""Bronnenbibliotheek en berekeningen van alle getallen in de app.

Elk getal heeft:
- level: waar het staat (1-16, of 'eindtest')
- tekst: een stukje tekst zoals het letterlijk in de app staat (zo vindt de controle het terug)
- soort: 'bron' (feit uit een bron) of 'berekening' (uitgerekend)
- bron: sleutel (of lijst van sleutels) uit BRONNEN (ook bij een berekening: waar de invoer vandaan komt)
- berekening: de uitgewerkte berekening in woorden, zoals ze in het leerplan komt
- reken: een functie die de berekening opnieuw uitvoert (enkel bij soort 'berekening')
- verwacht: het getal zoals het in de app staat; afronding: tot op hoeveel het afgerond is
- status: 'ok', of 'na te kijken' met een opmerking

Afrondingsregel voor tieners (hoogstens zo grof afronden, preciezer mag altijd): bedragen tot 100 op € 1, tot 1.000 op € 10, tot 10.000 op € 100, daarboven op € 1.000; procenten op hele procenten
(kleine verschillen zoals 0,5% mogen met één cijfer na de komma); altijd 'ongeveer' of '±' als er afgerond is.
"""

GERAADPLEEGD = '25 en 26 december 2026'

BRONNEN = {
    'ecb-strategie': {'naam': 'Europese Centrale Bank: strategie van het monetair beleid (doel van 2% inflatie op middellange termijn)',
                      'url': 'https://www.ecb.europa.eu/mopo/strategy/html/index.nl.html'},
    'nbb-2022': {'naam': 'Nationale Bank van België, Verslag 2022, hoofdstuk 3: inflatie 2022 gemiddeld 9,6%, hoogste sinds de jaren 1970',
                 'url': 'https://nbb.be/doc/ts/publications/nbbreport/2022/nl/t1/verslag2022_tii_h3.pdf'},
    'statbel-cpi-2021-01': {'naam': 'Statbel, consumptieprijsindex januari 2021: 109,97 punten (2013 = 100)',
                            'url': 'https://statbel.fgov.be/en/news/inflation-decreases-and-amounts-026'},
    'statbel-cpi-2025-12': {'naam': 'Statbel, consumptieprijsindex december 2025: 136,29 punten (2013 = 100)',
                            'url': 'https://bestat.statbel.fgov.be/bestat/api/views/1e33c9bc-20f4-4699-adff-f800da946ed9/result/PDF'},
    'ubs-yearbook-2025': {'naam': 'UBS Global Investment Returns Yearbook 2025 (Dimson, Marsh, Staunton): wereldwijd sinds 1900 reëel per jaar aandelen 5,2%, obligaties 1,7%, kortlopend spaargeld (bills) 0,5%',
                          'url': 'https://www.jbs.cam.ac.uk/2025/report-stocks-have-far-outperformed-over-the-past-125-years/'},
    'cs-yearbook-2017': {'naam': 'Credit Suisse Global Investment Returns Yearbook 2017 (Dimson, Marsh, Staunton), hoofdstuk 1: in acht landen, waaronder België, brachten kortlopende spaarbeleggingen (bills) sinds 1900 minder op dan de inflatie',
                         'url': 'https://engineeredportfolio.com/wp-content/uploads/2017/07/credit-suisse-global-investment-returns-yearbook-2017-en.pdf'},
    'msci-q1-2020': {'naam': 'MSCI, Factors in Focus (2020): wereldwijde aandelen −21,3% in het eerste kwartaal van 2020',
                     'url': 'https://www.msci.com/research-and-insights/blog-post/factors-in-focus-risk-sentiment-and-factor-dynamics-in-a-crisis'},
    'wikifin-tob': {'naam': 'Wikifin (FSMA): beurstaks (TOB) 0,12% (max. € 1.300) voor obligaties, distributie-ETF’s en kapitalisatie-ETF’s van een andere EER-regulator; 0,35% (max. € 1.600) voor aandelen; 1,32% (max. € 4.000) voor kapitalisatie-ETF’s op de FSMA-lijst',
                    'url': 'https://www.wikifin.be/nl/belasting-werk-en-inkomen/belastingaangifte/je-roerend-inkomen/de-belastingen-op-je-belgische'},
    'msci-world-eur': {'naam': 'MSCI World Index (EUR), factsheets: jaarrendement 2008 −37,24% (bruto), 2022 −12,78% (netto)',
                       'url': 'https://www.msci.com/documents/10199/890dd84d-3750-4656-87f2-1229ed5a5d6e'},
    'investingintheweb-msci': {'naam': 'Investing in the Web, MSCI World historische gegevens: grootste daling in euro 53,6% (mei 2001 tot maart 2009), in dollar 57,8% (oktober 2007 tot maart 2009)',
                               'url': 'https://investingintheweb.com/blog/msci-world-index-historical-data/'},
    'jpm-gtm-2022': {'naam': 'J.P. Morgan Asset Management, Guide to the Markets (2de kwartaal 2022): spreiding van rendementen S&P 500 1950–2021, 1 jaar van −39% tot +47%, 20 jaar slechtste periode +6% per jaar',
                     'url': 'https://am.jpmorgan.com/content/dam/jpm-am-aem/global/en/insights/market-insights/Investing-with-composure-2Q22.pdf'},
    'nikkei-2024': {'naam': 'Nippon.com (februari 2024): de Nikkei 225 haalde na 34 jaar en 2 maanden zijn record van 29 december 1989 opnieuw',
                    'url': 'https://www.nippon.com/en/japan-data/h01927/nikkei-index-sets-first-record-high-since-1989.html'},
    'euronext-bel20': {'naam': 'Euronext: de BEL20 bevat de 20 grootste en meest verhandelde aandelen op Euronext Brussel',
                       'url': 'https://live.euronext.com/en/product/indices/BE0389555039-XBRU'},
    'stoxx-sx5e': {'naam': 'STOXX: de Euro Stoxx 50 bevat 50 grote bedrijven uit landen van de eurozone',
                   'url': 'https://www.stoxx.com/index/sx5e/'},
    'spdji-sp500': {'naam': 'S&P Dow Jones Indices: de S&P 500 volgt 500 grote Amerikaanse bedrijven (503 aandelen, omdat enkele bedrijven twee soorten aandelen hebben)',
                    'url': 'https://www.spglobal.com/spdji/en/indices/equity/sp-500/'},
    'msci-acwi-imi': {'naam': 'MSCI ACWI IMI Index (EUR), factsheet 30 november 2026: 7.993 bedrijven uit 23 ontwikkelde landen en 24 groeilanden',
                      'url': 'https://www.msci.com/documents/10199/255599/msci-acwi-imi-index-eur-net.pdf'},
    'bessembinder-2018': {'naam': 'Hendrik Bessembinder, ‘Do stocks outperform Treasury bills?’, Journal of Financial Economics (2018): 25.967 Amerikaanse aandelen 1926–2016; 1.092 bedrijven (4,3%) zorgden voor alle winst boven kortlopend spaargeld (Treasury bills); meer dan de helft had over hun hele beursleven een negatief rendement',
                          'url': 'https://blogs.wpcarey.asu.edu/20171206-home-runs-stock-market-are-harder-hit-we-thought'},
    'msci-world-2025-12': {'naam': 'MSCI World Index, factsheet 31 december 2025: 1.320 bedrijven uit 23 ontwikkelde landen, waarvan 71,8% Verenigde Staten (in 2026 tussen 1.249 en 1.320 bedrijven, VS tot 72,8%)',
                           'url': 'https://www.msci.com/documents/10199/84bf24dc-d9ce-4a2b-84fa-a12db8c46b41'},
    'msci-acwi-imi-landen': {'naam': 'MSCI, ‘A complete geographic breakdown of the MSCI ACWI IMI’ (gewichten 30 juni 2026): VS 62,7%, Japan 5,6%, Taiwan 3,4%, VK 3,1%, Canada 3,0%, China 2,2%, Frankrijk 2,0%, Zwitserland 1,9%, Duitsland 1,8%, Australië 1,5%, India 1,5%, Nederland 1,3%, België 0,27% …',
                             'url': 'https://www.msci.com/downloads/web/msci-com/research-and-insights/video/acwi-imi-complete-geographic-breakdown/february-2026/a-complete-geographic-breakdown-of-the-msci-acwi-imi.pdf'},
    'nikkei-historiek': {'naam': 'Nikkei 225, slotstand op het einde van elk jaar (o.a. 1989: 38.915,87; 2002: 8.578,95; 2011: 8.455,35; 2024: 39.894,54)',
                         'url': 'https://en.wikipedia.org/wiki/Nikkei_225'},
    'japan-1989': {'naam': 'Y. He (2021), What has gone wrong with Japan’s stock performance over the last three decades?: in 1989 was Japan 45% van de wereldwijde beurswaarde (de VS volgden met ongeveer een derde)',
                   'url': 'https://yanhe.pages.iu.edu/pub2021-Journal%20of%20Applied%20Business%20and%20Economics.pdf'},
    'nasdaq-100': {'naam': 'Nasdaq: de Nasdaq-100 bevat de 100 grootste niet-financiële bedrijven op de Nasdaq-beurs',
                   'url': 'https://www.nasdaq.com/solutions/global-indexes/nasdaq-100'},
    'esma-kosten-2025': {'naam': 'ESMA, Report on total costs of investing in UCITS and AIFs (november 2025): totale jaarkosten voor particulieren van ongeveer 0,5% (passieve obligatiefondsen) tot ongeveer 2% (actieve aandelenfondsen); ETF’s en passieve fondsen zijn goedkoper',
                         'url': 'https://www.esma.europa.eu/sites/default/files/2025-11/ESMA50-1949966494-3918_Report_on_total_costs_of_investing_in_UCITS_and_AIFs.pdf'},
    'testaankoop-instap': {'naam': 'Test Aankoop, onderzoek instapkosten van fondsen bij Belgische banken: de meeste banken rekenen instapkosten van 1,5% tot 3%',
                           'url': 'https://www.test-aankoop.be/invest/beleggen/fondsen/analysis/2021/09/instapkosten-minimuminleg-fondsen-onderzoek'},
    'testaankoop-brokers': {'naam': 'Test Aankoop, vergelijking van brokers in België: aankoopkosten voor ETF’s van ongeveer € 1 (bv. Belfius ReBel € 1, BUX € 0,99) tot € 2,50 en meer (bv. Bolero € 2,50 tot € 250)',
                            'url': 'https://www.test-aankoop.be/geld/beleggen/nieuws/beleggen-etf-belfius-ing-kosten-vergelijking'},
    'curvo-ter': {'naam': 'Curvo, kosten van een ETF: brede ETF’s vanaf 0,05% per jaar, portefeuilles van brede ETF’s gemiddeld 0,17% tot 0,27% per jaar; bankfondsen soms meer dan 2%',
                  'url': 'https://curvo.eu/nl/artikel/kosten-etf'},
    'priips-sri': {'naam': 'Europese verordening 2017/653 (PRIIPs): het essentiële-informatiedocument toont een samenvattende risico-indicator van 1 (laag) tot 7 (hoog)',
                   'url': 'https://eur-lex.europa.eu/legal-content/NL/TXT/?uri=CELEX:32017R0653'},
    'spiva-us-2025': {'naam': 'S&P Dow Jones Indices, SPIVA U.S. Scorecard Year-End 2025: actieve Amerikaanse fondsen voor grote bedrijven die het minder goed deden dan de S&P 500: 1 jaar 78,78%, 5 jaar 88,96%, 15 jaar 89,93%, 20 jaar 92,89% (SPIVA bestaat sinds 2002)',
                      'url': 'https://www.spglobal.com/spdji/en/documents/spiva/spiva-us-year-end-2025.pdf'},
    'staatsbon-2026-06': {'naam': 'Federaal Agentschap van de Schuld, persbericht 21 mei 2026: coupon staatsbon op 1 jaar (uitgifte 4 juni 2026) 2,50%',
                          'url': 'https://news.belgium.be/nl/node/43973/pdf'},
    'msci-world-net-eur-jaren': {'naam': 'MSCI World Index (EUR, netto, met dividenden), jaarrendementen in de factsheets: 2016 10,73%; 2017 7,51%; 2018 −4,11%; 2019 30,02%; 2020 6,33%; 2021 31,07%; 2022 −12,78%; 2023 19,60%; 2024 26,60%; 2025 6,77%',
                                 'url': 'https://www.msci.com/documents/10199/fcd74583-d00c-45cb-69f2-ce187bd747bc'},
    'ishares-aggh': {'naam': 'iShares Core Global Aggregate Bond UCITS ETF (EUR hedged): jaarrendement 2022 −13,64% (2018 −1,11; 2019 4,95; 2020 3,88; 2021 −2,53; 2023 4,56; 2024 1,53; 2025 2,56)',
                     'url': 'https://www.blackrock.com/lu/intermediaries/products/291770/ishares-core-global-aggregate-bond-ucits-etf'},
    'icaria-eur': {'naam': 'Icaria Capital, jaarrendementen in euro (vóór 1999 Duitse mark): MSCI World bruto met dividenden en LBMA-goudprijs (o.a. goud 2008 +10,3%, 2013 −30,5%, 2022 +6,7%, 2024 +33,5%, 2025 +48,0%); gebruikt in de goudsimulatie',
                   'url': 'https://www.icariacapital.com/'},
    'lbma-goud-jaarslot': {'naam': 'LBMA-goudprijs (namiddag) in dollar op het einde van elk jaar, via World Gold Council (o.a. top januari 1980 $ 850; 2000 $ 272,65; 2008 $ 869,75; 2024 $ 2.609)',
                           'url': 'https://www.gold.org/goldhub/data/gold-prices'},
    'wgc-2025-12': {'naam': 'World Gold Council, Gold market commentary december 2025: goud sloot 2025 af op $ 4.368 per ounce (+67% in dollar, +47,6% in euro)',
                    'url': 'https://www.gold.org/goldhub/research/gold-market-commentary-december-2025'},
    'goud-2026': {'naam': 'Gold Avenue, ‘Gold price in 2026’ (18 december 2026): record van de LBMA-prijs $ 5.405 op 29 januari 2026; op 1 december 2026 $ 3.663,83, 34,5% onder het record',
                  'url': 'https://www.goldavenue.com/en/blog/newsletter-precious-metals-spotlight/gold-price-in-2026-five-events-that-moved-the-market'},
    'bls-cpi': {'naam': 'U.S. Bureau of Labor Statistics, consumentenprijsindex (CPI-U): januari 1980 77,8; september 2025 ongeveer 324',
                'url': 'https://data.bls.gov/timeseries/CUUR0000SA0'},
    'wgc-allocatie': {'naam': 'World Gold Council, Gold as a strategic asset (2025), samengevat door Xetra-Gold: de beste verhouding tussen risico en rendement lag naargelang het profiel ongeveer tussen 5% en 10% goud',
                      'url': 'https://www.xetra-gold.com/en/detail/to-what-extent-does-gold-increase-risk-adjusted-returns/'},
    'testaankoop-tob-etc': {'naam': 'Test Aankoop, beurstaks op trackers: ETC’s (bv. goud) 0,35%, ETN’s 0,12%, ETF’s 0,12%, 0,35% of 1,32%',
                            'url': 'https://www.test-aankoop.be/invest/beleggen/fondsen/dossiers/trackers-beleggen-wat-waarom-hoe-onderscheid-etf-fonds/beurstaks-tob-betalen-etf'},
    'bitcoin-whitepaper': {'naam': 'Bitcoin.org, veelgestelde vragen: er zullen nooit meer dan 21 miljoen bitcoins bestaan',
                           'url': 'https://bitcoin.org/en/faq'},
    'bitcoin-historiek': {'naam': 'Wikipedia, History of bitcoin: top dec. 2017 ongeveer $ 19.700, dieptepunt dec. 2018 ongeveer $ 3.200; top nov. 2021 ongeveer $ 69.000, dieptepunt nov. 2022 ongeveer $ 15.500; eerdere dalingen van meer dan 70% in 2011 en 2014–2015',
                          'url': 'https://en.wikipedia.org/wiki/History_of_bitcoin'},
    'bitcoin-2026': {'naam': 'Crypto Briefing (december 2026): record van ongeveer $ 126.200 op 6 oktober 2025; begin december 2026 dieptepunten rond $ 41.000, een daling van 62% tot 68%; eind december rond $ 45.000–46.000',
                     'url': 'https://cryptobriefing.com/bitcoin-longest-bear-market-history/'},
    'ishares-bitcoin-kid': {'naam': 'iShares Bitcoin ETP, essentiële-informatiedocument (2026): risico-indicator 6 op 7 (ook CoinShares Bitcoin ETP: 6 op 7)',
                            'url': 'https://www.ishares.com/gls-download/literature/kiid/uk_priips-ishares-bitcoin-etp-gb-xs2940466316-en.pdf'},
    'msci-acwi-dd-2020': {'naam': 'MSCI ACWI Index (EUR), factsheet oktober 2026: grootste daling sinds november 2009 33,43%, van 19 februari tot 23 maart 2020',
                          'url': 'https://www.msci.com/documents/10199/651cff8f-1957-4c2c-9eba-206badf2a46d'},
    'vanguard-lumpsum': {'naam': 'Vanguard, Cost averaging: invest now or temporarily hold your cash? (februari 2023): alles meteen beleggen deed het in ongeveer twee derde van de gevallen beter dan gespreid instappen in 3 gelijke delen, één per maand, vergeleken na een jaar (MSCI World 1976–2022: 67,7%; over 4 maanden 69,7%, 5 maanden 71,7%, 6 maanden 72,6%)',
                         'url': 'https://corporate.vanguard.com/content/dam/corp/research/pdf/cost_averaging_invest_now_or_temporarily_hold_your_cash.pdf'},
    'morningstar-gap-2026': {'naam': 'Morningstar, Mind the Gap 2026: de gemiddelde belegde dollar in Amerikaanse fondsen haalde over 10 jaar tot eind 2025 8,7% per jaar, de fondsen zelf 9,9%: 1,2 procentpunt minder door slechte timing',
                             'url': 'https://www.morningstar.com/en-us/business/insights/research/mind-the-gap'},
    'barber-odean-2000': {'naam': 'Barber en Odean, Trading is hazardous to your wealth (Journal of Finance, 2000): de 20% beleggers die het meest handelden haalden 11,4% per jaar, de markt 17,9% (6,5 procentpunt minder)',
                          'url': 'https://faculty.haas.berkeley.edu/odean/papers%20current%20versions/individual_investor_performance_final.pdf'},
    'fod-meerwaardebelasting': {'naam': 'FOD Financiën, meerwaardebelasting (sinds 1 januari 2026): 10% op gerealiseerde winst, jaarlijkse vrijstelling 10.000 euro (2026, geïndexeerd), niet gebruikte vrijstelling tot 1.000 euro per jaar over te dragen, 5 jaar lang (max. 15.000 euro); inhouding door de bank (opt-in) of zelf aangeven (opt-out)',
                                'url': 'https://fin.belgium.be/nl/particulieren/belastingaangifte/inkomsten/meerwaardebelasting'},
    'wikifin-rv': {'naam': 'Wikifin (FSMA): op de meeste dividenden en intresten betaal je 30% roerende voorheffing; bij obligatiefondsen en -trackers 30% op het obligatiegedeelte van de meerwaarde',
                   'url': 'https://www.wikifin.be/node/1001'},
    'bnp-meerwaardebelasting': {'naam': 'BNP Paribas Fortis, tien vragen over de meerwaardebelasting: bij obligatiefondsen 30% roerende voorheffing op het rentegedeelte (Reynderstaks) en 10% meerwaardebelasting op de rest van de winst',
                                'url': 'https://www.bnpparibasfortis.be/nl/public/article/meerwaardebelasting'},
    'curvo-nasdaq-eur': {'naam': 'Curvo Backtest, Nasdaq-100 in euro: slechtste jaar in 2015–2025 was 2022 met −28,4% (2019 +41,7%, 2023 +49,3%)',
                         'url': 'https://curvo.eu/backtest/en/market-index/nasdaq-100?currency=eur'},
    'msci-world-vol': {'naam': 'MSCI World (EUR, netto), factsheet oktober 2026: jaarlijkse schommeling (standaardafwijking) over 10 jaar 13,44%',
                       'url': 'https://www.msci.com/documents/10199/fcd74583-d00c-45cb-69f2-ce187bd747bc'},
    'depositogarantie': {'naam': 'Garantiefonds voor financiële diensten: tegoeden op Belgische spaarrekeningen zijn beschermd tot 100.000 euro per persoon per bank',
                         'url': 'https://fondsdegarantie.belgium.be/nl'},
    'spiva-europe-2025': {'naam': 'S&P Dow Jones Indices, SPIVA Europe Year-End 2025: ook in Europa deed de grote meerderheid van de actieve aandelenfondsen het slechter dan hun index (in 2025 alleen al 82% van de pan-Europese fondsen in euro)',
                          'url': 'https://www.spglobal.com/spdji/en/spiva/article/spiva-europe-year-end-2025/'},
    'vanguard-globalbond': {'naam': 'Vanguard Global Bond Index Fund EUR Hedged, factsheet februari 2026: index Bloomberg Global Aggregate Float Adjusted and Scaled in euro (afgedekt) per jaar 2016 2,45%; 2017 1,16%; 2018 −1,14%; 2019 5,47%; 2020 4,92%; 2021 −2,61%; 2022 −14,95%; 2023 4,76%; 2024 0,92%; 2025 3,04%; risico-indicator 2 op 7',
                            'url': 'https://fund-docs.vanguard.com/Global_Bond_Index_Fund_9197_EUR_GE_SW_INT.pdf'},
    'curvo-globalagg-vol': {'naam': 'Curvo Backtest, Bloomberg Global Aggregate Float Adjusted and Scaled (EUR hedged): standaardafwijking over 7 jaar 4,99%',
                            'url': 'https://curvo.eu/backtest/nl/markt-index/bloomberg-global-aggregate-float-adjusted-and-scaled-eur-hedged'},
    'curvo-nasdaq-stats': {'naam': 'Curvo Backtest, Nasdaq-100 in euro (juli 2007 – november 2026): gemiddeld 19,3% per jaar over de laatste 10 jaar; standaardafwijking 17,83%',
                           'url': 'https://curvo.eu/backtest/en/market-index/nasdaq-100?currency=eur'},
    'schwab-bitcoin-vol': {'naam': 'Charles Schwab, Bitcoin volatility shrinks to Magnificent 7 levels (maart 2026): historische schommeling van bitcoin februari 2021 – februari 2026: 57% per jaar',
                           'url': 'https://www.schwab.com/learn/story/bitcoin-volatility-shrinks-to-magnificent-7-levels'},
    'kid-iwda': {'naam': 'iShares MSCI World UCITS ETF, essentiële-informatiedocument (april 2024): risico-indicator 4 op 7',
                 'url': 'https://www.oanda.com/eu-pt/document/608'},
    'kid-aggh': {'naam': 'iShares Core Global Aggregate Bond UCITS ETF (EUR hedged), essentiële-informatiedocument (april 2024): risico-indicator 2 op 7',
                 'url': 'https://www.oanda.com/eu-pt/document/547'},
    'kid-goud': {'naam': 'WisdomTree Physical Gold – EUR Daily Hedged, essentiële-informatiedocument: risico-indicator 4 op 7 (ook Invesco Physical Gold ETC: 4)',
                 'url': 'https://www.bm.pkobp.pl/media_files/kid_pdfs/JE00B8DFY052_202506240801.pdf'},
    'kid-nasdaq': {'naam': 'iShares NASDAQ 100 UCITS ETF (EUR hedged), essentiële-informatiedocument: risico-indicator 5 op 7',
                   'url': 'https://www.oanda.com/eu-pt/document/835'},
    'ssga-globalagg-landen': {'naam': 'State Street Global Aggregate Bond Index Fund (volgt de Bloomberg Global Aggregate), landenverdeling via finanzen.net: VS 40,74%, China 10,56%, Japan 8,04%, Frankrijk 5,07%, Duitsland 5,06%, VK 4,51%, Canada 3,56%, Italië 3,23%',
                              'url': 'https://www.finanzen.net/fonds/laender/state-street-global-aggregate-bond-index-fund-a-lu1112182420'},
    'nasdaq-ndx-gewichten': {'naam': 'Nasdaq, gewichten van de Nasdaq-100 (2 november 2026): o.a. Shopify (Canada) 0,86%, ASML (Nederland) 0,65%, Arm (VK) 0,39%, Coca-Cola Europacific (VK) 0,23%, PDD (China) 0,25%',
                             'url': 'https://www.nasdaq.com/docs/global-indexes/NDX'},
    'morningstar-berenmarkt': {'naam': 'Morningstar, verschil tussen een bear market en een correctie: een berenmarkt is meestal een daling van minstens 20% vanaf de meest recente top, een correctie tussen 10% en 20%',
                               'url': 'https://global.morningstar.com/nl/markten/wat-is-het-verschil-tussen-een-bear-market-en-een-correctie'},
    'ubs-yearbook-2026': {'naam': 'UBS Global Investment Returns Yearbook 2026, publieke samenvatting: de goudprijs in dollar steeg 1900–2025 na inflatie 5,2 keer, 1,3% per jaar (tegenover aandelen wereldwijd ongeveer 5% per jaar na inflatie)',
                          'url': 'https://www.ubs.com/content/dam/assets/wm/static/cio/documents/giry2026-summary-public.pdf'},
    'msci-maandstanden': {'naam': 'MSCI World Index (EUR, netto), officiële eindstanden per maand, december 2000 – november 2026 (en dagstanden juni 2019 – juni 2021), opgehaald bij MSCI End of Day Index Data door de koersjob van de app (tools/data/msci_world_eur_netr_maand.json); de jaarrendementen komen exact overeen met de factsheets (bv. 2008 −37,64%, 2022 −12,78%)',
                          'url': 'https://www.msci.com/end-of-day-data-search'},
    'bitcoin-2015': {'naam': 'CoinMarketCap, historische momentopname 1 januari 2015: bitcoin $ 314,25',
                     'url': 'https://coinmarketcap.com/historical/20150101/'},
    'ecb-spaarrente': {'naam': 'ECB Data Portal, MFI-rentestatistiek (MIR), reeks MIR.M.BE.B.L23.A.R.A.2250.EUR.N: gemiddelde rente op spaardeposito’s van gezinnen in België, per maand sinds 2003 (bv. december 2008 2,16%, december 2019 0,10%, december 2025 0,71%); volgens de NBB vóór juli 2016 alleen de basisrente, daarna met getrouwheids- en groeipremie. Opgehaald door de koersjob van de app.',
                       'url': 'https://data.ecb.europa.eu/data/datasets/MIR/MIR.M.BE.B.L23.A.R.A.2250.EUR.N'},
    'ecb-eurusd': {'naam': 'ECB Data Portal, wisselkoers euro-dollar, reeks EXR.M.USD.EUR.SP00.E (einde maand), december 2004 – nu, opgehaald door de koersjob van de app (bv. eind 2015 1,0887; eind 2025 1,1750)',
                   'url': 'https://data.ecb.europa.eu/data/datasets/EXR/EXR.M.USD.EUR.SP00.E'},
    'nasdaq-jaren-usd': {'naam': 'Upmyinterest, totaalrendement van de Nasdaq-100 per jaar (met dividenden, in dollar), 2006–2025 (bv. 2008 −41,73%, 2009 +54,68%, 2022 −32,54%); gecontroleerd met iShares (2016–2025, verschil hooguit ± 1 procentpunt) en Nasdaq (2007–2009)',
                         'url': 'https://www.upmyinterest.com/nasdaq100/'},
    'obligaties-20j': {'naam': 'Lazy Portfolio ETF, waarde op het einde van elk jaar van iShares Core Global Aggregate Bond EUR Hedged (EUNA) met teruggerekende historiek, dividenden herbelegd, 2005–2025 (gecontroleerd met de Vanguard-jaarcijfers 2016–2025: verschil meestal kleiner dan 1 procentpunt)',
                       'url': 'https://www.lazyportfolioetf.com/allocation/all-country-world-bonds-tocurrency-eur-hedged-dividend-yield/'},
    'bitcoin-2017': {'naam': 'CoinMarketCap, historische momentopnames 1 januari 2017 (bitcoin $ 998,33) en 1 januari 2018 ($ 13.657,23)',
                     'url': 'https://coinmarketcap.com/historical/20180101/'},
    'rekenvoorbeeld': {'naam': 'Rekenvoorbeeld in de app zelf (geen externe bron nodig)', 'url': ''},
    'invesco-qqq': {'naam': 'Invesco QQQ, factsheet (31 december 2024): Nasdaq-100 Index (XNDX), totaalrendement in dollar per jaar 2015 9,75%; 2016 7,27%; 2017 32,99%; 2018 0,04%; 2019 39,46%; 2020 48,88%; 2021 27,51%; 2022 −32,38%; 2023 55,13%; 2024 25,88%. Invesco QQQ in 2025: +20,77% (Invesco, kwartaalrapport Q4 2025), fondskost 0,18%',
                    'url': 'https://tiscoasset.com/wp-content/uploads/Invesco_QQQ_Trus.pdf'},
    'sec-qqq': {'naam': 'Invesco QQQ Trust, prospectus bij de SEC (2024), tabel met de Nasdaq-100 per jaar (bron Nasdaq): koersverandering en dividendrendement op het einde van het jaar, bv. 2008 −41,89% en 0,93%; 2009 +53,54% en 0,65%',
                'url': 'https://www.sec.gov/Archives/edgar/data/1067839/000119312524187704/d733468d497.htm'},
    'northern-trust-2019': {'naam': 'Northern Trust, Concentrated Stock (juli 2019): 6.076 Amerikaanse aandelen, 1999–2018: middelste aandeel schommelde 46,1% per jaar, de Russell 3000-index 14,8%',
                            'url': 'https://northerntrust.com/content/dam/northerntrust/pws/nt/documents/wealth-management/concentrated-stock.pdf'},
    'priips-klassen': {'naam': 'Europese PRIIPs-regels (gedelegeerde verordening 2017/653, bijlage II): marktrisicoklasse 5 bij 20 tot 30% schommeling per jaar, klasse 6 bij 30 tot 80%, klasse 7 vanaf 80%',
                       'url': 'https://eur-lex.europa.eu/eli/reg_del/2017/653/oj'},
    'fsma-priips': {'naam': 'FSMA, mededeling FSMA_2021_13 (juni 2021): gewone aandelen zijn geen PRIIP en hebben dus geen essentiële-informatiedocument',
                    'url': 'https://www.fsma.be/sites/default/files/media/files/2021-06/fsma_2021_13_nl.pdf'},
}

def maand50(pct, jaren):
    """Elke maand € 50 erbij, rendement per maand zo dat het per jaar pct is (zoals in de grafiek van level 2)."""
    m, v = (1 + pct) ** (1 / 12) - 1, 0.0
    for _ in range(12 * jaren): v = v * (1 + m) + 50
    return v




def goud_sim(van, goud):
    """Herberekent de goudsimulatie van level 11 met de jaarcijfers uit app/js/koersen.js (zoals simulaties.js)."""
    import json, os
    tekst = open(os.path.join(os.path.dirname(__file__), '..', 'app', 'js', 'koersen.js'), encoding='utf-8').read()
    j = json.loads(tekst[tekst.index('{'):tekst.rindex('}') + 1])['jaarEUR']
    v = 1000
    for jaar in range(van, 2027):
        v *= (1 - goud / 100) * (1 + j['wereld'][str(jaar)] / 100) + goud / 100 * (1 + j['goud'][str(jaar)] / 100)
    return v



def _sam_kost(keer):
    v, c = 1000.0, 0.0
    for _ in range(10):
        v *= 1.07
        for _ in range(2 * keer):
            tax = v * 0.0035; v -= 2 + tax; c += 2 + tax
    return c / 10


def _sam(keer=10):
    """Snelle Sam (level 15): elk jaar +7%, dan 2 x keer transacties met € 2 kost en 0,35% beurstaks."""
    v, broker, overheid = 1000.0, 0, 0.0
    for _ in range(10):
        v *= 1.07
        for _ in range(2 * keer):
            taks = 0.0035 * v
            v -= 2 + taks
            broker += 2
            overheid += taks
    return v, broker, overheid



def _msci():
    """Echte maandstanden MSCI World in euro (netto), zoals de koersjob ze ophaalde: lijst van (datum, stand)."""
    import json, os
    pad = os.path.join(os.path.dirname(__file__), 'data', 'msci_world_eur_netr_maand.json')
    return [(p['datum'], p['stand']) for p in json.load(open(pad, encoding='utf-8'))['reeks']]


def msci_jaar(jaar):
    """Jaarrendement in % van MSCI World in euro (netto), uit de maandstanden."""
    eind = {d[:4]: v for d, v in _msci()}
    return (eind[str(jaar)] / eind[str(jaar - 1)] - 1) * 100


def msci_crisis(van, tot, na):
    """Top tussen van en tot, laagste punt daarna tot 'na', en de maand waarin de top weer gehaald werd."""
    r = _msci()
    top = max((x for x in r if van <= x[0] <= tot), key=lambda x: x[1])
    dal = min((x for x in r if top[0] <= x[0] <= na), key=lambda x: x[1])
    herstel = next(x for x in r if x[0] > dal[0] and x[1] >= top[1])
    return top, dal, herstel


def _wereldsim():
    """De maandreeks zoals de app ze gebruikt (koersen.js), voor de simulaties van level 5 en 14."""
    import json, os
    t = open(os.path.join(os.path.dirname(__file__), '..', 'app', 'js', 'koersen.js'), encoding='utf-8').read()
    return json.loads(t[t.index('{'):t.rindex('}') + 1])['wereldMaand']['waarden']


def _spaar(i):
    """Spaarrente (% per jaar) in de maand met index i van de wereldreeks (index 0 = januari 2001)."""
    import json, os
    t = open(os.path.join(os.path.dirname(__file__), '..', 'app', 'js', 'koersen.js'), encoding='utf-8').read()
    S = json.loads(t[t.index('{'):t.rindex('}') + 1])['spaarrente']; sj, sm = map(int, S['start'].split('-'))
    return S['waarden'][(2001 + i // 12 - sj) * 12 + (i % 12 + 1) - sm]


def meteen_of_gespreid():
    """Level 14: alles meteen tegenover in 3 maanden gespreid, vergeleken na een jaar, voor elke startmaand sinds eind 2000.
    Geeft (hoe vaak meteen won in %, 10de percentiel, 90ste percentiel van het verschil in %)."""
    P = [p for _, p in _msci()]; d = []
    for t in range(len(P) - 12):
        meteen = P[t + 12] / P[t]; gespreid = (P[t + 12] / P[t] + P[t + 12] / P[t + 1] + P[t + 12] / P[t + 2]) / 3
        d.append((meteen / gespreid - 1) * 100)
    d.sort(); n = len(d)
    return sum(x > 0 for x in d) / n * 100, d[int(0.1 * (n - 1))], d[int(0.9 * (n - 1))]


def records_wereld(jaren=5):
    """Level 14: (aantal maanden op een record, aantal maanden, % hoger na 'jaren' bij instap op een record, % hoger bij alle maanden)."""
    P = [p for _, p in _msci()]; top = 0; rec = []
    for i, p in enumerate(P):
        if p >= top: top = p; rec.append(i)
    H = jaren * 12; n = len(P)
    r = [P[i + H] > P[i] for i in rec if i + H < n]; a = [P[i + H] > P[i] for i in range(n - H)]
    return len(rec), n, sum(r) / len(r) * 100, sum(a) / len(a) * 100


def strategie_beste_maandelijks():
    """Level 14: in hoeveel van de 4 periodes eindigt 'elke maand beleggen' het hoogst?"""
    W = _wereldsim(); mi = lambda j, m: (j - 2001) * 12 + (m - 1); n = 0
    for j0 in (2006, 2010, 2015, 2021):
        a, b = mi(j0, 1), mi(j0 + 4, 12); s1 = s2 = c2 = s3 = c3 = 0; top = W[a]; gestart = False
        for i in range(a, b + 1):
            f = 1 + _spaar(i) / 1200
            s1 += 50 / W[i]; c2 = c2 * f + 50; c3 = c3 * f + 50
            if (i - a) % 12 == 11: s2 += c2 / W[i]; c2 = 0
            top = max(top, W[i])
            if W[i] <= top * 0.8: gestart = True
            if gestart: s3 += c3 / W[i]; c3 = 0
        e = W[b]
        if s1 * e >= max(s2 * e + c2, s3 * e + c3): n += 1
    return n


def blijven_wint():
    """Level 5: in hoeveel van de 9 keuzes (3 dalingen x terug na 3, 12 of 24 maanden) haalt blijven meer op?"""
    W = _wereldsim(); mi = lambda j, m: (j - 2001) * 12 + (m - 1)
    van, tot = mi(2006, 1), mi(2025, 12); blijf = W[tot] / W[van]; n = 0
    for p in (mi(2009, 2), mi(2020, 3), mi(2022, 9)):
        for k in (3, 12, 24):
            t = min(tot, p + k)
            if blijf > W[p] / W[van] / W[t] * W[tot]: n += 1
    return n

GETALLEN = [
    # ---------------- Level 1 ----------------
    dict(level=1, tekst='Europese Centrale Bank op ongeveer 2 procent inflatie per jaar', soort='bron', bron='ecb-strategie',
         status='ok'),
    dict(level=1, tekst='In 2022 stegen de prijzen met bijna 10 procent, het hoogste sinds de jaren zeventig', soort='bron', bron='nbb-2022',
         berekening='Gemiddelde inflatie 2022 volgens de NBB: 9,6% → ‘bijna 10 procent’.', status='ok'),
    dict(level=1, tekst='kostte eind 2025 ongeveer 37 euro', soort='berekening', bron=['statbel-cpi-2021-01', 'statbel-cpi-2025-12'],
         berekening='30 euro × 136,29 / 109,97 (index december 2025 / index januari 2021) = 37,18 euro → ongeveer 37 euro',
         reken=lambda: 30 * 136.29 / 109.97, verwacht=37, afronding=1, status='ok'),
    dict(level=1, tekst='bijna een kwart duurder', soort='berekening', bron=['statbel-cpi-2021-01', 'statbel-cpi-2025-12'],
         berekening='136,29 / 109,97 − 1 = 0,239 → 23,9% duurder, dus bijna een kwart (25%)',
         reken=lambda: (136.29 / 109.97 - 1) * 100, verwacht=24, afronding=1, status='ok'),
    dict(level=1, tekst='Precies gerekend deel je 1,02 door 1,03: dat geeft min 0,97 procent', soort='berekening', bron='rekenvoorbeeld',
         berekening='1,02 / 1,03 − 1 = −0,0097 → −0,97%', reken=lambda: (1.02 / 1.03 - 1) * 100, verwacht=-0.97, afronding=0.01, status='ok'),
    dict(level=1, tekst='nog ongeveer voor 82 euro kopen', soort='berekening', bron='rekenvoorbeeld',
         berekening='100 euro / 1,02¹⁰ = 100 / 1,219 = 82,03 euro → ongeveer 82 euro',
         reken=lambda: 100 / 1.02 ** 10, verwacht=82, afronding=1, status='ok'),
    dict(level=1, tekst='300 euro voor een fiets in juni, dus ik leg elke maand 50 euro opzij', soort='berekening', bron='rekenvoorbeeld',
         berekening='Januari tot en met juni = 6 maanden × 50 euro = 300 euro', reken=lambda: 6 * 50, verwacht=300, afronding=1, status='ok'),
    dict(level=1, tekst='€750 voor een nieuwe gsm over 10 maanden: €75 per maand', soort='berekening', bron='rekenvoorbeeld',
         berekening='750 euro / 10 maanden = 75 euro per maand', reken=lambda: 750 / 10, verwacht=75, afronding=1, status='ok'),
    dict(level=1, tekst='Je hebt nu €101, maar wat vorig jaar €100 kostte, kost nu €103', soort='berekening', bron='rekenvoorbeeld',
         berekening='100 × 1,01 = 101 euro spaargeld; 100 × 1,03 = 103 euro prijs', reken=lambda: 100 * 1.01, verwacht=101, afronding=1, status='ok'),
    dict(level=1, tekst='Je spaarrente is 2,5%, de inflatie 3%', soort='berekening', bron='rekenvoorbeeld',
         berekening='Juiste antwoord ‘ongeveer −0,5%’: 1,025 / 1,03 − 1 = −0,49%', reken=lambda: (1.025 / 1.03 - 1) * 100, verwacht=-0.5, afronding=0.1, status='ok'),
    dict(level=1, tekst='Je spaarrente is 3% en de prijzen stijgen 2%', soort='berekening', bron='rekenvoorbeeld',
         berekening='Juiste antwoord ‘iets meer kopen’: 1,03 / 1,02 − 1 = +0,98% koopkracht', reken=lambda: (1.03 / 1.02 - 1) * 100, verwacht=1, afronding=1, status='ok'),
    dict(level=1, tekst='Sinds 1900 bleef spaargeld in België gemiddeld net onder de inflatie', soort='bron', bron='cs-yearbook-2017',
         status='ok'),
    dict(level=1, tekst='Wereldwijd bracht het ongeveer een half procent per jaar boven de inflatie op', soort='bron', bron='ubs-yearbook-2025',
         berekening='Wereldwijd sinds 1900: 0,5% per jaar boven de inflatie (stond eerst als ‘ongeveer 1%’, verbeterd op 26 december 2026).', status='ok'),
    dict(level=1, tekst='op 6 maanden kunnen ze 20% of meer dalen', soort='bron', bron='msci-q1-2020',
         berekening='Voorbeeld: wereldwijde aandelen −21,3% in drie maanden (eerste kwartaal 2020).', status='ok'),
    # ---------------- Level 2 ----------------
    dict(level=2, tekst='Na een jaar heb je 7 euro winst', soort='berekening', bron='rekenvoorbeeld',
         berekening='100 euro × 7% = 7 euro', reken=lambda: 100 * 0.07, verwacht=7, afronding=1, status='ok'),
    dict(level=2, tekst='Het tweede jaar krijg je 7 procent op 107 euro', soort='berekening', bron='rekenvoorbeeld',
         berekening='100 + 7 = 107 euro', reken=lambda: 100 * 1.07, verwacht=107, afronding=1, status='ok'),
    dict(level=2, tekst='Na 10 jaar is je winst per jaar al bijna het dubbele van in het begin', soort='berekening', bron='rekenvoorbeeld',
         berekening='Winst in jaar 10 = 100 × 1,07⁹ × 7% = 12,87 euro; 12,87 / 7 = 1,84 keer zoveel → bijna het dubbele',
         reken=lambda: 1.07 ** 9, verwacht=1.8, afronding=0.1, status='ok'),
    dict(level=2, tekst='100 euro aan 7 procent wordt dan na 30 jaar 310 euro', soort='berekening', bron='rekenvoorbeeld',
         berekening='Zonder rente op rente: 100 + 30 × 7 = 310 euro', reken=lambda: 100 + 30 * 7, verwacht=310, afronding=1, status='ok'),
    dict(level=2, tekst='Met rente op rente wordt het 761 euro', soort='berekening', bron='rekenvoorbeeld',
         berekening='100 × 1,07³⁰ = 761,23 euro', reken=lambda: 100 * 1.07 ** 30, verwacht=761, afronding=1, status='ok'),
    dict(level=2, tekst='Op hun vijfenzestigste heeft Ben ongeveer 760 euro', soort='berekening', bron='rekenvoorbeeld',
         berekening='Ben: 30 jaar (35 → 65): 100 × 1,07³⁰ = 761 euro → ongeveer 760', reken=lambda: 100 * 1.07 ** 30, verwacht=760, afronding=10, status='ok'),
    dict(level=2, tekst='Anna heeft er bijna 3.000', soort='berekening', bron='rekenvoorbeeld',
         berekening='Anna: 50 jaar (15 → 65): 100 × 1,07⁵⁰ = 2.945,70 euro → ± 2.950, bijna 3.000', reken=lambda: 100 * 1.07 ** 50, verwacht=2950, afronding=100, status='ok'),
    dict(level=2, tekst='Anna heeft ongeveer €2.950, Ben ongeveer €760', soort='berekening', bron='rekenvoorbeeld',
         berekening='100 × 1,07⁵⁰ = 2.946 euro; 100 × 1,07³⁰ = 761 euro', reken=lambda: 100 * 1.07 ** 50, verwacht=2950, afronding=100, status='ok'),
    dict(level=2, tekst='Ongeveer €2.000 meer', soort='berekening', bron='rekenvoorbeeld',
         berekening='Juiste antwoord: 2.946 − 761 = 2.185 euro meer. De antwoorden verschillen telkens een factor 10 (20, 200, 2.000), dus ‘ongeveer 2.000’ is het juiste.',
         reken=lambda: 100 * 1.07 ** 50 - 100 * 1.07 ** 30, verwacht=2000, afronding=1000, status='ok'),
    dict(level=2, tekst='In de eerste 10 jaar komt er ongeveer €97 bij', soort='berekening', bron='rekenvoorbeeld',
         berekening='100 × 1,07¹⁰ − 100 = 96,72 euro', reken=lambda: 100 * 1.07 ** 10 - 100, verwacht=97, afronding=1, status='ok'),
    dict(level=2, tekst='in de laatste 10 jaar ongeveer €374', soort='berekening', bron='rekenvoorbeeld',
         berekening='100 × 1,07³⁰ − 100 × 1,07²⁰ = 761,23 − 386,97 = 374,26 euro', reken=lambda: 100 * 1.07 ** 30 - 100 * 1.07 ** 20, verwacht=374, afronding=1, status='ok'),
    dict(level=2, tekst='Na ongeveer 10 jaar is het verdubbeld tot €200', soort='berekening', bron='rekenvoorbeeld',
         berekening='100 × 1,07¹⁰ = 196,72 euro → ongeveer 200', reken=lambda: 100 * 1.07 ** 10, verwacht=200, afronding=10, status='ok'),
    dict(level=2, tekst='verdubbelt opnieuw tot ongeveer €400', soort='berekening', bron='rekenvoorbeeld',
         berekening='100 × 1,07²⁰ = 386,97 euro → ongeveer 400', reken=lambda: 100 * 1.07 ** 20, verwacht=400, afronding=100, status='ok'),
    dict(level=2, tekst='Na 40 jaar heb je zelf 24.000 euro ingelegd', soort='berekening', bron='rekenvoorbeeld',
         berekening='50 euro × 12 maanden × 40 jaar = 24.000 euro', reken=lambda: 50 * 12 * 40, verwacht=24000, afronding=1, status='ok'),
    dict(level=2, tekst='Op een spaarrekening wordt dat ongeveer 29.000 euro', soort='berekening', bron='rekenvoorbeeld',
         berekening='Elke maand 50 euro, 1% per jaar (0,083% per maand), 480 maanden: 29.466 euro → ongeveer 29.000 (stond eerst als 30.000, verbeterd op 26 december 2026)',
         reken=lambda: maand50(0.01, 40), verwacht=29000, afronding=1000, status='ok'),
    dict(level=2, tekst='ongeveer 46.000 euro', soort='berekening', bron='rekenvoorbeeld',
         berekening='Elke maand 50 euro, 3% per jaar, 40 jaar: 45.859 euro → ongeveer 46.000', reken=lambda: maand50(0.03, 40), verwacht=46000, afronding=1000, status='ok'),
    dict(level=2, tekst='En in aandelen ongeveer 124.000 euro', soort='berekening', bron='rekenvoorbeeld',
         berekening='Elke maand 50 euro, 7% per jaar, 40 jaar: 123.577 euro → ongeveer 124.000', reken=lambda: maand50(0.07, 40), verwacht=124000, afronding=1000, status='ok'),
    dict(level=2, tekst='spaarrekening ± € 13.000', soort='berekening', bron='rekenvoorbeeld',
         berekening='Grafiek, 20 jaar elke maand 50 euro (12.000 ingelegd) aan 1% per jaar', reken=lambda: maand50(0.01, 20), verwacht=13000, afronding=1000, status='ok'),
    dict(level=2, tekst='obligaties ± € 16.000', soort='berekening', bron='rekenvoorbeeld',
         berekening='Grafiek, 20 jaar elke maand 50 euro (12.000 ingelegd) aan 3% per jaar', reken=lambda: maand50(0.03, 20), verwacht=16000, afronding=1000, status='ok'),
    dict(level=2, tekst='aandelen ± € 25.000', soort='berekening', bron='rekenvoorbeeld',
         berekening='Grafiek, 20 jaar elke maand 50 euro (12.000 ingelegd) aan 7% per jaar', reken=lambda: maand50(0.07, 20), verwacht=25000, afronding=1000, status='ok'),
    dict(level=2, tekst='spaarrekening ± € 21.000', soort='berekening', bron='rekenvoorbeeld',
         berekening='Grafiek, 30 jaar elke maand 50 euro (18.000 ingelegd) aan 1% per jaar', reken=lambda: maand50(0.01, 30), verwacht=21000, afronding=1000, status='ok'),
    dict(level=2, tekst='obligaties ± € 29.000', soort='berekening', bron='rekenvoorbeeld',
         berekening='Grafiek, 30 jaar elke maand 50 euro (18.000 ingelegd) aan 3% per jaar', reken=lambda: maand50(0.03, 30), verwacht=29000, afronding=1000, status='ok'),
    dict(level=2, tekst='aandelen ± € 58.000', soort='berekening', bron='rekenvoorbeeld',
         berekening='Grafiek, 30 jaar elke maand 50 euro (18.000 ingelegd) aan 7% per jaar', reken=lambda: maand50(0.07, 30), verwacht=58000, afronding=1000, status='ok'),
    dict(level=2, tekst='spaarrekening ± € 29.000', soort='berekening', bron='rekenvoorbeeld',
         berekening='Grafiek, 40 jaar elke maand 50 euro (24.000 ingelegd) aan 1% per jaar', reken=lambda: maand50(0.01, 40), verwacht=29000, afronding=1000, status='ok'),
    dict(level=2, tekst='obligaties ± € 46.000', soort='berekening', bron='rekenvoorbeeld',
         berekening='Grafiek, 40 jaar elke maand 50 euro (24.000 ingelegd) aan 3% per jaar', reken=lambda: maand50(0.03, 40), verwacht=46000, afronding=1000, status='ok'),
    dict(level=2, tekst='aandelen ± € 124.000', soort='berekening', bron='rekenvoorbeeld',
         berekening='Grafiek, 40 jaar elke maand 50 euro (24.000 ingelegd) aan 7% per jaar', reken=lambda: maand50(0.07, 40), verwacht=124000, afronding=1000, status='ok'),

    # ---------------- Level 3 ----------------
    dict(level=3, tekst='ze verdeelt haar frituur in honderd stukjes van 1.000 euro en verkoopt er veertig', soort='berekening', bron='rekenvoorbeeld',
         berekening='40 stukjes × 1.000 euro = 40.000 euro, precies wat ze nodig heeft', reken=lambda: 40 * 1000, verwacht=40000, afronding=1, status='ok'),
    dict(level=3, tekst='Koop jij één stukje, dan ben je voor 1 procent eigenaar van de frituur', soort='berekening', bron='rekenvoorbeeld',
         berekening='1 stukje van 100 = 1/100 = 1%', reken=lambda: 1 / 100 * 100, verwacht=1, afronding=0.01, status='ok'),
    dict(level=3, tekst='8 stukken van € 2', soort='berekening', bron='rekenvoorbeeld',
         berekening='Pizza van 16 euro / 8 stukken = 2 euro per stuk', reken=lambda: 16 / 8, verwacht=2, afronding=0.01, status='ok'),
    dict(level=3, tekst='80 stukjes van € 0,20', soort='berekening', bron='rekenvoorbeeld',
         berekening='16 euro / 80 stukjes = 0,20 euro per stukje', reken=lambda: 16 / 80, verwacht=0.2, afronding=0.01, status='ok'),
    dict(level=3, tekst='Voor € 2 krijg je 1 groot stuk of 10 kleine stukjes', soort='berekening', bron='rekenvoorbeeld',
         berekening='2 euro / 0,20 euro = 10 kleine stukjes; 10/80 = 1/8 van de pizza, evenveel als 1 groot stuk', reken=lambda: 2 / 0.2, verwacht=10, afronding=0.01, status='ok'),
    dict(level=3, tekst='dan zakt de koers ongeveer naar 98 euro', soort='berekening', bron='rekenvoorbeeld',
         berekening='100 euro − 2 euro dividend = 98 euro (ongeveer, want de koers beweegt ook om andere redenen)', reken=lambda: 100 - 2, verwacht=98, afronding=1, status='ok'),
    dict(level=3, tekst='In beide gevallen heb je samen € 100', soort='berekening', bron='rekenvoorbeeld',
         berekening='98 euro aandeel + 2 euro op je rekening = 100 euro', reken=lambda: 98 + 2, verwacht=100, afronding=1, status='ok'),
    dict(level=3, tekst='Met €400 koop je 40 aandelen van A of 1 aandeel van B', soort='berekening', bron='rekenvoorbeeld',
         berekening='400 / 10 = 40 aandelen; 400 / 400 = 1 aandeel', reken=lambda: 400 / 10, verwacht=40, afronding=1, status='ok'),
    dict(level=3, tekst='je verliest hooguit je € 1.000', soort='bron', bron='rekenvoorbeeld',
         berekening='Een aandeelhouder verliest nooit meer dan wat hij inlegde: de koers kan niet onder 0 euro.', status='ok'),
    dict(level=3, bestand='js/simulaties.js', tekst='st.dividend += 80', toon='De getallen in de frituur-simulatie', soort='bron', bron='rekenvoorbeeld',
         berekening='Frituur (voorbeeldverhaal): aandeel van 1.000 euro; dividend 80 euro (8%), of investeren: +8%; hamburgerzaak: −12%; voorzichtig: 2 × +4% en 60 euro dividend; tweede frituur: kans 50% op +35% en +20%, anders bijna failliet (30 euro).',
         status='ok'),

    # ---------------- Level 4 ----------------
    dict(level='eindtest', bestand='js/bonus.js', tekst='Per belegging betaal je bij de aankoop € 2 aan de broker', toon='Bonus: € 2 per aankoop aan de broker', soort='bron', bron='rekenvoorbeeld',
         berekening='Zelfde rekenvoorbeeld als Sam in level 15: € 2 per order bij een goedkope Belgische broker.', status='ok'),
    dict(level='eindtest', bestand='js/bonus.js', tekst='0,12% voor de ETF’s en voor bitcoin, 0,35% voor goud', toon='Bonus: beurstaks 0,12% (ETF’s, bitcoin-ETN) en 0,35% (goud-ETC)', soort='bron', bron=['wikifin-tob', 'testaankoop-tob-etc'],
         berekening='Wereldaandelen (IMIE), wereldobligaties (AEGE) en Nasdaq-100 (CNDX) zijn Ierse kapitalisatie-ETF’s: 0,12%. Goud (SGLD) is een ETC: 0,35%. Bitcoin (BITC, CoinShares Physical Bitcoin, GB00BLD4ZL17) is volgens Test Aankoop een ETN: 0,12%.',
         status='ok'),
    dict(level=4, tekst='Beurstaks 0,12%', soort='bron', bron='wikifin-tob',
         berekening='Een wereldaandelen-ETF zoals IMIE is een Ierse kapitalisatie-ETF: beurstaks 0,12%.', status='ok'),
    dict(level=4, tekst='Dus koop je aan €11,02, zelfs al wilde je tot €11,05 betalen', soort='bron', bron='rekenvoorbeeld',
         berekening='Marktorder: je koopt aan de laagste vraagprijs van een verkoper (11,02 < 11,03 < 11,05).', status='ok'),
    dict(level=4, bestand='js/simulaties.js', tekst="['45 × € 11,02', '€ 495,90']", toon='45 × € 11,02 = € 495,90 (bon in de broker)', soort='berekening', bron='rekenvoorbeeld',
         berekening='Broker: 45 stuks × 11,02 euro = 495,90 euro', reken=lambda: 45 * 11.02, verwacht=495.90, afronding=0.01, status='ok'),
    dict(level=4, bestand='js/simulaties.js', tekst="['Beurstaks (0,12%)', '€ 0,60']", toon='Beurstaks (0,12%) € 0,60 (bon in de broker)', soort='berekening', bron='wikifin-tob',
         berekening='Broker: 0,12% × 495,90 euro = 0,595 euro → 0,60 euro', reken=lambda: 0.0012 * 495.90, verwacht=0.60, afronding=0.01, status='ok'),
    dict(level=4, bestand='js/simulaties.js', tekst="['Kost broker', '€ 1,00']", toon='Kost broker € 1,00 (bon in de broker)', soort='bron', bron='rekenvoorbeeld',
         berekening='Broker: voorbeeldkost van 1 euro per order (sommige brokers vragen zoveel, andere meer).', status='ok'),

    # ---------------- Level 5 ----------------
    dict(level=5, tekst='Het verlies van € 200 staat vast', soort='berekening', bron='rekenvoorbeeld',
         berekening='1.000 − 800 = 200 euro verlies, pas definitief als je verkoopt', reken=lambda: 1000 - 800, verwacht=200, afronding=1, status='ok'),
    dict(level=5, tekst='daalde de wereldbeurs in één jaar met ongeveer 38 procent, in euro', soort='berekening', bron=['msci-maandstanden', 'msci-world-eur'], status='ok',
         berekening='MSCI World in euro, met dividenden (netto), 2008: −37,64% → ongeveer 38 procent. Met bruto dividenden is het −37,24%; de app gebruikt overal de netto cijfers (stond eerst als ‘ongeveer 40 procent’, het cijfer in dollar; verbeterd op 26 december 2026).',
         reken=lambda: -msci_jaar(2008), verwacht=38, afronding=1),
    dict(level=5, tekst='Van de top in mei 2007 tot februari 2009: ongeveer de helft lager', soort='berekening', bron='msci-maandstanden', status='ok',
         berekening='Hoogste maandstand: eind mei 2007 (139,29); laagste: eind februari 2009 (71,02): 71,02 / 139,29 − 1 = −49% → ongeveer de helft (met de echte maandstanden bevestigd op 26 december 2026).',
         reken=lambda: (lambda t, d, h: (1 - d[1] / t[1]) * 100 if (t[0][:6], d[0][:6]) == ('200705', '200902') else 0)(*msci_crisis('20060101', '20081231', '20101231')), verwacht=49, afronding=1),
    dict(level=5, tekst='Pas in februari 2013, bijna 6 jaar na de top, stond de koers terug op het oude niveau', soort='berekening', bron='msci-maandstanden', status='ok',
         berekening='Eerste maandstand boven die van mei 2007: eind februari 2013 (140,96). Van mei 2007 tot februari 2013 = 5 jaar en 9 maanden → bijna 6 jaar.',
         reken=lambda: (lambda t, d, h: 2013 if h[0][:6] == '201302' else 0)(*msci_crisis('20060101', '20081231', '20101231')), verwacht=2013, afronding=1),
    dict(level=5, tekst='Pas in 2013, bijna zes jaar na de top van 2007', soort='bron', bron='msci-maandstanden', status='ok', berekening='Top eind mei 2007, terug op dat niveau eind februari 2013.'),
    dict(level=5, tekst='Halfweg 2023, anderhalf jaar na de top van eind 2021, stond de koers terug op het oude niveau', soort='berekening', bron='msci-maandstanden', status='ok',
         berekening='Top eind december 2021 (439,25); eerste maandstand daarboven: eind juli 2023 → 19 maanden, ongeveer anderhalf jaar.',
         reken=lambda: (lambda t, d, h: 19 if (t[0][:6], h[0][:6]) == ('202112', '202307') else 0)(*msci_crisis('20211101', '20220131', '20221231')), verwacht=19, afronding=1),
    dict(level=5, tekst='De grafiek toont de stand op het einde van elke maand, daarom zie je hier een kleinere daling', soort='berekening', bron=['msci-maandstanden', 'msci-acwi-dd-2020'], status='ok',
         berekening='Op dagbasis −33% (19 februari tot 23 maart 2020); in de maandstanden van eind januari tot eind maart 2020: −19,8%. Terug boven de top eind november 2020 → binnen het jaar.',
         reken=lambda: (lambda t, d, h: (1 - d[1] / t[1]) * 100)(*msci_crisis('20190101', '20200229', '20201231')), verwacht=20, afronding=1),
    dict(level=5, tekst='Bij deze twintig jaar haalde blijven meestal meer op dan verkopen en later terugkopen', soort='berekening', bron='msci-maandstanden', status='ok',
         berekening='Simulatie met de echte maandstanden 2006–2025: wie altijd bleef, had € 5.073. Bij elk van de 9 keuzes (verkopen in februari 2009, maart 2020 of september 2022 en terugkopen na 3, 12 of 24 maanden) eindigde je lager, tussen € 2.939 en € 5.035.',
         reken=lambda: blijven_wint(), verwacht=9, afronding=1),
    dict(level=5, tekst='In 2020, bij corona, ging het in een paar weken ongeveer een derde omlaag', soort='bron', bron='msci-acwi-dd-2020', status='ok',
         berekening='Wereldaandelen in euro van 19 februari tot 23 maart 2020: −33,43% → ongeveer een derde.'),
    dict(level=5, tekst='In 2022, toen de prijzen en de rente snel stegen, daalde de koers ongeveer 13 procent', soort='bron', bron='msci-world-eur',
         berekening='MSCI World in euro 2022: −12,78% → ongeveer 13%', status='ok'),
    dict(level=5, tekst='Over het hele jaar ongeveer 13% lager', soort='bron', bron='msci-world-eur', berekening='MSCI World in euro 2022: −12,78%', status='ok'),
    dict(level=5, tekst='kon eindigen tussen min 39 en plus 47 procent', soort='bron', bron='jpm-gtm-2022', status='ok'),
    dict(level=5, tekst='haalde in de slechtste periode nog ongeveer 6 procent per jaar', soort='bron', bron='jpm-gtm-2022', status='ok'),
    dict(level=5, tekst='in Japan duurde het 34 jaar voor de beurs terug op haar top stond', soort='bron', bron='nikkei-2024', status='ok'),
    dict(level=5, tekst='groeiden aandelen wereldwijd sinds 1900 met ongeveer 5 procent per jaar bovenop de inflatie', soort='bron', bron='ubs-yearbook-2025',
         berekening='Wereldwijd sinds 1900: 5,2% per jaar boven de inflatie → ongeveer 5 procent', status='ok'),
    dict(level=5, tekst='zakt iets 50 procent, van 1.000 naar 500 euro, dan moet het daarna verdubbelen, plus 100 procent', soort='berekening', bron='rekenvoorbeeld',
         berekening='1.000 × (1 − 50%) = 500; van 500 terug naar 1.000 = 1.000 / 500 − 1 = +100%', reken=lambda: (1000 / 500 - 1) * 100, verwacht=100, afronding=1, status='ok'),
    dict(level=5, tekst='Zakt de beurs minstens 20 procent onder haar top, dan spreken beleggers van een berenmarkt', soort='bron', bron='morningstar-berenmarkt', status='ok'),
    dict(level=5, tekst='"tekst": "± 57%"', toon='Staafgrafiek ‘Hoeveel schommelt het meestal per jaar?’: spaargeld ± 0%, obligaties ± 5%, aandelen ± 13%, bitcoin ± 57%', soort='bron', bron=['curvo-globalagg-vol', 'msci-world-vol', 'schwab-bitcoin-vol'], status='ok',
         berekening='Obligaties 4,99% → ± 5%; wereldaandelen 13,44% → ± 13%; bitcoin 57% → ± 57% (stond eerst als ± 15% en ± 60%, verbeterd op 26 december 2026). Spaargeld schommelt niet.'),
    # ---------- Level 6 ----------
    dict(level=6, tekst='De BEL20 is een lijst van 20 grote bedrijven op de beurs van Brussel', soort='bron', bron='euronext-bel20', status='ok'),
    dict(level=6, tekst='De Euro Stoxx 50 telt 50 grote bedrijven uit de landen met de euro', soort='bron', bron='stoxx-sx5e', status='ok'),
    dict(level=6, tekst='De S&P 500 bevat 500 grote Amerikaanse bedrijven', soort='bron', bron='spdji-sp500', status='ok'),
    dict(level=6, tekst='Die lijst telt ongeveer 8.000 grote, middelgrote en kleine bedrijven', soort='bron', bron='msci-acwi-imi', status='ok',
         berekening='MSCI ACWI IMI eind november 2026: 7.993 bedrijven → ongeveer 8.000. Het aantal verandert elke maand een beetje (in 2026 tussen ongeveer 7.990 en 8.220).'),
    dict(level=6, tekst='Een stukje van ± 8.000 bedrijven', soort='bron', bron='msci-acwi-imi', status='ok',
         berekening='Zelfde lijst: 7.993 bedrijven → ± 8.000.'),
    dict(level=6, tekst='Een onderzoek naar alle Amerikaanse beursbedrijven van 1926 tot 2016, ongeveer 26.000', soort='bron', bron='bessembinder-2018', status='ok',
         berekening='25.967 aandelen → ongeveer 26.000.'),
    dict(level=6, tekst='toonde dat ongeveer 4 op de 100 zo’n steraandeel waren', soort='berekening', bron='bessembinder-2018', status='ok',
         berekening='1.092 / 25.967 = 0,042 → 4,2%, ongeveer 4 op de 100. Bessembinder vergelijkt met Treasury bills: kortlopende staatsleningen van 1 maand, ongeveer wat spaargeld opbrengt.',
         reken=lambda: 1092 / 25967 * 100, verwacht=4, afronding=1),
    dict(level=6, tekst='meer dan de helft van alle aandelen verloor over de hele tijd dat ze op de beurs stonden zelfs geld', soort='bron', bron='bessembinder-2018', status='ok'),
    dict(level=6, tekst='Ongeveer 4 op de 100 aandelen waren steraandelen', soort='bron', bron='bessembinder-2018', status='ok',
         berekening='Raster van 100 vakjes met er 4 gekleurd: 4,2% → 4.'),
    dict(level=6, tekst='een paar steraandelen (ongeveer 4 op de 100 bedrijven)', soort='bron', bron='bessembinder-2018', status='ok'),
    dict(level=6, tekst='const doel = 1.05 + Math.random() * 0.04', bestand='js/simulaties.js', toon='De getallen in de spreidingssimulatie', soort='bron', bron='rekenvoorbeeld', status='ok',
         berekening='Spreiden: 20 bedrijven, € 200 in elk van je 5 keuzes of € 50 in elk van de 20 (5 × 200 = 20 × 50 = € 1.000). Eén uitschieter van +80% tot +120%, de rest tussen −50% en +20%; alle 20 samen gemiddeld +5% tot +9%, rond het langjarige gemiddelde van ongeveer 7% per jaar.'),
    # ---------- Level 7 ----------
    dict(level=7, tekst='23 ontwikkelde landen: in IWDA én IMIE', soort='bron', bron='msci-acwi-imi', status='ok'),
    dict(level=7, tekst='24 groeilanden: enkel in IMIE', soort='bron', bron='msci-acwi-imi', status='ok'),
    dict(level=7, tekst='23 landen · ruim 1.200 bedrijven', soort='bron', bron='msci-world-2025-12', status='ok',
         berekening='MSCI World telde in 2026 tussen 1.249 en 1.320 bedrijven → ruim 1.200 (stond eerst als ± 1.300; in november 2026 waren het er 1.249, verbeterd op 26 december 2026).'),
    dict(level=7, tekst='47 landen · ± 8.000 bedrijven', soort='berekening', bron='msci-acwi-imi', status='ok',
         berekening='23 ontwikkelde landen + 24 groeilanden = 47 landen; 7.993 bedrijven → ± 8.000.', reken=lambda: 23 + 24, verwacht=47, afronding=1),
    dict(level=7, tekst='Samen ongeveer 8.000 bedrijven', soort='bron', bron='msci-acwi-imi', status='ok'),
    dict(level=7, tekst='Ongeveer 63 euro gaat naar Amerikaanse bedrijven', soort='bron', bron='msci-acwi-imi-landen', status='ok',
         berekening='VS 62,7% van 100 euro = 62,70 euro → ongeveer 63 euro.'),
    dict(level=7, tekst='Europa krijgt samen ongeveer 14 euro', soort='berekening', bron='msci-acwi-imi-landen', status='ok',
         berekening='VK 3,1 + Frankrijk 2,0 + Zwitserland 1,9 + Duitsland 1,8 + Nederland 1,3 + Spanje 0,8 + Zweden 0,8 + Italië 0,71 + Denemarken 0,38 + België 0,27 + Finland 0,26 + Noorwegen 0,18 + Oostenrijk 0,10 + Ierland 0,08 + Portugal 0,04 + Polen 0,13 + Griekenland 0,07 + Hongarije 0,04 + Tsjechië 0,01 = 13,98% → ongeveer 14 euro (stond eerst als 15, verbeterd op 26 december 2026).',
         reken=lambda: 3.1 + 2.0 + 1.9 + 1.8 + 1.3 + 0.8 + 0.8 + 0.71 + 0.38 + 0.27 + 0.26 + 0.18 + 0.10 + 0.08 + 0.04 + 0.13 + 0.07 + 0.04 + 0.01, verwacht=14, afronding=1),
    dict(level=7, tekst='Japan krijgt ongeveer 6 euro', soort='bron', bron='msci-acwi-imi-landen', status='ok', berekening='Japan 5,6% → ongeveer 6 euro.'),
    dict(level=7, tekst='{"label": "rest", "waarde": 11}', toon='Staafgrafiek € 100 in de wereldaandelen-ETF: VS 63, Europa 14, Japan 6, Canada 3, Taiwan 3, rest 11', soort='berekening', bron='msci-acwi-imi-landen', status='ok',
         berekening='Canada 3,0 → 3; Taiwan 3,4 → 3; rest = 100 − 62,7 − 13,98 − 5,6 − 3,0 − 3,4 = 11,3 → 11 (stond eerst als Europa 15 en rest 10, verbeterd op 26 december 2026).',
         reken=lambda: 100 - 62.7 - (3.1 + 2.0 + 1.9 + 1.8 + 1.3 + 0.8 + 0.8 + 0.71 + 0.38 + 0.27 + 0.26 + 0.18 + 0.10 + 0.08 + 0.04 + 0.13 + 0.07 + 0.04 + 0.01) - 5.6 - 3.0 - 3.4, verwacht=11, afronding=1),
    dict(level=7, tekst='Eind 1989 was Japan de grootste beurs ter wereld', soort='bron', bron='japan-1989', status='ok'),
    dict(level=7, tekst='Eind 2002 stond de Japanse beurs 78% lager dan op de top van 1989', soort='berekening', bron='nikkei-historiek', status='ok',
         berekening='8.578,95 / 38.915,87 − 1 = −0,780 → 78% lager (stond eerst als ‘bijna 80%’, verbeterd op 26 december 2026).',
         reken=lambda: (1 - 8578.95 / 38915.87) * 100, verwacht=78, afronding=1),
    dict(level=7, tekst='Pas in 2024, 34 jaar later, stond ze weer even hoog als in 1989', soort='berekening', bron=['nikkei-historiek', 'nikkei-2024'], status='ok',
         berekening='Van de top op 29 december 1989 tot het nieuwe record op 22 februari 2024: 34 jaar en 2 maanden → 34 jaar. Slotstand eind 2024: 39.894,54, boven de 38.915,87 van eind 1989.',
         reken=lambda: (2024 + 2 / 12) - (1989 + 12 / 12), verwacht=34, afronding=1),
    dict(level=7, tekst='"punten": [38916, 23849', toon='Grafiek De Japanse beurs, 1989–2024: 36 jaarstanden van de Nikkei 225', soort='bron', bron='nikkei-historiek', status='ok',
         berekening='Slotstanden 1989–2024, afgerond op hele punten (bv. 38.915,87 → 38916; 8.455,35 → 8455; 39.894,54 → 39895).'),
    dict(level=7, tekst='In IWDA, met enkel ontwikkelde landen, is het ongeveer 72 procent', soort='bron', bron='msci-world-2025-12', status='ok',
         berekening='MSCI World eind 2025: VS 71,8% → ongeveer 72% (stond eerst als 70, verbeterd op 26 december 2026).'),
    dict(level=7, tekst='In IMIE is het iets minder, ongeveer 63 procent', soort='bron', bron='msci-acwi-imi-landen', status='ok'),
    dict(level=7, tekst='Eind 2025 was ongeveer 72% van de wereldaandelen-ETF IWDA Amerikaans', soort='bron', bron='msci-world-2025-12', status='ok'),
    dict(level='eindtest', tekst='IWDA was eind 2025 ongeveer 72% Amerikaans', soort='bron', bron='msci-world-2025-12', status='ok'),
    dict(level=7, tekst='100 grote bedrijven op de Amerikaanse technologiebeurs', soort='bron', bron='nasdaq-100', status='ok'),
    dict(level=7, tekst='Vroeger kreeg je daarvoor 95 euro, nu nog maar 85 euro', soort='bron', bron='rekenvoorbeeld', status='ok',
         berekening='Voorbeeld: een aandeel van 100 dollar; bij een koers van 0,95 euro per dollar is het 95 euro waard, bij 0,85 euro nog 85 euro.'),
    dict(level=7, tekst="restTekst: 'en 35 andere landen samen ± 11%'", bestand='js/simulaties.js', toon='Simulatie wereldkaart, wereldaandelen: VS 63, Japan 6, VK 3, Canada 3, Taiwan 3, China 2, Frankrijk 2, India 2, Duitsland 2, Zwitserland 2, Australië 2, België 0,3; en 35 andere landen samen ± 11%', soort='berekening', bron='msci-acwi-imi-landen', status='ok',
         berekening='47 − 12 = 35 andere landen; rest = 100 − (62,7 + 5,6 + 3,1 + 3,0 + 3,4 + 2,2 + 2,0 + 1,5 + 1,8 + 1,9 + 1,5 + 0,27) = 11,0% (stond eerst als China 3, België 0,2 en rest ± 9%, verbeterd op 26 december 2026).',
         reken=lambda: 100 - (62.7 + 5.6 + 3.1 + 3.0 + 3.4 + 2.2 + 2.0 + 1.5 + 1.8 + 1.9 + 1.5 + 0.27), verwacht=11, afronding=1),
    dict(level=7, tekst="'Wereldobligaties': { landen: [['VS', 41]", bestand='js/simulaties.js', toon='Simulatie wereldkaart, wereldobligaties: VS 41, China 11, Japan 8, Frankrijk 5, Duitsland 5, VK 5, Canada 4, Italië 3, rest ± 19%', soort='berekening', bron='ssga-globalagg-landen', status='ok',
         berekening='Afgerond: 40,74 → 41; 10,56 → 11; 8,04 → 8; 5,07 → 5; 5,06 → 5; 4,51 → 5; 3,56 → 4; 3,23 → 3; rest = 100 − 80,77 = 19,2 → ± 19% (stond eerst als VS 40, Japan 10, China 9, Frankrijk 6, VK 4, Italië 4, Canada 3, Spanje 2, België 1, rest 16; verbeterd op 26 december 2026).',
         reken=lambda: 100 - (40.74 + 10.56 + 8.04 + 5.07 + 5.06 + 4.51 + 3.56 + 3.23), verwacht=19, afronding=1),
    dict(level=7, tekst="'Nasdaq-100': { landen: [['VS', 98]", bestand='js/simulaties.js', toon='Simulatie wereldkaart, Nasdaq-100: VS 98, Canada 0,9, Nederland 0,7, VK 0,6, China 0,3', soort='berekening', bron='nasdaq-ndx-gewichten', status='ok',
         berekening='Shopify 0,86 → Canada 0,9; ASML 0,65 → Nederland 0,7; Arm 0,39 + Coca-Cola Europacific 0,23 = 0,62 → VK 0,6; PDD 0,25 → China 0,3; de rest (100 − 2,38 = 97,6 → ± 98%) telt als Amerikaans (stond eerst als VS 97, Nederland 1,5 en VK 1,5, verbeterd op 26 december 2026).',
         reken=lambda: 100 - (0.86 + 0.65 + 0.39 + 0.23 + 0.25), verwacht=98, afronding=1),
    # ---------- Level 8 ----------
    dict(level=8, tekst='"label": "Transactiekost → broker", "waarde": "€ 1,00"', toon='Lijst aankoop van € 300: transactiekost € 1,00', soort='bron', bron='testaankoop-brokers', status='ok',
         berekening='Voorbeeldkost van € 1 per aankoop, zoals bij sommige Belgische brokers.'),
    dict(level=8, tekst='"waarde": "€ 0,36"', toon='Lijst aankoop van € 300: beurstaks € 0,36', soort='berekening', bron='wikifin-tob', status='ok',
         berekening='0,12% × 300 euro = 0,36 euro.', reken=lambda: 0.0012 * 300, verwacht=0.36, afronding=0.01),
    dict(level=8, tekst='"waarde": "± € 0,60 per jaar"', toon='Lijst aankoop van € 300: jaarlijkse kost ± € 0,60', soort='berekening', bron='curvo-ter', status='ok',
         berekening='Jaarlijkse kost (TER) van 0,2% × 300 euro = 0,60 euro per jaar.', reken=lambda: 0.002 * 300, verwacht=0.60, afronding=0.01),
    dict(level=8, tekst='Bij sommige brokers is dat 1 euro per aankoop, bij andere meer', soort='bron', bron='testaankoop-brokers', status='ok'),
    dict(level=8, tekst='Voor de meeste ETF’s is dat in België 0,12 procent van het bedrag', soort='bron', bron='wikifin-tob', status='ok'),
    dict(level=8, tekst='Op 300 euro is dat 36 cent', soort='berekening', bron='wikifin-tob', status='ok',
         berekening='0,12% × 300 euro = 0,36 euro = 36 cent.', reken=lambda: 0.0012 * 300 * 100, verwacht=36, afronding=1),
    dict(level=8, tekst='De ETF groeit in dit voorbeeld tot ongeveer 72.000 euro', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='10.000 × (1 + 0,07 − 0,002)³⁰ = 10.000 × 1,068³⁰ = 71.963 euro → ongeveer 72.000.',
         reken=lambda: 10000 * 1.068 ** 30, verwacht=72000, afronding=1000),
    dict(level=8, tekst='Het duurdere fonds tot ongeveer 45.000 euro', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='Na 2% instapkost blijft 9.800 euro over; 9.800 × (1 + 0,07 − 0,018)³⁰ = 9.800 × 1,052³⁰ = 44.848 euro → ongeveer 45.000.',
         reken=lambda: 9800 * 1.052 ** 30, verwacht=45000, afronding=1000),
    dict(level=8, tekst='Dat is ongeveer 27.000 euro verschil', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='71.963 − 44.848 = 27.115 euro → ongeveer 27.000.',
         reken=lambda: 10000 * 1.068 ** 30 - 9800 * 1.052 ** 30, verwacht=27000, afronding=1000),
    dict(level=8, tekst='"eindLabel": "± € 72.000"', toon='Grafiek 30 jaar: brede ETF ± € 72.000', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='Zelfde berekening: 71.963 euro.', reken=lambda: 10000 * 1.068 ** 30, verwacht=72000, afronding=1000),
    dict(level=8, tekst='"eindLabel": "± € 45.000"', toon='Grafiek 30 jaar: fonds via de bank ± € 45.000', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='Zelfde berekening: 44.848 euro.', reken=lambda: 9800 * 1.052 ** 30, verwacht=45000, afronding=1000),
    dict(level=8, tekst='Bankfondsen kosten vaak 1,5 à 2% per jaar, soms met een instapkost', soort='bron', bron=['esma-kosten-2025', 'testaankoop-instap'], status='ok'),
    dict(level=8, tekst='Daar betaal je vaak een instapkost bij elke aankoop, en elk jaar 1,5 tot 2 procent', soort='bron', bron=['esma-kosten-2025', 'testaankoop-instap'], status='ok'),
    dict(level=8, tekst='jaarlijks vaak 1,5 à 2%', soort='bron', bron='esma-kosten-2025', status='ok'),
    dict(level=8, tekst='Een brede ETF kost vaak 0,1 à 0,3% per jaar', soort='bron', bron='curvo-ter', status='ok'),
    dict(level=8, tekst='Die kost vaak 0,1 tot 0,3 procent per jaar, plus een kleine kost per aankoop', soort='bron', bron='curvo-ter', status='ok'),
    dict(level=8, tekst='jaarlijks vaak 0,1 à 0,3%', soort='bron', bron='curvo-ter', status='ok'),
    dict(level=8, tekst='€ 1 à € 3 per aankoop', soort='bron', bron='testaankoop-brokers', status='ok'),
    dict(level=8, tekst='Het verschil is vaak 1 procent of meer, elk jaar opnieuw', soort='berekening', bron=['esma-kosten-2025', 'curvo-ter'], status='ok',
         berekening='Kleinste verschil: 1,5% − 0,3% = 1,2% per jaar → 1 procent of meer.', reken=lambda: 1.5 - 0.3, verwacht=1.2, afronding=0.1),
    dict(level=8, tekst='Daarin staan de kosten en de risicoscore van 1 tot 7', soort='bron', bron='priips-sri', status='ok'),
    dict(level=8, tekst='Betaal je 3 euro om voor 50 euro te kopen, dan gaat 6 procent meteen naar kosten', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='3 / 50 = 0,06 → 6%.', reken=lambda: 3 / 50 * 100, verwacht=6, afronding=1),
    dict(level=8, tekst='Bij een aankoop van 300 euro is diezelfde 3 euro 1 procent', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='3 / 300 = 0,01 → 1%.', reken=lambda: 3 / 300 * 100, verwacht=1, afronding=1),
    dict(level=8, tekst='Zonder kosten groeit 1.000 euro in dit voorbeeld na 20 jaar tot ongeveer 3.870 euro', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='1.000 × 1,07²⁰ = 3.869,68 euro → ongeveer 3.870.', reken=lambda: 1000 * 1.07 ** 20, verwacht=3870, afronding=10),
    dict(level=8, tekst='Met 0,2 procent per jaar wordt het ongeveer 3.730 euro', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='1.000 × 1,068²⁰ = 3.727,60 euro → ongeveer 3.730.', reken=lambda: 1000 * 1.068 ** 20, verwacht=3730, afronding=10),
    dict(level=8, tekst='met 1,8 procent ongeveer 2.760 euro', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='1.000 × 1,052²⁰ = 2.756,30 euro → ongeveer 2.760.', reken=lambda: 1000 * 1.052 ** 20, verwacht=2760, afronding=10),
    dict(level=8, tekst='Precies € 500 ligt tussen 0,7% en 0,8%', bestand='js/simulaties.js', toon='Simulatie kostenschuif: € 1.000, 20 jaar, 7% per jaar; € 500 minder ligt tussen 0,7% en 0,8% kost', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='Simulatie: 1.000 × 1,07²⁰ − 1.000 × 1,063²⁰ = 3.869,68 − 3.396,16 = 473,52 euro; bij 0,8%: 3.869,68 − 1.000 × 1,062²⁰ = 3.869,68 − 3.333,13 = 536,55 euro. 500 ligt daartussen.',
         reken=lambda: 500 if 1000 * 1.07 ** 20 - 1000 * 1.063 ** 20 < 500 < 1000 * 1.07 ** 20 - 1000 * 1.062 ** 20 else 0, verwacht=500, afronding=1),
    dict(level=8, tekst='Ter vergelijking: 0,2% (brede ETF) geeft ± € 3.730, 1,8% (veel bankfondsen) ± € 2.760', bestand='js/simulaties.js', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='Simulatie: zelfde berekening als hierboven: 3.727,60 en 2.756,30 euro.', reken=lambda: 1000 * 1.068 ** 20, verwacht=3730, afronding=10),
    dict(level=8, tekst='Ongeveer €26.000', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='Juiste antwoord (zonder instapkost): 10.000 × 1,068³⁰ − 10.000 × 1,052³⁰ = 71.963 − 45.763 = 26.200 euro → ongeveer 26.000.',
         reken=lambda: 10000 * 1.068 ** 30 - 10000 * 1.052 ** 30, verwacht=26000, afronding=1000),
    dict(level=8, tekst='het dure tot ongeveer €46.000', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='10.000 × 1,052³⁰ = 45.763 euro → ongeveer 46.000.', reken=lambda: 10000 * 1.052 ** 30, verwacht=46000, afronding=1000),
    dict(level=8, tekst='3 / 50 = 6%', soort='berekening', bron='rekenvoorbeeld', status='ok', berekening='3 / 50 = 0,06 → 6%.', reken=lambda: 3 / 50 * 100, verwacht=6, afronding=1),
    # ---------- Level 9 ----------
    dict(level=9, tekst='jaarlijks ± 1,5 à 2%', soort='bron', bron='esma-kosten-2025', status='ok'),
    dict(level=9, tekst='jaarlijks ± 0,1 à 0,3%', soort='bron', bron='curvo-ter', status='ok'),
    dict(level=9, tekst='{"label": "1 jaar", "wint": 21}', toon='Grafiek: over 1 jaar versloegen 21 op de 100 fondsen hun index', soort='berekening', bron='spiva-us-2025', status='ok',
         berekening='100 − 78,78 = 21,22% → 21.', reken=lambda: 100 - 78.78, verwacht=21, afronding=1),
    dict(level=9, tekst='{"label": "5 jaar", "wint": 11}', toon='Grafiek: over 5 jaar 11 op de 100', soort='berekening', bron='spiva-us-2025', status='ok',
         berekening='100 − 88,96 = 11,04% → 11.', reken=lambda: 100 - 88.96, verwacht=11, afronding=1),
    dict(level=9, tekst='{"label": "15 jaar", "wint": 10}', toon='Grafiek: over 15 jaar 10 op de 100', soort='berekening', bron='spiva-us-2025', status='ok',
         berekening='100 − 89,93 = 10,07% → 10.', reken=lambda: 100 - 89.93, verwacht=10, afronding=1),
    dict(level=9, tekst='{"label": "20 jaar", "wint": 7}', toon='Grafiek: over 20 jaar 7 op de 100', soort='berekening', bron='spiva-us-2025', status='ok',
         berekening='100 − 92,89 = 7,11% → 7.', reken=lambda: 100 - 92.89, verwacht=7, afronding=1),
    dict(level=9, tekst='Over 15 jaar deed ongeveer 9 op de 10 Amerikaanse aandelenfondsen het minder goed dan hun index', soort='bron', bron='spiva-us-2025', status='ok',
         berekening='89,93% → ongeveer 9 op de 10.'),
    dict(level=9, tekst='Volgens het SPIVA-onderzoek, dat al meer dan twintig jaar fondsen met hun index vergelijkt', soort='berekening', bron='spiva-us-2025', status='ok',
         berekening='SPIVA bestaat sinds 2002: 2026 − 2002 = 24 jaar → meer dan twintig jaar.', reken=lambda: 2026 - 2002, verwacht=24, afronding=1),
    dict(level=9, tekst='Ongeveer 1 op de 10', soort='bron', bron='spiva-us-2025', status='ok', berekening='Juiste antwoord: 100 − 89,93 = 10,07% → ongeveer 1 op de 10.'),
    dict(level=9, tekst='"markt": [12, -4, 18, 7, 9]', toon='Ranglijst van tien beheerders over vijf jaar (verzonnen rangschikking, marktrendementen 12, −4, 18, 7 en 9%)', soort='bron', bron='rekenvoorbeeld', status='ok',
         berekening='Voorbeeld om te tonen dat de rangschikking elk jaar door elkaar gaat; gemiddeld (12 − 4 + 18 + 7 + 9) / 5 = 8,4% per jaar, in de buurt van het langjarige gemiddelde.'),
    dict(level=9, tekst="'📈 Index (0,2% kost)'", bestand='js/simulaties.js', toon='Simulatie tien beheerders tegen de index', soort='bron', bron=['esma-kosten-2025', 'curvo-ter'], status='ok',
         berekening='Simulatie: elk jaar een marktrendement rond 7% (schommeling ± 15%); de index betaalt 0,2% kost, elke beheerder 1,5% kost en wijkt elk jaar willekeurig ± 5% af van de markt.'),
    # ---------- Level 10 ----------
    dict(level=10, tekst='In ruil krijg je elk jaar rente, hier 3 procent of 30 euro', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='3% × 1.000 euro = 30 euro per jaar.', reken=lambda: 0.03 * 1000, verwacht=30, afronding=1),
    dict(level=10, tekst='+ € 30 en je € 1.000 terug', toon='Kaarten obligatie van € 1.000 aan 3%, op 5 jaar: elk jaar + € 30, in jaar 5 ook je € 1.000 terug', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='3% × 1.000 = 30 euro per jaar, 5 jaar lang; samen 5 × 30 = 150 euro rente.', reken=lambda: 0.03 * 1000, verwacht=30, afronding=1),
    dict(level=10, tekst='In juni 2026 gaf de staatsbon op 1 jaar 2,5 procent rente', soort='bron', bron='staatsbon-2026-06', status='ok'),
    dict(level=10, tekst='In juni 2026 gaf de staatsbon op 1 jaar 2,5%', soort='bron', bron='staatsbon-2026-06', status='ok'),
    dict(level=10, tekst='een brede obligatie-ETF daalde dat jaar met meer dan 10 procent', soort='bron', bron='ishares-aggh', status='ok',
         berekening='Een wereldwijde obligatie-ETF in euro daalde in 2022 met 13,64% → meer dan 10 procent.'),
    dict(level=10, tekst='Daarom daalde een brede obligatie-ETF in 2022 met meer dan 10% toen de rente snel steeg', soort='bron', bron='ishares-aggh', status='ok'),
    dict(level=10, tekst='"punten": [100, 110.7, 119.0', toon='Grafiek € 100 over 10 jaar, wereldaandelen: van € 100 (eind 2015) tot ± € 292 (eind 2025)', soort='berekening', bron='msci-world-net-eur-jaren', status='ok',
         berekening='100 × 1,1073 × 1,0751 × 0,9589 × 1,3002 × 1,0633 × 1,3107 × 0,8722 × 1,1960 × 1,2660 × 1,0677 = 291,7.',
         reken=lambda: 100 * 1.1073 * 1.0751 * 0.9589 * 1.3002 * 1.0633 * 1.3107 * 0.8722 * 1.1960 * 1.2660 * 1.0677, verwacht=291.7, afronding=0.2),
    dict(level=10, tekst='"punten": [100, 102.5, 103.6', toon='Grafiek € 100 over 10 jaar, wereldobligaties: van € 100 tot ± € 102', soort='berekening', bron='vanguard-globalbond', status='ok',
         berekening='Wereldwijde obligatie-index in euro (afgedekt): 100 × 1,0245 × 1,0116 × 0,9886 × 1,0547 × 1,0492 × 0,9739 × 0,8505 × 1,0476 × 1,0092 × 1,0304 = 102,3 (stond eerst met benaderde jaarcijfers en eindigde op ± € 107, verbeterd op 26 december 2026).',
         reken=lambda: 100 * 1.0245 * 1.0116 * 0.9886 * 1.0547 * 1.0492 * 0.9739 * 0.8505 * 1.0476 * 1.0092 * 1.0304, verwacht=102.3, afronding=0.2),
    dict(level=10, tekst="'Rekenvoorbeeld · jouw obligatie: € 1.000, 5 jaar, 2% rente (€ 20 per jaar)'", bestand='js/simulaties.js', toon='Simulatie rentewip: obligatie van € 1.000, 5 jaar, 2% (€ 20 per jaar); houden levert € 1.100 op', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='Simulatie: houden = 5 × 20 + 1.000 = 1.100 euro. Waarde vandaag bij een marktrente r: de som van 20 / (1 + r)ᵗ voor t = 1 tot 5, plus 1.000 / (1 + r)⁵. Bij 4% is dat 911 euro.',
         reken=lambda: sum(20 / 1.04 ** t for t in range(1, 6)) + 1000 / 1.04 ** 5, verwacht=911, afronding=1),
    # ---------- Level 11 ----------
    dict(level=11, tekst='De wereldbeurs daalde in euro ongeveer 38 procent', soort='berekening', bron='msci-maandstanden', status='ok',
         berekening='MSCI World in euro, netto, 2008: −37,64% → ongeveer 38 procent (stond eerst als ‘ongeveer 40 procent’, verbeterd op 26 december 2026).', reken=lambda: -msci_jaar(2008), verwacht=38, afronding=1),
    dict(level=11, tekst='Goud steeg dat jaar ongeveer 10 procent', soort='bron', bron='icaria-eur', status='ok',
         berekening='Goud in euro 2008: +10,3% → ongeveer 10 procent (stond eerst als ‘licht’).'),
    dict(level=11, tekst='goud daalde in euro met bijna een derde', soort='bron', bron='icaria-eur', status='ok', berekening='Goud in euro 2013: −30,5% → bijna een derde (33%).'),
    dict(level=11, tekst='{"label": "2008", "waarden": [-38, 10]}', toon='Grafiek wereldaandelen en goud: 2008 −38 en +10, 2013 +21 en −31, 2022 −13 en +7 (in euro)', soort='bron', bron=['msci-world-eur', 'msci-world-net-eur-jaren', 'icaria-eur'], status='ok',
         berekening='Wereldaandelen (netto): 2008 −37,64%, 2013 +21,20%, 2022 −12,78%. Goud: 2008 +10,3%, 2013 −30,5%, 2022 +6,7% (goud stond eerst als +11 en +6, verbeterd op 26 december 2026).'),
    dict(level=11, tekst='"tekst": "± € 32"', toon='Grafiek € 100 in goud, gekocht op de top van 1980: eind 2000 ± € 32', soort='berekening', bron='lbma-goud-jaarslot', status='ok',
         berekening='272,65 / 850 × 100 = 32,1 euro → ± € 32.', reken=lambda: 272.65 / 850 * 100, verwacht=32, afronding=1),
    dict(level=11, tekst='"tekst": "± € 510"', toon='Grafiek € 100 in goud: eind 2025 ± € 510', soort='berekening', bron=['lbma-goud-jaarslot', 'wgc-2025-12'], status='ok',
         berekening='4.368 / 850 × 100 = 513,9 euro → ± € 510 (stond eerst als ± € 470, verbeterd op 26 december 2026).', reken=lambda: 4368 / 850 * 100, verwacht=510, afronding=10),
    dict(level=11, tekst='December 2026: ± € 430', soort='berekening', bron='goud-2026', status='ok',
         berekening='Begin december 2026 ongeveer $ 3.640–3.664: 3.640 / 850 × 100 = 428 → ± € 430 (stond eerst als ‘Eind 2026: ± € 340’, verbeterd op 26 december 2026).', reken=lambda: 3640 / 850 * 100, verwacht=430, afronding=10),
    dict(level=11, tekst='twintig jaar na de top was goud nog ongeveer een derde waard', soort='berekening', bron='lbma-goud-jaarslot', status='ok',
         berekening='Eind 2000: 272,65 / 850 = 0,32 → ongeveer een derde.', reken=lambda: 272.65 / 850 * 100, verwacht=33, afronding=2),
    dict(level=11, tekst='Wie op de top kocht, wachtte meer dan 25 jaar', soort='berekening', bron='lbma-goud-jaarslot', status='ok',
         berekening='Pas eind 2008 stond goud boven $ 850 ($ 869,75): van januari 1980 tot 2008 is 28 jaar → meer dan 25 jaar.', reken=lambda: 2008 - 1980, verwacht=28, afronding=1),
    dict(level=11, tekst='± +34% en ± +48% in euro, tot een record eind januari 2026', soort='bron', bron=['icaria-eur', 'goud-2026'], status='ok',
         berekening='Goud in euro: 2024 +33,5% → ± 34%; 2025 +48,0% → ± 48% (World Gold Council: +47,6%). Record op 29 januari 2026 (stond eerst als ± +35% en ruim +40%, verbeterd op 26 december 2026).'),
    dict(level=11, tekst='In december 2026 in dollar ongeveer een derde lager dan dat record', soort='berekening', bron='goud-2026', status='ok',
         berekening='3.663,83 / 5.405 − 1 = −32% (de bron meldt 34,5% onder de hoogste koers van de dag) → ongeveer een derde (stond eerst als ‘meer dan een kwart’).', reken=lambda: (1 - 3663.83 / 5405) * 100, verwacht=33, afronding=2),
    dict(level=11, tekst='In 2024 steeg goud in euro met ongeveer 34 procent, in 2025 met ongeveer 48 procent', soort='bron', bron=['icaria-eur', 'wgc-2025-12'], status='ok'),
    dict(level=11, tekst='in december 2026 stond hij in dollar ongeveer een derde lager dan dat record', soort='bron', bron='goud-2026', status='ok'),
    dict(level=11, tekst='"bron": "goud"', toon='Lijn van de goudprijs 1980–2026 (47 punten)', soort='bron', bron=['lbma-goud-jaarslot', 'wgc-2025-12', 'goud-2026'], status='ok',
         berekening='Elk punt = goudprijs in dollar op het einde van het jaar / 850 × 100; 1980 = de top van januari 1980 = 100; 2026 = begin december (stond eerst als benaderde vorm met afwijkingen tot ± 40 punten, vervangen op 26 december 2026).'),
    dict(level=11, tekst='Wie begin 1980 aan de top goud kocht, had pas in 2008 weer evenveel dollars', soort='bron', bron='lbma-goud-jaarslot', status='ok'),
    dict(level=11, tekst='En pas in 2025, na ruim 45 jaar, kon hij er weer evenveel mee kopen in de winkel', soort='berekening', bron=['bls-cpi', 'wgc-2025-12'], status='ok',
         berekening='850 × 324 / 77,8 = ongeveer $ 3.540 in prijzen van 2025. Goud stond daar pas in september 2025 boven; 2025 − 1980 = 45 jaar en 8 maanden → ruim 45 jaar.',
         reken=lambda: 850 * 324 / 77.8, verwacht=3540, afronding=10),
    dict(level=11, tekst='In de jaren 1980 en 1990 werden de prijzen elk jaar hoger, maar goud verloor ongeveer twee derde van zijn waarde', soort='berekening', bron='lbma-goud-jaarslot', status='ok',
         berekening='Eind 1999: 290,25 / 850 = 0,34 → 66% verlies, ongeveer twee derde.', reken=lambda: (1 - 290.25 / 850) * 100, verwacht=66, afronding=1),
    dict(level=11, tekst='Sinds 1900 brachten aandelen wereldwijd veel meer op dan goud', soort='bron', bron=['ubs-yearbook-2026', 'ubs-yearbook-2025'], status='ok',
         berekening='Na inflatie: goud 1,3% per jaar (1900–2025), aandelen wereldwijd 5,2% per jaar (1900–2024).'),
    dict(level=11, tekst='Wie goud heeft, houdt het meestal bij 5 à 10 procent van het geheel', soort='bron', bron='wgc-allocatie', status='ok'),
    dict(level=11, tekst='0,35 procent in plaats van 0,12 procent', soort='bron', bron=['testaankoop-tob-etc', 'wikifin-tob'], status='ok'),
    dict(level=11, tekst='Sinds 2000 hielp een beetje goud', soort='berekening', bron='icaria-eur', status='ok',
         berekening='€ 1.000 sinds begin 2000, elk jaar herverdeeld: zonder goud € 5.635, met 10% goud € 6.433.',
         reken=lambda: goud_sim(2000, 10) - goud_sim(2000, 0), verwacht=798, afronding=2),
    dict(level=11, tekst='Sinds 1980, en ook sinds 2010 of 2013, kostte het rendement', soort='berekening', bron='icaria-eur', status='ok',
         berekening='Zonder goud / met 5% goud: sinds 1980 € 120.668 / € 110.931; sinds 2010 € 7.898 / € 7.792; sinds 2013 € 5.817 / € 5.674.',
         reken=lambda: goud_sim(1980, 0) - goud_sim(1980, 5), verwacht=9737, afronding=2),
    # ---------- Level 12 ----------
    dict(level=12, tekst='Er kunnen er nooit meer dan 21 miljoen bestaan', soort='bron', bron='bitcoin-whitepaper', status='ok'),
    dict(level=12, tekst='Maximaal 21 miljoen', soort='bron', bron='bitcoin-whitepaper', status='ok'),
    dict(level=12, tekst='Omdat er maximaal 21 miljoen kunnen bestaan', soort='bron', bron='bitcoin-whitepaper', status='ok'),
    dict(level=12, tekst='Een jaar later stond de prijs meer dan 80% lager dan die top', soort='berekening', bron='bitcoin-historiek', status='ok',
         berekening='3.200 / 19.700 − 1 = −84% → meer dan 80%.', reken=lambda: (1 - 3200 / 19700) * 100, verwacht=84, afronding=1),
    dict(level=12, tekst='schommelt gemiddeld veel minder: ongeveer 13% per jaar, tegenover ongeveer 57% bij bitcoin', soort='berekening', bron=['msci-world-vol', 'schwab-bitcoin-vol'], status='ok',
         berekening='Wereldaandelen 13,44% → ongeveer 13%; bitcoin 57% → ongeveer 57% (dezelfde cijfers als de staafgrafiek in level 5).', reken=lambda: 13.44, verwacht=13, afronding=1),
    dict(level=12, tekst='Begin 2015 tot eind 2017: ruim 60 keer hoger, in dollar', soort='berekening', bron=['bitcoin-2015', 'bitcoin-historiek'], status='ok',
         berekening='1 januari 2015 $ 314,25; top december 2017 ongeveer $ 19.700: 19.700 / 314,25 = 62,7 → ruim 60 keer.', reken=lambda: 19700 / 314.25, verwacht=63, afronding=1),
    dict(level=12, tekst='Eind 2018 tot eind 2021: ruim 20 keer hoger, in dollar', soort='berekening', bron='bitcoin-historiek', status='ok',
         berekening='Dieptepunt december 2018 ongeveer $ 3.200; top november 2021 ongeveer $ 69.000: 69.000 / 3.200 = 21,6 → ruim 20 keer.', reken=lambda: 69000 / 3200, verwacht=22, afronding=1),
    dict(level=12, tekst='Eind 2022 tot oktober 2025: ongeveer 8 keer hoger, tot een record rond 126.000 dollar', soort='berekening', bron=['bitcoin-historiek', 'bitcoin-2026'], status='ok',
         berekening='Dieptepunt november 2022 ongeveer $ 15.500; record 6 oktober 2025 ongeveer $ 126.200: 126.200 / 15.500 = 8,1 → ongeveer 8 keer.', reken=lambda: 126200 / 15500, verwacht=8, afronding=1),
    dict(level=12, tekst='Na de top van eind 2017 zakte de prijs met meer dan 80 procent', soort='bron', bron='bitcoin-historiek', status='ok'),
    dict(level=12, tekst='Een jaar later stond de prijs ongeveer driekwart lager dan die top', soort='berekening', bron='bitcoin-historiek', status='ok',
         berekening='15.500 / 69.000 − 1 = −78% → ongeveer driekwart (75%).', reken=lambda: (1 - 15500 / 69000) * 100, verwacht=78, afronding=1),
    dict(level=12, tekst='Na de top van 2021 met ongeveer driekwart', soort='bron', bron='bitcoin-historiek', status='ok'),
    dict(level=12, tekst='In december 2026 stond de prijs meer dan 60% lager dan dat record', soort='berekening', bron='bitcoin-2026', status='ok',
         berekening='45.500 / 126.200 − 1 = −64% → meer dan 60%.', reken=lambda: (1 - 45500 / 126200) * 100, verwacht=64, afronding=1),
    dict(level=12, tekst='En na het record van oktober 2025, rond 126', soort='bron', bron='bitcoin-2026', status='ok'),
    dict(level=12, tekst='Bitcoin verloor in het verleden meerdere keren meer dan 70% van zijn waarde', soort='bron', bron=['bitcoin-historiek', 'bitcoin-2026'], status='ok'),
    dict(level=12, tekst='krijgt een bitcoin-ETP meestal een 6', soort='bron', bron=['ishares-bitcoin-kid', 'priips-sri'], status='ok'),
    dict(level=12, tekst='risicoscore meestal 6 op 7', soort='bron', bron='ishares-bitcoin-kid', status='ok'),
    dict(level=12, tekst='"bron": "bitcoin"', toon='Grafiek De bitcoinprijs sinds 2015 (in euro, benadering per kwartaal)', soort='bron', bron=['bitcoin-historiek', 'bitcoin-2026'], status='ok',
         berekening='Punten in euro rond de bekende toppen en dalen, bv. dec. 2017 € 16.000 ($ 19.700), nov. 2021 € 58.000 ($ 69.000), nov. 2022 € 15.500, okt. 2025 € 108.000 ($ 126.200), dec. 2026 € 42.000 (± $ 45.500 tot 46.000). De punten zijn benaderingen per kwartaal; de grafiek heeft een gewone schaal met bedragen (stond eerst op een logaritmische schaal, aangepast op 26 december 2026).'),
    # ---------- Level 13 ----------
    dict(level=13, tekst='bijvoorbeeld 20 procent per maand', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='Verzonnen fraudebelofte. Ter vergelijking: 20% per maand is 1,2¹² − 1 = 792% per jaar, terwijl aandelen op lange termijn ongeveer 7% per jaar opbrachten.',
         reken=lambda: (1.2 ** 12 - 1) * 100, verwacht=792, afronding=1),
    dict(level=13, tekst='Gegarandeerde winst van 2 procent per week', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='Fraudevoorbeeld: 1,02⁵² − 1 = 180% per jaar, gegarandeerd. Dat bestaat niet.', reken=lambda: (1.02 ** 52 - 1) * 100, verwacht=180, afronding=1),
    dict(level=13, tekst='Iemand belooft je 20% winst per maand, zonder risico', soort='bron', bron='rekenvoorbeeld', status='ok', berekening='Verzonnen fraudebelofte in een vraag.'),
    dict(level=13, tekst='‘Ik won 40% met dat aandeel’', soort='bron', bron='rekenvoorbeeld', status='ok', berekening='Voorbeeld van wat mensen op een feest vertellen (verhalen over winst, nooit over verlies).'),
    dict(level=13, tekst='‘Op dat andere aandeel verloor ik 500 euro’', soort='bron', bron='rekenvoorbeeld', status='ok', berekening='Voorbeeld van een verlies dat mensen op een feest niet vertellen (geen echt cijfer).'),
    dict(level=13, tekst='€ 300 wordt € 5', soort='bron', bron='rekenvoorbeeld', status='ok', berekening='Simulatie fraude: verzonnen voorbeeld van geld dat bij oplichters bijna helemaal verdwijnt.'),
    # ---------- Level 14 ----------
    dict(level=14, tekst='sinds 2001 eindigde ongeveer 1 op 4 maanden op een record', soort='berekening', bron='msci-maandstanden', status='ok',
         berekening='Maandstanden MSCI World in euro (netto), december 2000 tot november 2026: 80 van de 312 maanden eindigden op een nieuw record → 25,6% → ongeveer 1 op 4.',
         reken=lambda: (lambda a, n, r, al: a / n * 100)(*records_wereld()), verwacht=26, afronding=1),
    dict(level=14, tekst='"Instappen op een record", "5 jaar later hoger in 96% van de gevallen"', toon='Vakje: instappen op een record, 5 jaar later hoger in 96% van de gevallen', soort='berekening', bron='msci-maandstanden', status='ok',
         berekening='Van de 55 record-maanden met al 5 jaar daarna stonden er 53 hoger: 96%. Vakje: 5 jaar later hoger in 96% van de gevallen.',
         reken=lambda: records_wereld()[2], verwacht=96, afronding=1),
    dict(level=14, tekst='"Instappen in een willekeurige maand", "5 jaar later hoger in 81% van de gevallen"', toon='Vakje: instappen in een willekeurige maand, 5 jaar later hoger in 81% van de gevallen', soort='berekening', bron='msci-maandstanden', status='ok',
         berekening='Van alle maanden met al 5 jaar daarna stond 81% 5 jaar later hoger. Vakje: 5 jaar later hoger in 81% van de gevallen.',
         reken=lambda: records_wereld()[3], verwacht=81, afronding=1),
    dict(level=14, tekst='Van 19 februari tot 23 maart 2020: ongeveer een derde lager', soort='berekening', bron='msci-maandstanden', status='ok',
         berekening='Dagstanden MSCI World in euro (netto), opgehaald door de koersjob: top 19 februari 2020 (338,45), laagste 23 maart 2020 (224,18): 224,18 / 338,45 − 1 = −33,8% → ongeveer een derde.',
         reken=lambda: (lambda r, t, d: (1 - r[d]['stand'] / r[t]['stand']) * 100)(*__import__('corona').reeks()), verwacht=34, afronding=1),
    dict(level=14, tekst='Begin januari 2021 stond de koers terug op het niveau van februari 2020', soort='berekening', bron='msci-maandstanden', status='ok',
         berekening='Eerste dag boven de top van 19 februari 2020: 7 januari 2021 (340,05).',
         reken=lambda: 2021 if __import__('corona').reeks()[0][-1] and next(p for p in __import__('json').load(open(__import__('corona').PAD))['reeks'] if p['datum'] > '20200323' and p['stand'] >= 338.45)['datum'][:6] == '202101' else 0, verwacht=2021, afronding=1),
    dict(level=14, tekst='± € 1.430', toon='Grafiek corona, gebleven: ± € 1.430', soort='berekening', bron='msci-maandstanden', status='ok',
         berekening='€ 1.000 op 31 mei 2019 (272,92) tot 30 juni 2021 (390,88): 1.000 × 390,88 / 272,92 = € 1.432. Zonder kosten en taks.',
         reken=lambda: (lambda r: 1000 * r[-1]['stand'] / r[0]['stand'])(__import__('corona').reeks()[0]), verwacht=1430, afronding=5),
    dict(level=14, tekst='± € 1.240', toon='Grafiek corona, verkocht bij −20% en later terug: ± € 1.240', soort='berekening', bron='msci-maandstanden', status='ok',
         berekening='Top 19 februari 2020 (338,45); eerste slot 20% of meer lager: 9 maart 2020 (262,88). € 1.000 van 31 mei 2019 (272,92) is dan € 963 waard. Terug ingestapt op 5 juni 2020 (303,05, 15% hoger dan de verkoopprijs): 963 × 390,88 / 303,05 = € 1.242 → ± € 1.240. Zonder kosten en taks.',
         reken=lambda: (lambda v: 1000 * v[-1] / v[0])(__import__('corona').verkocht()), verwacht=1240, afronding=5),
    dict(level=14, tekst='± € 190 minder', soort='berekening', bron='msci-maandstanden', status='ok',
         berekening='1.432 − 1.242 = € 190 → ± € 190.',
         reken=lambda: (lambda c: 1000 * (c.reeks()[0][-1]['stand'] - c.verkocht()[-1]) / c.verkocht()[0])(__import__('corona')), verwacht=190, afronding=5),
    dict(level=14, tekst='Verkocht op 9 maart, terug op 5 juni 2020', soort='berekening', bron='msci-maandstanden', status='ok',
         berekening='Eerste dag na de top van 19 februari 2020 met een slot van 20% of meer lager: 9 maart 2020 (262,88, −22%). Terug ingestapt op 5 juni 2020.',
         reken=lambda: int((lambda c, d: c.verkoopdag(d, max((p for p in d if p['datum'] < '20200301'), key=lambda p: p['stand']))['datum'])(__import__('corona'), __import__('json').load(open(__import__('corona').PAD))['reeks'])), verwacht=20200309, afronding=0),
    dict(level=14, tekst='1 euro op 50 euro is 2 procent', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='1 / 50 = 2%.', reken=lambda: 1 / 50 * 100, verwacht=2, afronding=1),
    dict(level=14, tekst='In de meeste periodes eindigde elke maand beleggen het hoogst', soort='berekening', bron=['msci-maandstanden', 'ecb-spaarrente'], status='ok',
         berekening='Met de echte maandstanden, 5 jaar € 50 per maand: 2006–2010 € 3.329 / € 3.362 / € 3.586 (elke maand / eerst sparen / wachten op een daling van 20% en dan elke maand beleggen); 2010–2014 € 4.412 / € 4.161 / € 3.053; 2015–2019 € 3.940 / € 3.825 / € 3.008; 2021–2025 € 4.101 / € 3.875 / € 3.051. Geld op de bank krijgt de gemiddelde spaarrente in België van die maand (ECB); kosten per aankoop zitten er niet in → in 3 van de 4 periodes eindigde elke maand beleggen het hoogst.',
         reken=lambda: strategie_beste_maandelijks(), verwacht=3, afronding=1),
    dict(level=14, tekst='"label": "feb\\n€ 8", "waarde": 6.3', toon='Staafgrafiek elke maand € 50: 5,0 · 6,3 · 8,3 · 6,3 · 5,0 · 4,2 stukjes bij koers 10 · 8 · 6 · 8 · 10 · 12', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='50 / 10 = 5,0; 50 / 8 = 6,25 → 6,3; 50 / 6 = 8,33 → 8,3; 50 / 12 = 4,17 → 4,2 (stond eerst als 6,2 door een afrondingsfout, verbeterd op 26 december 2026). Samen 35 stukjes voor € 300: gemiddeld € 8,57 per stukje, terwijl de gemiddelde koers € 9 was.',
         reken=lambda: 50 / 10 + 50 / 8 + 50 / 6 + 50 / 8 + 50 / 10 + 50 / 12, verwacht=35, afronding=0.1),
    dict(level=14, tekst='ongeveer 2 keer op 3 meer op dan het over 3 maanden spreiden, gemeten na een jaar', soort='bron', bron='vanguard-lumpsum', status='ok',
         berekening='68% → ongeveer 2 keer op 3.'),
    dict(level=14, tekst='in het middelste geval ± 1% meer na een jaar', soort='berekening', bron='msci-maandstanden', status='ok',
         berekening='Zelfde eigen berekening (300 startmaanden, MSCI World in euro, netto): de mediaan van het verschil tussen alles meteen en in 3 maanden gespreid, na een jaar, is +0,9% → ± 1% meer voor alles meteen.',
         reken=lambda: (lambda P: sorted(((P[t + 12] / P[t]) / ((P[t + 12] / P[t] + P[t + 12] / P[t + 1] + P[t + 12] / P[t + 2]) / 3) - 1) * 100 for t in range(len(P) - 12))[(len(P) - 13) // 2])([p for _, p in _msci()]), verwacht=1, afronding=1),
    dict(level=14, tekst='In 8 op 10 gevallen was het verschil na een jaar hooguit 4%, in het voordeel van de ene of de andere manier', soort='berekening', bron='msci-maandstanden', status='ok',
         berekening='Eigen berekening met de maandstanden van MSCI World in euro (netto): voor elke startmaand van december 2000 tot november 2025 alles meteen tegenover in 3 gelijke delen, één per maand, vergeleken na een jaar. Alles meteen won in 67% van de 300 gevallen (Vanguard: 66,4% in euro). Het verschil lag in 8 op 10 gevallen tussen −3,8% en +4,0% → tussen 4% minder en 4% meer; mediaan +0,9%.',
         reken=lambda: round(max(abs(meteen_of_gespreid()[1]), abs(meteen_of_gespreid()[2]))), verwacht=4, afronding=1),
    dict(level=14, tekst='bracht ± 1 keer op 3 het meest op', soort='berekening', bron='vanguard-lumpsum', status='ok',
         berekening='Alles meteen beleggen deed het in 68% van de periodes beter, gespreid instappen dus in 32% → ongeveer 1 keer op 3.', reken=lambda: 100 - 68, verwacht=32, afronding=1),
    dict(level=14, tekst='ongeveer 1 procent per jaar', soort='bron', bron='morningstar-gap-2026', status='ok', berekening='9,9% − 8,7% = 1,2 procentpunt → ongeveer 1 procent.'),
    dict(level=14, tekst='Je kocht een aandeel aan €100, het staat nu op €70', soort='bron', bron='rekenvoorbeeld', status='ok', berekening='Voorbeeld in een vraag (30% lager).'),
    dict(level=14, tekst='Stel: je hebt een wereldaandelen-ETF die 30% hoger staat dan toen je hem kocht', soort='bron', bron='rekenvoorbeeld', status='ok', berekening='Voorbeeld in een vraag.'),
    # ---------- Level 15 ----------
    dict(level=15, tekst='"label": "Aankoop: beurstaks 0,12%", "waarde": "€ 0,36"', toon='Lijst aankoop en verkoop van € 300: 2 × € 0,36 = € 0,72 beurstaks', soort='berekening', bron='wikifin-tob', status='ok',
         berekening='0,12% × 300 = 0,36 euro bij aankoop en nog eens bij verkoop: samen 0,72 euro.', reken=lambda: 2 * 0.0012 * 300, verwacht=0.72, afronding=0.01),
    dict(level=15, tekst='Sinds 2026 is er in België een meerwaardebelasting', soort='bron', bron='fod-meerwaardebelasting', status='ok'),
    dict(level=15, tekst='dan betaal je 10 procent op die winst. Maar de eerste 10.000 euro winst per jaar is vrijgesteld', soort='bron', bron='fod-meerwaardebelasting', status='ok'),
    dict(level=15, tekst='De belasting is 10% op de winst boven €10.000 per jaar', soort='bron', bron='fod-meerwaardebelasting', status='ok'),
    dict(level=15, tekst='Krijg je dat dividend uitbetaald, dan houdt de overheid in België 30 procent in', soort='bron', bron='wikifin-rv', status='ok'),
    dict(level=15, tekst='Een deel van de winst; ja, er wordt 30% ingehouden', soort='bron', bron='wikifin-rv', status='ok'),
    dict(level=15, tekst='op het deel van de winst dat uit rente komt 30 procent roerende voorheffing, en op de rest de meerwaardebelasting', soort='bron', bron=['wikifin-rv', 'bnp-meerwaardebelasting'], status='ok'),
    dict(level=15, tekst='0,35 procent voor losse aandelen en voor een goud-ETC', soort='bron', bron=['wikifin-tob', 'testaankoop-tob-etc'], status='ok'),
    dict(level=15, tekst='Hanne heeft na 10 jaar ongeveer 1.930 euro', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='1.000 × (1,07 − 0,002)¹⁰ = 1.000 × 1,068¹⁰ = 1.930,69 euro → ongeveer 1.930. In de animatie handelt Sam minstens 1 keer per jaar: dan heeft hij ongeveer € 1.781, dus altijd minder dan Hanne.', reken=lambda: 1000 * 1.068 ** 10, verwacht=1930, afronding=10),
    dict(level=15, tekst='`Kosten per jaar, gemiddeld: Sam ${eRond((br + ov) / 10)}, Hanne ${eRond(hk / 10)}.`', bestand='js/simulaties.js', toon='Simulatie Sam en Hanne: kosten per jaar, gemiddeld (bij 10 keer: Sam ± € 98, Hanne ± € 3)', soort='berekening', bron=['rekenvoorbeeld', 'wikifin-tob'], status='ok',
         berekening='Sam, 10 keer per jaar: € 400 broker + € 578 beurstaks = € 978 over 10 jaar → ± € 98 per jaar (broker € 2 per order, aangepast op 27 december 2026; stond eerst op € 1). Hanne: elk jaar 0,2% van wat er staat, samen € 27 over 10 jaar → ± € 3 per jaar.',
         reken=lambda: (lambda: (lambda c: c)(sum(1000 * 1.068 ** j * 0.002 for j in range(10)) / 10))(), verwacht=3, afronding=1),
    dict(level=15, tekst='Elke aankoop en elke verkoop kost Sam € 2 aan de broker en 0,35% beurstaks.', bestand='js/simulaties.js', toon='Schuif bij Sam en Hanne, voorbeeld: bij 2 keer per jaar toont de kostenregel ± € 27 per jaar, tegenover ± € 98 bij 10 keer', soort='berekening', bron=['rekenvoorbeeld', 'wikifin-tob'], status='ok',
         berekening='Zelfde model als Sam: elk jaar +7%, per aankoop of verkoop € 2 broker en 0,35% beurstaks. 2 keer per jaar: € 80 broker + € 185 beurstaks = € 265 over 10 jaar → ± € 27 per jaar. 10 keer: € 978 → ± € 98.',
         reken=lambda: _sam_kost(2), verwacht=26.5, afronding=1),
    dict(level=15, tekst='Sam heeft ongeveer 590 euro', soort='berekening', bron=['rekenvoorbeeld', 'wikifin-tob'], status='ok',
         berekening='Elk jaar +7%, daarna 20 transacties met elk € 2 broker (gangbaar bij Belgische brokers voor kleine orders: van € 0 tot ± € 6, zie Curvo) en 0,35% beurstaks op wat er dan staat; na 10 jaar € 593 → ongeveer 590 (stond eerst als 780 met € 1 per order).',
         reken=lambda: _sam()[0], verwacht=590, afronding=10),
    dict(level=15, tekst='ongeveer 400 euro ging naar de broker, en ongeveer 580 euro naar de overheid', soort='berekening', bron=['rekenvoorbeeld', 'wikifin-tob'], status='ok',
         berekening='10 jaar × 20 transacties × € 2 = € 400 broker; de beurstaks samen € 578 → ongeveer 580.', reken=lambda: _sam()[2], verwacht=580, afronding=10),
    dict(level=15, tekst='Na 10 jaar heeft Hanne ongeveer €1.930', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='Zelfde berekening: 1.930,69 euro.', reken=lambda: 1000 * 1.068 ** 10, verwacht=1930, afronding=10),
    dict(level=15, tekst='ongeveer €400 naar de broker en ongeveer €580 naar beurstaks', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='€ 400 en € 578 (met € 2 per order; stond eerst als € 200 en € 650 met € 1 per order).', reken=lambda: _sam()[2], verwacht=580, afronding=10),
    dict(level=15, tekst="Rekenvoorbeeld: allebei € 1.000, 7% per jaar vóór kosten, 10 jaar. Elke aankoop en elke verkoop kost Sam € 2 aan de broker en 0,35% beurstaks. Hanne betaalt 0,2% kost per jaar voor haar ETF.", bestand='js/simulaties.js', toon='Simulatie Snelle Sam en Hangmat-Hanne (Sam handelt 1 tot 10 keer per jaar)', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='Simulatie: zelfde berekening als hierboven, met de schuif voor het aantal keer kopen en verkopen.', reken=lambda: _sam()[0], verwacht=593, afronding=1),
    dict(level=15, tekst='haalde per jaar ruim 6 procentpunt minder dan de markt', soort='berekening', bron='barber-odean-2000', status='ok',
         berekening='17,9% − 11,4% = 6,5 procentpunt → ruim 6.', reken=lambda: 17.9 - 11.4, verwacht=6.5, afronding=0.1),
    # ---------- Level 16 ----------
    dict(level=16, tekst='Bitcoin werd veel meer waard, maar in 2018 verloor het bijna drie kwart', soort='berekening', bron=['bitcoin-historiek', 'schwab-bitcoin-vol'], status='ok',
         berekening='Bitcoin in euro in 2018: −72% (zelfde cijfer als de tabel) → bijna drie kwart (75%). € 1.000 van begin 2016 werd ongeveer € 187.000 eind 2025.', reken=lambda: 72, verwacht=72, afronding=1),
    dict(level=16, tekst="'In euro, zonder kosten. De schaal past zich aan. Eén periode van 10 jaar: het verleden is geen garantie voor de toekomst.'", bestand='js/simulaties.js', toon='Simulatie Als het daalt: € 1.000 in 2016–2025 per belegging (spaarrekening ± € 1.000, obligaties ± € 1.000 met −15% in 2022, wereldaandelen ± € 2.900 met −13% in 2022, goud ± € 3.800 met −1% in 2017, bitcoin ± € 187.000 met −72% in 2018)', soort='berekening',
         bron=['msci-world-net-eur-jaren', 'vanguard-globalbond', 'icaria-eur', 'bitcoin-historiek', 'ecb-spaarrente'], status='ok',
         berekening='Jaarcijfers 2016–2025 (KOERSEN.mixJaren). Wereldaandelen: 1,1073 × … × 1,0677 = 2,917 → € 2.917 → ± € 2.900. Spaarrente: gemiddelde Belgische spaarrente per jaar (ECB), 2016–2025 samen +3%.',
         reken=lambda: 1000 * 1.1073 * 1.0751 * 0.9589 * 1.3002 * 1.0633 * 1.3107 * 0.8722 * 1.1960 * 1.2660 * 1.0677, verwacht=2900, afronding=100),
    dict(level=16, tekst='dan zou het meestal op 5 of 6 uitkomen', soort='bron', bron=['northern-trust-2019', 'priips-klassen', 'fsma-priips'], status='ok',
         berekening='Eigen schatting, geen officiële score. Middelste aandeel 46,1% per jaar valt in klasse 6 (30 tot 80%); rustigere grote bedrijven met 20 tot 30% in klasse 5. Een heel wild aandeel kan 7 halen.'),
    dict(level=16, tekst='Bitcoin krijgt 6 op 7, de hoogste score op de ladder', soort='bron', bron='ishares-bitcoin-kid', status='ok'),
    dict(level=16, tekst='Wereldaandelen krijgen 4 op 7', soort='bron', bron='kid-iwda', status='ok'),
    dict(level=16, tekst='Daarboven wereldobligaties met 2 op 7', soort='bron', bron=['kid-aggh', 'vanguard-globalbond'], status='ok'),
    dict(level=16, tekst='Goud krijgt ook 4 op 7', soort='bron', bron='kid-goud', status='ok'),
    dict(level=16, tekst='De Nasdaq-100 krijgt 5 op 7', soort='bron', bron='kid-nasdaq', status='ok'),
    dict(level=16, tekst='Je geld schommelt niet en is tot €100.000', soort='bron', bron='depositogarantie', status='ok'),
    dict(level=16, tekst="['Spaar\\u00adrekening', 'geen', '± 1%', '+0%', '+2%']", bestand='../tools/maak_levels.py', toon='Tabel 20 jaar, spaarrekening: ± 1% per jaar, slechtste jaar +0% (2021), beste jaar +2% (2008)', soort='berekening', bron='ecb-spaarrente', status='ok',
         berekening='Gemiddelde Belgische spaarrente per jaar 2006–2025 (ECB): samen ×1,15 → 0,7% per jaar → ± 1%. Laagste jaar 2021: 0,09% → +0%; hoogste jaar 2008: 2,08% → +2%. Vóór juli 2016 alleen de basisrente (zonder getrouwheidspremie).',
         reken=lambda: __import__('tabel20').per_jaar(__import__('tabel20').spaar()), verwacht=0.7, afronding=0.5),
    dict(level=16, tekst="['Obligaties', '2/7', '± 2%', '−15%', '+8%']", bestand='../tools/maak_levels.py', toon='Tabel 20 jaar, wereldobligaties: ± 2% per jaar, slechtste jaar −15% (2022), beste jaar +8% (2014)', soort='berekening', bron=['vanguard-globalbond', 'obligaties-20j'], status='verifiëren', opmerking='2016–2025 officieel (Vanguard); 2006–2015, waaronder het beste jaar 2014, komt nog uit een teruggerekende ETF-reeks (Lazy Portfolio ETF). Later nagaan met officiële jaarcijfers 2006–2015 van de Bloomberg Global Aggregate (EUR hedged).',
         berekening='2016–2025: jaarcijfers van Vanguard; 2006–2015: waarde eind van het jaar volgens Lazy Portfolio ETF. Samen 2,1% per jaar → ± 2%. Slechtste jaar 2022: −14,95% → −15%. Beste jaar 2014: 14.247,85 / 13.245,19 − 1 = +7,6% → +8%.',
         reken=lambda: __import__('tabel20').per_jaar(__import__('tabel20').obligaties()), verwacht=2.1, afronding=0.5),
    dict(level=16, tekst="['Aandelen', '4/7', '± 9%', '−38%', '+31%']", bestand='../tools/maak_levels.py', toon='Tabel 20 jaar, wereldaandelen: ± 9% per jaar, slechtste jaar −38% (2008), beste jaar +31% (2021)', soort='berekening', bron='msci-maandstanden', status='ok',
         berekening='MSCI World in euro, netto: eindstand 2025 / eindstand 2005 = ×5,15 → 8,5% per jaar → ± 9%. Slechtste jaar 2008: −37,6% → −38%. Beste jaar 2021: +31,1% → +31%.',
         reken=lambda: __import__('tabel20').per_jaar(__import__('tabel20').aandelen()), verwacht=8.54, afronding=0.1),
    dict(level=16, tekst="['Goud', '4/7', '± 11%', '−31%', '+48%']", bestand='../tools/maak_levels.py', toon='Tabel 20 jaar, goud: ± 11% per jaar, slechtste jaar −31% (2013), beste jaar +48% (2025)', soort='berekening', bron='icaria-eur', status='ok',
         berekening='Goud in euro per jaar 2006–2025 (Icaria): samen ×8,55 → 11,3% per jaar → ± 11%. Slechtste jaar 2013: −30,5% → −31%. Beste jaar 2025: +48,0%.',
         reken=lambda: __import__('tabel20').per_jaar(__import__('tabel20').goud()), verwacht=11.33, afronding=0.1),
    dict(level=16, tekst="['Nasdaq-100', '5/7', '± 16%', '−38%', '+50%']", bestand='../tools/maak_levels.py', toon='Tabel 20 jaar, Nasdaq-100: ± 16% per jaar, slechtste jaar −38% (2008), beste jaar +50% (2023)', soort='berekening', bron=['invesco-qqq', 'sec-qqq', 'ecb-eurusd'], status='ok',
         berekening='Totaalrendement in dollar: 2015–2025 van Invesco (index), 2006–2014 koersverandering + dividendrendement × (1 + koersverandering) uit het SEC-prospectus, bv. 2008: −41,89 + 0,93 × 0,581 = −41,35%. Naar euro: × (koers euro-dollar vorig jaareinde / dit jaareinde): 2008 (1 − 0,4135) × 1,4721 / 1,3917 − 1 = −38,0% → −38%. Beste jaar 2023: 1,5513 × 1,0666 / 1,105 − 1 = +49,7% → +50%. Samen 2006–2025 15,8% per jaar → ± 16%.',
         reken=lambda: __import__('tabel20').per_jaar(__import__('tabel20').nasdaq()), verwacht=15.78, afronding=0.1),
    dict(level=16, tekst="['Bitcoin*', '6/7', '± 69%', '−72%', '+1.102%']", bestand='../tools/maak_levels.py', toon='Tabel, bitcoin 2016–2025: ± 69% per jaar, slechtste jaar −72% (2018), beste jaar +1.102% (2017)', soort='berekening', bron=['bitcoin-historiek', 'bitcoin-2017', 'ecb-eurusd'], status='ok',
         berekening='Eind 2015 ongeveer € 395, eind 2025 ongeveer € 74.500: (74.500 / 395)^(1/10) − 1 = 69% per jaar. Slechtste jaar 2018: −72,1% in euro. Beste jaar 2017: $ 998,33 / 1,0541 = € 947 → $ 13.657,23 / 1,1993 = € 11.388 → +1.102%. Bitcoin bestaat geen 20 jaar.',
         reken=lambda: __import__('tabel20').bitcoin_beste(), verwacht=1102, afronding=1),
    dict(level=16, tekst="'bitcoin (2016–2025): ± 69% per jaar, beste jaar +1.102%, ver buiten de grafiek'", bestand='../tools/maak_levels.py', toon='Puntenwolk: verschil beste − slechtste jaar tegenover opbrengst per jaar (sparen 2/1, obligaties 23/2, aandelen 69/9, goud 79/11, Nasdaq-100 88/16)', soort='berekening', bron=['rekenvoorbeeld'], status='ok',
         berekening='Zelfde cijfers als de tabel: verschil beste − slechtste jaar in procentpunt: sparen 2,1 − 0,1 = 2; obligaties 7,6 + 15,0 = 23; aandelen 31,1 + 37,6 = 69; goud 48,0 + 30,5 = 79; Nasdaq-100 49,7 + 38,0 = 88.',
         reken=lambda: (lambda t: t.beste(t.nasdaq())[1] - t.slechtste(t.nasdaq())[1])(__import__('tabel20')), verwacht=88, afronding=1),
    dict(level=16, tekst='van meer dan 70 procent verlies tot jaren waarin de prijs verdubbelde', soort='bron', bron='bitcoin-historiek', status='ok',
         berekening='2018 ongeveer −72% in euro; in 2019, 2020, 2023 en 2024 meer dan verdubbeld of bijna.'),
    # ---------- Eindtest ----------
    dict(level='eindtest', tekst='Je kan dus minder kopen, ongeveer 3% minder', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='1,01 / 1,04 − 1 = −2,9% → ongeveer 3% minder.', reken=lambda: (1 - 1.01 / 1.04) * 100, verwacht=3, afronding=1),
    dict(level='eindtest', tekst='Na 10 jaar kan je er nog kopen wat vandaag ongeveer €82 kost', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='100 / 1,02¹⁰ = 82,03 euro; je bent dus ongeveer € 18 kwijt → juiste antwoord ‘ongeveer €20’.', reken=lambda: 100 / 1.02 ** 10, verwacht=82, afronding=1),
    dict(level='eindtest', tekst='Ongeveer +2%', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='Juiste antwoord: 1,03 / 1,01 − 1 = +1,98% → ongeveer +2%.', reken=lambda: (1.03 / 1.01 - 1) * 100, verwacht=2, afronding=1),
    dict(level='eindtest', tekst='na 20 jaar kan je ongeveer een vijfde minder kopen', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='0,99²⁰ = 0,818 → 18% minder, ongeveer een vijfde (20%).', reken=lambda: (1 - 0.99 ** 20) * 100, verwacht=18, afronding=1),
    dict(level='eindtest', tekst='Na 30 jaar heb je ongeveer €761', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='100 × 1,07³⁰ = 761,23 euro; zonder rente op rente 100 + 30 × 7 = 310 euro.', reken=lambda: 100 * 1.07 ** 30, verwacht=761, afronding=1),
    dict(level='eindtest', tekst='10 jaar extra aan 7% verdubbelt het bedrag ongeveer', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='Sara 50 jaar, Tom 40 jaar: 1,07⁵⁰ / 1,07⁴⁰ = 1,07¹⁰ = 1,97 → ongeveer dubbel zoveel.', reken=lambda: 1.07 ** 10, verwacht=2, afronding=0.1),
    dict(level='eindtest', tekst='Volgens een jaarlijks onderzoek van de Zwitserse bank UBS ongeveer 5% per jaar reële groei', soort='bron', bron='ubs-yearbook-2025', status='ok',
         berekening='5,2% per jaar boven de inflatie → ongeveer 5%.'),
    dict(level='eindtest', tekst='Van €100 naar €50 is −50%; van €50 terug naar €100 is +100%', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='100 / 50 − 1 = +100%.', reken=lambda: (100 / 50 - 1) * 100, verwacht=100, afronding=1),
    dict(level='eindtest', tekst='Ze deed er meer dan 30 jaar over om die top terug te halen', soort='bron', bron='nikkei-2024', status='ok', berekening='34 jaar en 2 maanden → meer dan 30 jaar.'),
    dict(level='eindtest', tekst='In IMIE is het aandeel van de VS iets kleiner, ongeveer 63%', soort='bron', bron='msci-acwi-imi-landen', status='ok'),
    dict(level='eindtest', tekst='Bitcoin verloor in het verleden meerdere keren meer dan 70% en steeg daarna weer sterk', soort='bron', bron='bitcoin-historiek', status='ok'),
    dict(level='eindtest', tekst='Dat er maximaal 21 miljoen bitcoins bestaan', soort='bron', bron='bitcoin-whitepaper', status='ok'),
    dict(level='eindtest', tekst='Dat is duur: 15% van elke aankoop gaat naar kosten', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='3 / 20 = 0,15 → 15%.', reken=lambda: 3 / 20 * 100, verwacht=15, afronding=1),
    dict(level='eindtest', tekst='€70, want 30% roerende voorheffing gaat naar de overheid', soort='berekening', bron='wikifin-rv', status='ok',
         berekening='100 − 30% × 100 = 70 euro.', reken=lambda: 100 * 0.7, verwacht=70, afronding=1),
    dict(level='eindtest', tekst='Met de lage kosten wordt het ongeveer €37.300, met de hoge ongeveer €29.200', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='10.000 × 1,068²⁰ = 37.276 → ongeveer 37.300; 10.000 × 1,055²⁰ = 29.178 → ongeveer 29.200; verschil 8.098 → juiste antwoord ‘ongeveer €8.000’.',
         reken=lambda: 10000 * 1.068 ** 20 - 10000 * 1.055 ** 20, verwacht=8000, afronding=200),
    dict(level='eindtest', tekst='2 / 400 = 0,5%', soort='berekening', bron='rekenvoorbeeld', status='ok', berekening='2 / 400 = 0,005 → 0,5%.', reken=lambda: 2 / 400 * 100, verwacht=0.5, afronding=0.1),
    dict(level='eindtest', tekst='Niets, want de eerste €10.000 winst per jaar is vrijgesteld', soort='bron', bron='fod-meerwaardebelasting', status='ok'),
    dict(level='eindtest', tekst='De meerwaardebelasting is 10% op winst boven de vrijstelling van €10.000 per jaar', soort='bron', bron='fod-meerwaardebelasting', status='ok'),
    dict(level='eindtest', tekst='deed in de VS ongeveer 9 op de 10 het slechter. In Europa is het beeld gelijkaardig', soort='bron', bron=['spiva-us-2025', 'spiva-europe-2025'], status='ok',
         berekening='VS, 15 jaar: 89,93% minder goed dan de index → ongeveer 9 op de 10.'),
    dict(level='eindtest', tekst='2% per week is meer dan 100% per jaar', soort='berekening', bron='rekenvoorbeeld', status='ok',
         berekening='1,02⁵² − 1 = 180% → meer dan 100%.', reken=lambda: (1.02 ** 52 - 1) * 100, verwacht=180, afronding=1),
]
