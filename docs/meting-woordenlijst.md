# Gebruiksmeting: woordenlijst

Dit document beschrijft wat Beurscode meet als `METING_UITGEBREID` in `app/js/config.js` op `true` staat. Het beschrijft ook waarom: elke meting beantwoordt een van de tien vragen hieronder. Wat geen vraag beantwoordt, meten we niet.

**De tien vragen**
1. Bezoeken: wanneer, hoe vaak open en toe, hoe lang actief.
2. Schermen: welke, hoe lang, in welke volgorde, waar men vertrekt.
3. Levels: gestart, hervat, gestopt (waar), afgewerkt, actieve duur, tijd per onderdeel, terugbladeren, overslaan, stem.
4. Vragen: antwoordtijd, gekozen antwoord, juist of fout, pogingen, herhaling.
5. Animaties, simulaties en spelletjes: gestart, uitgespeeld, keuzes.
6. De trechter, van gezinslink tot rapport.
7. Terugkeer: na 1, 7 en 30 dagen, pauzes en stilgevallen spelers.
8. Meldingen en mails.
9. Fouten.
10. Techniek: versie, toestel, besturingssysteem, browser, scherm, laadtijd.

## Hoe er gemeten wordt

- **Eerst op het toestel, dan in groepjes.** Elke gebeurtenis komt eerst in een wachtrij op het toestel, met hoogstens 400 items. Ze wordt verstuurd in groepjes van 50: elke minuut, bij het verlaten van de app en zodra er weer internet is. Wat na 14 dagen nog niet verstuurd kon worden, valt weg.
- **Niets dubbel.** Elke gebeurtenis en elk antwoord krijgt een unieke id (`uid`). De databank negeert een tweede exemplaar.
- **Twee tijden.** `tijd` is de tijd van de server. `tijd_toestel` is de tijd van het toestel, die de databank weggooit als ze onmogelijk is.
- **Hartslag.** Elke 15 seconden werkt de app de actieve tijd van het bezoek bij en bewaart ze op het toestel. Stopt een iPhone de app plots, dan gaat er hoogstens 15 seconden verloren. Dat stuk wordt de volgende keer meegestuurd.
- **Actieve tijd** telt alleen als de app in beeld is. Tijd op de achtergrond of met een vergrendeld scherm telt niet. Na 30 minuten afwezigheid begint een nieuw bezoek.
- **Nooit vertragen.** Fouten in de meting worden stil opgevangen. Versturen gebeurt op de achtergrond.
- **De databank weigert de rest.** Elke gebeurtenis staat in `meting_lijst`, met de velden die ze mag hebben. Een onbekende gebeurtenis, een onbekend veld of meer dan 1.500 bytes laat de databank stil wegvallen. Ze laat er ook hoogstens 3.000 per speler per dag toe, en zonder account hoogstens 300 per minuut voor iedereen samen.
- **Test en beheer apart.** De beheerder en accounts met het vinkje "testaccount" (in Beheer) staan niet in de overzichten.

## Gebeurtenissen (tabel `gebeurtenissen`)

Elke rij heeft ook: `speler`, `level`, `bezoek`, `versie`, `toestel`, `os`, `browser`, `scherm_klasse`, `online`, `beginscherm`, `tijd` en `tijd_toestel`.

