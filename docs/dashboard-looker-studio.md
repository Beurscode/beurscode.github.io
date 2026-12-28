# Dashboard in Looker Studio

## 1. Databank klaarzetten (één keer)
1. Supabase › SQL Editor › New query: plak `supabase/statistieken.sql` en klik Run.
2. Nieuwe query, met je eigen sterk wachtwoord (bewaar het enkel in je wachtwoordbeheerder):
   `alter role dashboard_lezer with password 'jouw-sterk-wachtwoord';` → Run.
3. Supabase › Connect (bovenaan) › Session pooler: noteer host (bv. aws-0-eu-central-1.pooler.supabase.com) en poort (5432).

## 2. Looker Studio koppelen
1. lookerstudio.google.com › Maken › Gegevensbron › PostgreSQL.
2. Host: de host van stap 1.3 · Poort: 5432 · Database: postgres
   Gebruikersnaam: dashboard_lezer.hijzhdwcoybapwswkvws · Wachtwoord: dat van stap 1.2 · SSL inschakelen: aan.
3. Verifiëren › kies "Aangepaste query" en plak bv. `select * from dashboard.levels` › Koppelen.
4. Herhaal voor elk overzicht (één gegevensbron per overzicht).
5. Bij elke gegevensbron: Gegevensversheid › 1 uur.

## 3. Overzichten (schema dashboard, zonder namen of e-mailadressen)
| Overzicht | Wat erin staat | Voorstel grafiek |
|---|---|---|
| dashboard.dagelijks | per dag: actieve spelers, sessies, afgewerkte levels, geopende gezinslinks, fouten | tijdreeks + scorekaarten |
| dashboard.levels | per level: gestart, afgewerkt, keer gestopt, mediane duur (min), % basis juist, spelers met herhaling | staafdiagram gestart/afgewerkt; tabel duur |
| dashboard.stopplaatsen | per level en stap: hoe vaak iemand stopte | tabel of heatmap |
| dashboard.vragen | per vraag: aantal antwoorden en % juist | tabel, oplopend op % juist |
| dashboard.eindtest | per dag: pogingen, geslaagd, gemiddelde score | tijdreeks |
| dashboard.bonus | per belegging: aantal spelers, gemiddeld en totaal bedrag | taart- of staafdiagram |
| dashboard.gezinslinks | per link: verstuurd, geopend, kinderen, ouder speelt mee | tabel |
| dashboard.toestellen | iPhone/Android/computer, al dan niet vanaf beginscherm | staafdiagram |
| dashboard.spelers | per speler (schuilnaam): niveau, soort, leeftijd, levels af, eindtest, bonus, laatst actief | tabel met filters |
| dashboard.fouten | per dag: foutmelding en aantal | tabel |

Gebeurtenissen ouder dan 12 maanden worden elke dag automatisch geanonimiseerd (niet gewist): de koppeling met de speler verdwijnt, de cijfers blijven. Ook als een account gewist wordt, blijven de gebeurtenissen, de antwoorden en de voortgang per level anoniem bestaan (tabel voortgang_anoniem); de overzichten tellen die mee.
