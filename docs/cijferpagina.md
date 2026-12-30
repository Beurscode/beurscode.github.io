# Dashboard (cijferpagina)

https://beurscode.github.io/cijfers/ toont het gebruik van de app, enkel aan de beheerder (inloggen met het beheerdersaccount).

- **Pagina's:** Overzicht, Spelers, Levels, Vragen, Gebruik, Feedback en techniek. Bovenaan: periode, kind of ouder, basis of verdieping, leeftijd, speler.
- **Bestanden** in `app/cijfers/`: `rekenen.js` (cijfers berekenen), `cijfers.js` (tonen), `cijfers.css`, `wijzigingen.json`.
- **Gegevens:** `public.cijfers_rijen(dagen)` geeft losse, compacte rijen zonder id's of e-mailadressen; `public.cijfers(lijst)` geeft overzichten uit het schema `dashboard`. Beide in `supabase/cijfers.sql`, beide enkel voor de beheerder. Een nieuwe grafiek of filter vraagt dus geen nieuwe SQL.
- **Voor en na:** zet een aanpassing die je wil volgen in `wijzigingen.json` met `tijd` (wanneer ze online stond), `wat`, en `level` met `onderdeel` (bv. `blok2`) of `vraag`. Dat bestand is openbaar: geen namen of teksten van spelers.
- **Weinig gegevens:** onder 10 antwoorden of beurten staat een cijfer grijs (`MIN` in rekenen.js). Onderscheid van een vraag vanaf 20 antwoorden.
- **Smileyvraag** (`app/js/tevreden.js`): na level 2, level 9 en de eindtest, één keer per toestel, 1 tot 5.
- **Test:** `tools/test/zaai30.py` maakt 30 verzonnen spelers voor een lokale Postgres, `run_cijfers.py` bekijkt alle pagina's.
