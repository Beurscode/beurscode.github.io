# Dashboard in Looker Studio

## 1. Databank klaarzetten (één keer)
1. Ga naar Supabase › SQL Editor › New query. Plak `supabase/statistieken.sql` en klik Run.
2. Plak in een nieuwe query `supabase/meting.sql` en klik Run. Dat is de uitgebreide meting. Doe daarna hetzelfde met `supabase/feedback.sql` (de feedbackknop). Alle bestanden mag je opnieuw uitvoeren.
3. Maak een nieuwe query met je eigen sterk wachtwoord en klik Run. Bewaar het wachtwoord enkel in je wachtwoordbeheerder.
   `alter role dashboard_lezer with password 'jouw-sterk-wachtwoord';`
4. Ga naar Supabase › Connect (bovenaan) › Session pooler. Noteer de host (bijvoorbeeld aws-0-eu-central-1.pooler.supabase.com) en de poort (5432).
5. Zet in `app/js/config.js` `METING_UITGEBREID` op `true`, of vraag het aan Claude. Tot dan meet de app enkel wat ze al mat. Nieuwe ouders gaan akkoord via het vinkje bij het aanmaken van het account, met een link naar de privacytekst.

## 2. Looker Studio koppelen
1. Ga naar lookerstudio.google.com › Maken › Gegevensbron › PostgreSQL.
2. Vul in:
   - Host: de host uit stap 1.4
   - Poort: 5432
   - Database: postgres
   - Gebruikersnaam: dashboard_lezer.hijzhdwcoybapwswkvws
   - Wachtwoord: dat uit stap 1.3
   - SSL inschakelen: aan
3. Klik Verifiëren, kies "Aangepaste query" en plak bijvoorbeeld `select * from dashboard.week`. Klik Koppelen.
4. Herhaal dat voor elk overzicht: één gegevensbron per overzicht.
5. Zet bij elke gegevensbron Gegevensversheid op 1 uur.

De leesaccount ziet enkel het schema `dashboard`, nooit de tabellen zelf. Er staan nooit e-mailadressen in. Tijdens de testfase staat de voornaam erin, met 4 tekens erachter. Bij de lancering wordt dat een schuilnaam (zie de woordenlijst). De nieuwe overzichten laten de beheerder en testaccounts weg. Een testaccount vink je aan bij Ik › Beheer.

## 3. Overzichten

### Starten met deze vijf
| Overzicht | Wat erin staat | Voorstel grafiek |
|---|---|---|
| `dashboard.week` | Per week: actieve spelers, bezoeken, actieve uren, afgewerkte levels, nieuwe accounts, fouten (laatste 26 weken) | Tijdreeks en scorekaarten |
| `dashboard.verbeteren` | Wat eerst verbeteren: moeilijkste vragen, waar het vaakst gestopt wordt, meest voorkomende fouten | Tabel |
| `dashboard.trechter` | Van gezinslink tot rapport: aantal spelers per stap, uitval tegenover de vorige stap, dagen sinds het account | Trechter- of staafdiagram |
| `dashboard.levelgebruik` | Per level: gestart, hervat, gestopt, afgewerkt, mediane actieve duur, terugbladeren, overslaan, % stem uit | Staafdiagram en tabel |
| `dashboard.foutgroepen` | Gelijke fouten samen: soort, bericht, bron, aantal, spelers, eerste en laatste keer, versie, besturingssysteem, browser, aantal offline | Tabel, aflopend op aantal |

### Per account en per gezin
| Overzicht | Wat erin staat |
|---|---|
| `dashboard.spelersprofiel` | Eén rij per account met gezin, rol (kind, ouder, beheerder), leeftijd, niveau, coach (vrouw of man) en de naam die de speler hem of haar gaf, kleurthema, stem aan of uit en licht of donker (laatst gekend), aanmaakdatum, levels af, sterren, getallen, eindtest (geslaagd, beste score, pogingen), startkapitaal verdeeld, bezoeken, actieve minuten en dagen, laatst actief, dagen stil, % juist, seintjes aan, toestel, besturingssysteem en browser. Ook beheerder en testaccounts: filter op `telt_mee`. |
| `dashboard.gezinnen` | Per gezin: aantal kinderen, of de ouder meespeelt, gemiddeld aantal levels af, eindtest geslaagd, actieve minuten samen en of een tweede ouder het rapport krijgt |

Koppel in Looker Studio met de kolom `speler` (of `gezin`) aan elk ander overzicht, via "Gegevens samenvoegen". Zo kan je bijvoorbeeld de stopplaatsen per leeftijd of per gezin bekijken.