| Gebeurtenis | Wanneer | Velden in `waarde` | Vraag |
|---|---|---|---|
| `app_geopend` | De app is geladen en de speler is ingelogd | `laadtijd_ms`, `beginscherm`, `stem_aan`, `kleurmodus` (licht of donker) | 1, 10 |
| `link_geopend` | Een gezinslink wordt geopend (ook zonder account) | `code` (wordt na 12 maanden gewist) | 6 |
| `account_gemaakt` | Een kind- of ouderaccount is aangemaakt | `rol` (kind of ouder) | 6 |
| `beginscherm_eerst` | De app wordt voor het eerst vanaf het beginscherm geopend | – | 6 |
| `level_gestart` | Een level start | `hervat` (verdergegaan waar de speler zat) | 3 |
| `level_gestopt` | De speler stopt met het kruisje | `onderdeel`, `actief_s` (ook in kolom `stap`) | 3 |
| `level_afgewerkt` | De badge verschijnt | `duur_s`, `actief_s`, `herhalingen`, `stem_aan`, `stem_wissels`, `terug`, `vooruit`, `overslaan`, `onderdelen` (seconden per onderdeel) | 3 |
| `animatie` | Een beeld of animatie verdwijnt | `beeld` (soort beeld), `volledig` (minstens 4 s getoond), `duur_s` | 5 |
| `sim_gestart` | Een simulatie verschijnt voor het eerst in dat level | `sim` | 5 |
| `sim_klaar` | De speler gaat verder na de simulatie | `sim`, `keuzes` (vaste sleutels van de reacties, bv. dividend of failliet), `duur_s` | 5 |
| `getal_ontcijferd` | Het wiel staat op het juiste getal | `duur_s` | 5 |
| `eindtest_poging` | Na de 20 vragen | `score`, `geslaagd`, `duur_s` | 3, 6 |
| `kluis_geopend` | Het bedrag verschijnt in de kluis | – | 6 |
| `bonus_verdeeld` | Het startkapitaal is verdeeld | `beleggingen` (aantal) | 6 |
| `rapport_bekeken` | Het rapport bij Beleg je startkapitaal wordt getoond | – | 6, 8 |
| `melding_aangezet` | Seintjes aangezet | – | 8 |
| `melding_geweigerd` | Toestemming voor seintjes geweigerd | – | 8 |
| `melding_uitgezet` | Seintjes uitgezet | – | 8 |
| `melding_aangetikt` | De app werd geopend door op een seintje te tikken | – | 8 |
| `level_verder` | Een speler heropent een level waar hij al aan bezig was | `keuze` (verder, opnieuw of weg: ernaast getikt), `dagen` sinds de vorige keer, `onderdeel` waar hij zat | 3 |
| `rondleiding` | De rondleiding met pijlen sluit | `deel` (thuis of level), `hoe` (klaar of overgeslagen), `stap` (0 = de aankondiging), `stappen`, `gevraagd` (zelf gestart via Ik) | 2 |
| `knop` | Een tik op een knop zonder eigen gebeurtenis | `knop`: `stem_aan`, `stem_uit`, `melden_open`, `melden_gesloten` (zonder te versturen), `start_kind`, `start_ouder` (keuze op het startscherm van de gezinslink), `kennis_terug` (een stap terug in de kennismaking), `volgend_level`, `pauze_nemen`, `toch_verder`, `ik_naam`, `ik_uiterlijk`, `ik_uitleg`, `ik_kaartje`, `privacy`, `over`, `uitloggen` | 2, 3 |
| `tevreden` | Antwoord op de smileyvraag, na level 2, level 9 en de eindtest (`level` = 2, 9 of 17); overslaan meten we niet | `score` (1 = niet zo, 5 = super) | tevredenheid |
| `fout` | Een fout in de app, een mislukte database-oproep, een ontbrekende opname of een trage start (meer dan 5 s) | `soort` (js, db, audio, traag), `bericht`, `bron` (bestand:regel), `pagina`, `scherm`, `id` (van de opname), `ms` | 9 |

Verstuurde pushmeldingen en mails staan al in `bonus_meldingen`, met de soorten `herinnering`, `push_rapport`, `maandrapport` en `daling10`. Van mails meten we enkel of ze verstuurd zijn. Er zijn geen volgpixels.

## Bezoeken (tabel `bezoeken`, één rij per bezoek)

| Veld | Betekenis | Vraag |
|---|---|---|
| `id` | Willekeurige id van het bezoek | 1 |
| `begin_toestel`, `laatst_toestel` / `begin_server`, `laatst_server` | Begin en laatste activiteit (toestel en server) | 1 |
| `actief_s` | Seconden in beeld (kan enkel groeien) | 1 |
| `keer_open` | Hoe vaak de app in dit bezoek opnieuw in beeld kwam | 1 |
| `schermen` | Lijst van [vaste schermnaam, actieve ms], in volgorde | 2 |
| `laatste_scherm` | Waar het bezoek eindigde | 2 |
| `laadtijd_ms`, `versie`, `toestel`, `os`, `browser`, `scherm_klasse`, `beginscherm` | Techniek, in grove klassen | 10 |

Schermnamen zijn altijd vaste namen en nooit tekst van de speler. Voorbeelden: `leerpad`, `kluis`, `ik`, `beheer`, `login`, `kaartje`, `eindtest-vragen`, `beleg-rapport` en `L3-vragen` (level 3, onderdeel vragen). De onderdelen van een level zijn `start`, `opwarmer` of `terugblik`, `blok1` en volgende, `simulatie`, `vragen`, `afsluiting` en `getal`.

## Antwoorden (tabel `antwoorden`, bestond al)

Nieuw: `duur_ms` (antwoordtijd in actieve tijd, van de vraag tot "Controleer"), `poging` (de hoeveelste keer de vraag gesteld werd) en `uid`. Het gekozen antwoord en juist of fout stonden er al. Zo is er geen aparte gebeurtenis nodig en staat niets dubbel. Dit beantwoordt vraag 4.

