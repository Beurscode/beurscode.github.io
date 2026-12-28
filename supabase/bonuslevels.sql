-- Mijn startkapitaal: voortgang van de bonuslevels (101, 102, 103 …) ook in de databank bewaren.
-- Zonder dit script werkt alles ook: dan onthoudt enkel het toestel dat een bonuslevel af is.
-- Veilig om meerdere keren uit te voeren.
alter table public.voortgang drop constraint if exists voortgang_level_check;
alter table public.voortgang add constraint voortgang_level_check check (level between 0 and 17 or level between 101 and 120);