### Per vraag
| Vraag | Overzichten |
|---|---|
| 1. Bezoeken | `dashboard.bezoeken` (per bezoek: dag, uur en weekdag in Belgische tijd, actieve minuten, keer open, vertrokken op), `dashboard.bezoeken_per_uur` (heatmap weekdag × uur) |
| 2. Schermen | `dashboard.schermen` (keer, mediane tijd, hoe vaak vertrekpunt), `dashboard.schermovergangen` (van → naar: de volgorde), `dashboard.rondleiding` (helemaal bekeken of overgeslagen, bij welke stap), `dashboard.knoppen` (hoe vaak elke knop gebruikt wordt, per level) |
| 3. Levels | `dashboard.levelgebruik`, `dashboard.onderdelen` (mediane tijd per onderdeel), `dashboard.stopplaatsen_detail` (waar precies gestopt), `dashboard.verdergaan` (wie een level heropent: verdergegaan of opnieuw begonnen, per level en onderdeel) |
| 4. Vragen | `dashboard.vraagdetail` (% juist bij de eerste poging, mediane antwoordtijd, pogingen, herkansingen), `dashboard.gekozen_antwoorden` (welk fout antwoord het vaakst gekozen wordt) |
| 5. Animaties, simulaties, spelletjes | `dashboard.animaties`, `dashboard.simulaties`, `dashboard.simulatiekeuzes`, `dashboard.wiel` |
| 6. Trechter | `dashboard.trechter` |
| 7. Terugkeer | `dashboard.terugkeer` (% terug na 1, 7 en 30 dagen per startweek), `dashboard.dagen_tussen_bezoeken`, `dashboard.stilgevallen` (minstens 7 dagen niet actief en de eindtest nog niet gehaald) |
| 8. Meldingen en mails | `dashboard.meldingen` (per maand: aangezet, geweigerd, uitgezet, aangetikt, verstuurde pushmeldingen en mails) |
| 9. Fouten | `dashboard.foutgroepen` |
| 10. Techniek | `dashboard.techniek` (versie, toestel, besturingssysteem, browser, schermklasse, mediane laadtijd) |
| 11. Feedback | `dashboard.feedback` (één rij per melding: tijd, speler, soort, uitleg, plaats, level, onderdeel, zin of vraag, toestel, besturingssysteem, browser, licht of donker, opgelost), `dashboard.feedback_per_plaats` (aantal meldingen, spelers en open meldingen per level of scherm, onderdeel en soort) |

### Feedback koppelen aan het gebruik
- Voeg `dashboard.feedback` samen met `dashboard.spelersprofiel` op `speler`: zo zie je bij elke melding de leeftijd, het niveau en het gezin.
- Zet `dashboard.feedback_per_plaats` naast `dashboard.levelgebruik` en `dashboard.stopplaatsen_detail`: veel meldingen én veel stops op dezelfde plaats wijzen op een probleem.
- De kolom `plaats` (bv. `L3 · blok2 · zin l3-b2-1` of `L3 · vraag B4`) is dezelfde als in de app (Ik › Beheer › Feedback). Met de zin- of vraagcode vind je de tekst meteen terug in de lesteksten of de vragenbank.
- Soorten: `tekst` (tekst klopt niet), `werkt_niet`, `geluid`, `te_moeilijk` (te moeilijk of onduidelijk), `te_makkelijk` (te gemakkelijk of saai), `idee`.

### De eerste overzichten (blijven werken)
`dashboard.dagelijks`, `dashboard.levels`, `dashboard.stopplaatsen`, `dashboard.vragen`, `dashboard.eindtest`, `dashboard.bonus`, `dashboard.gezinslinks`, `dashboard.toestellen`, `dashboard.spelers` en `dashboard.fouten`. Ze tellen de beheerder en testaccounts nog mee. Gebruik `dashboard.spelers_echt` voor de spelerslijst zonder die accounts.

## 4. Bewaren
Na 12 maanden maakt de dagelijkse taak de gebruiksgegevens en de feedbackmeldingen anoniem. Ze worden niet gewist: de koppeling met de speler verdwijnt, de cijfers blijven. Bij het wissen van een account gebeurt dat meteen. Daarna staan die gegevens nog in de overzichten, zonder schuilnaam.

Let op: zodra je bij de lancering de namen uitzet, krijgt elke speler een schuilnaam die met een geheime waarde in de databank berekend wordt. Die is anders dan de schuilnaam van voor `meting.sql`.

Meer uitleg over elke gebeurtenis: `docs/meting-woordenlijst.md`.
