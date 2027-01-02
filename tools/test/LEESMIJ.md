# Testscripts

Lokale tests met een nagebootste Supabase (geen echte gegevens, geen sleutels). Verwachten de repo in `/home/claude/beleggingsapp`
en Google Chrome in `/usr/bin/google-chrome` (Playwright).

- `aap.py`: aaptest (willekeurig tikken) of een scenario. Bv. `START=level LEVEL=3 ACTIES=300 python3 aap.py`,
  of `START=level LEVEL=3 SCENARIO=s_feedback.py PROFROL=beheerder python3 aap.py`. Screenshots in `aap/<naam>/`.
  Opties: START (thuis|level|eindtest|ik), LEVEL, AF, PROFROL, ROL, VW/VH, KLEUR, METING, RONDLEIDING, NIEUW (nog geen kennismaking), DUMP, NAAM.
- `aap_reeks.sh lijst.txt`: meerdere aaptesten, 4 tegelijk (bv. `fb_reeks.txt`).
- `run_level.py N`, `run_eindtest.py`, `run_uitnodiging.py`, `run_bonus.py`: één level, de eindtest, de gezinslink, het bonuslevel.
- `s_puntjes.py`, `s_kijk.py`: de aandachtslogica in de lessen (puntjes, gouden randje, Verder).
- `s_spring.py`: wie op Verder tikt terwijl de begeleider nog praat, mist geen enkel beeld (START=thuis LEVEL=13 AF=16).
- `s_simstem.py`: een filmpje in een simulatie wacht op de begeleider en onderbreekt hem niet (level 5 en 9). `s_wielstart.py`: het wiel begint nooit vlak bij het nieuwe getal.
- `s_rustig.py`: een rustige speler met de stem aan, op echte snelheid. Meldt een zin die afgekapt wordt, tekst die te snel volgt op een animatie, en vastlopen.
- `s_licht.py`: 'Start' en 'Verder' na een antwoord lichten op, met de stem aan, uit en tijdens het praten uitgezet. `s_schuif.py`: lange tekst staat stil en schuift in rustige stappen (met de echte stemmen van `gh-pages`).
- `s_uitnodigingsmail.py`: de uitnodigingsmail lezen, klaarzetten, tegenhouden en opnieuw versturen (START=ik PROFROL=beheerder).
- `s_tevreden.py`: de smileyvraag.
- `run_inloggen.py`: inloggen met naam of e-mail, uitloggen op één toestel, geen verbinding.
- `zaai30.py`, `run_cijfers.py`: het dashboard (`app/cijfers`) met 30 verzonnen spelers uit een lokale Postgres (zie docs/cijferpagina.md).
- `stub.sql`, `rls.sql`: lokale Postgres-test van de SQL-bestanden (rollen en auth nagebootst).
