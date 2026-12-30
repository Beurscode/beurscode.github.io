# Doorgeefluik voor feedback

App → databank → privé-repo `Beurscode/feedback` (kaartjes) → Claude stelt een oplossing voor → de beheerder zegt ja → oplossing online → kaartje sluiten → melding staat in de app op 'opgelost'.

Eenmalig:
1. Maak op GitHub een **private** repo `feedback` onder Beurscode, met een README, en geef Claude er toegang toe.
2. Voer `supabase/feedback_doorgeefluik.sql` uit in Supabase › SQL Editor.
3. Voer daarna in een nieuwe query uit: `select meting_intern.nieuwe_feedbackcode();`. Kopieer de code.
4. Bewaar ze in de repo `feedback` › Settings › Secrets and variables › Actions als `FEEDBACK_CODE`. Nooit in een chat zetten.
5. De bestanden uit `tools/feedback_repo/` komen in die repo.

De taak loopt om de 3 uur, en ook telkens een kaartje gesloten wordt. Code gelekt? Voer stap 3 opnieuw uit: de oude code vervalt meteen.
De code geeft enkel toegang tot meldingen (met ouder/kind en basis/verdieping), nooit tot namen, leeftijden of andere tabellen.