## Feedback (tabel `feedback`, één rij per melding)

Komt van de feedbackknop (het ballonnetje rechtsboven, op elk scherm). Werkt ook als de uitgebreide meting uit staat.

- `soort`: `tekst`, `werkt_niet`, `geluid`, `te_moeilijk`, `te_makkelijk` of `idee`.
- `tekst`: de korte uitleg van de speler, hoogstens 200 tekens, mag leeg zijn. Dit is de enige vrije tekst die bewaard wordt.
- `plaats`: leesbare plaats, bv. `L3 · blok2 · zin l3-b2-1`, `L3 · vragen · vraag B4`, `Eindtest · vragen · vraag E12` of een schermnaam zoals `kluis`.
- `scherm`, `level`, `onderdeel`, `zin`, `vraag`: dezelfde plaats, per veld. Bij een simulatie staat ook het soort simulatie in `plaats`.
- `versie`, `toestel`, `os`, `browser`, `kleur` (licht of donker), `bezoek`: om een fout na te spelen.
- `opgelost`, `opgelost_op`: de beheerder zet dit in Ik › Beheer › Feedback.
- `gemeld`: de beheerder kreeg er al een seintje over (pushmelding, anders een mail naar het adres van Beurscode), via `tools/feedback_melding.py` elk half uur.
- Hoogstens 30 meldingen per speler per dag. Zonder internet wacht de melding en gaat ze later mee, zonder dubbels (`uid`).

## Wat we bewust niet meten

Geen IP-adres, locatie, advertentie-id, schermopnames, toetsaanslagen, vrije tekst (behalve de uitleg bij een feedbackmelding), wachtwoorden, namen of e-mailadressen. Geen externe trackers. Geen exacte toestelversie of vingerafdruk, enkel grove klassen. Geen gegevens van mails behalve of ze verstuurd zijn.

## Bewaren

- Na 12 maanden maakt de dagelijkse taak (`tools/opruimen.py`) alles anoniem:
  - in `gebeurtenissen` verdwijnen `speler`, `sessie`, `bezoek` en de code van een gezinslink;
  - in `bezoeken` verdwijnt `speler`.
  - in `feedback` verdwijnen `speler` en `bezoek`; de melding zelf blijft.
- Bij het wissen van een account gebeurt hetzelfde meteen: de databank maakt de koppeling leeg, en de bezoek-id in de gebeurtenissen verdwijnt ook. De antwoorden blijven, zonder speler.
- Er wordt niets gewist, ook niet na 12 maanden: alleen de koppeling met de speler verdwijnt.
- **Testfase:** de overzichten tonen de voornaam met 4 tekens erachter, bv. "Lotte · 3fa2", zodat feedback van een speler met de cijfers te vergelijken is. Enkel de beheerder ziet de overzichten. Bij de echte lancering voer je dit uit in de SQL Editor: `update meting_intern.instellingen set namen_tonen = false;`. Daarna staat er enkel een schuilnaam, berekend met een geheime waarde in de databank (`meting_intern.geheim`) en niet met een vaste tekst uit de openbare code.
- Fouten waar de app niets aan kan doen, zoals een opname of database-oproep die mislukt omdat er geen internet is, worden niet bewaard.

## Opslag (schatting)

Per speler in het eerste jaar:

| Tabel | Rijen | Grootte |
|---|---|---|
| `gebeurtenissen` | ± 300 | ± 135 kB |
| `bezoeken` | ± 60 | ± 80 kB |
| `antwoorden` | ± 250 | ± 60 kB |
| **Samen** | | **± 0,3 MB per speler** |

| Spelers | Per jaar |
|---|---|
| 10 | ± 3 MB |
| 100 | ± 30 MB |
| 1.000 | ± 300 MB |

Indexen zijn meegerekend. De gratis versie van Supabase heeft 500 MB. Voorlopig wissen we niets. Pas bij veel spelers moet je beslissen of oude, anonieme gegevens samengevat of gewist worden.

## Instellingen van de speler

Staan in `profielen` en dus altijd bewaard, ook zonder uitgebreide meting: de coach (`begeleider`: vrouw of man), de naam die de speler de coach gaf (`begeleider_naam`), het kleurthema (`thema`) en het niveau. Stem aan of uit en licht of donker staan enkel op het toestel; de uitgebreide meting stuurt ze mee bij `app_geopend`. Alles samen staat per speler in `dashboard.spelersprofiel` (kolommen `begeleider`, `coach_naam`, `thema`, `niveau`, `stem_aan`, `kleurmodus`).
