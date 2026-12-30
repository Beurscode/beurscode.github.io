-- Feedbackknop: spelers melden kort een probleem of idee, met de plaats in de app erbij.
-- Uitvoeren in Supabase › SQL Editor (na schema.sql en statistieken.sql). Veilig om opnieuw te draaien.
-- Spelers kunnen melden en enkel hun eigen meldingen zien. De beheerder leest ze in de app (Ik › Beheer › Feedback)
-- en in Looker Studio (dashboard.feedback). Elk half uur krijgt de beheerder een seintje als er nieuwe zijn.

create table if not exists public.feedback (
  id          uuid primary key default gen_random_uuid(),
  uid         text unique check (length(uid) <= 40),          -- unieke id van het toestel: niets dubbel bij opnieuw versturen
  speler      uuid references auth.users(id) on delete set null,
  tijd        timestamptz not null default now(),
  soort       text not null check (soort in ('tekst', 'werkt_niet', 'geluid', 'te_moeilijk', 'te_makkelijk', 'idee')),
  tekst       text check (length(tekst) <= 200),
  plaats      text check (length(plaats) <= 120),               -- bv. 'L3 · blok2 · zin l3-b2-1' of 'L3 · vraag B4'
  scherm      text check (length(scherm) <= 40),
  level       int,
  onderdeel   text check (length(onderdeel) <= 30),
  zin         text check (length(zin) <= 40),
  vraag       text check (length(vraag) <= 40),
  versie      text check (length(versie) <= 16),
  toestel     text check (length(toestel) <= 12),
  os          text check (length(os) <= 20),
  browser     text check (length(browser) <= 20),
  kleur       text check (kleur in ('licht', 'donker')),
  bezoek      text check (length(bezoek) <= 40),
  opgelost    boolean not null default false,
  opgelost_op timestamptz,
  gemeld      boolean not null default false                    -- de beheerder kreeg er al een seintje over
);
create index if not exists feedback_tijd on public.feedback (tijd desc);

-- Hoogstens 30 meldingen per speler per dag; de servertijd telt.
create or replace function public.feedback_controle()
returns trigger language plpgsql security definer set search_path = public as $$
begin
  new.tijd := now(); new.opgelost := false; new.opgelost_op := null; new.gemeld := false;
  if (select count(*) from public.feedback where speler = new.speler and tijd > now() - interval '1 day') >= 30 then return null; end if;
  return new;
end $$;
drop trigger if exists feedback_controle on public.feedback;
create trigger feedback_controle before insert on public.feedback for each row execute function public.feedback_controle();

alter table public.feedback enable row level security;
drop policy if exists feedback_melden on public.feedback;
create policy feedback_melden on public.feedback for insert to authenticated with check (speler = auth.uid());
drop policy if exists feedback_beheer_lezen on public.feedback;
create policy feedback_beheer_lezen on public.feedback for select to authenticated using (public.is_beheerder() or speler = auth.uid());  -- eigen meldingen: nodig om dubbels stil te negeren
drop policy if exists feedback_beheer_bijwerken on public.feedback;
create policy feedback_beheer_bijwerken on public.feedback for update to authenticated using (public.is_beheerder()) with check (public.is_beheerder());
revoke all on public.feedback from anon;
grant insert, select on public.feedback to authenticated;
grant update (opgelost, opgelost_op) on public.feedback to authenticated;
grant select, update on public.feedback to service_role;   -- voor het seintje aan de beheerder
grant select (id, rol) on public.profielen to service_role; -- wie de beheerder is

-- Looker Studio
create or replace view dashboard.feedback as
select f.tijd at time zone 'Europe/Brussels' as tijd, dashboard.schuilnaam(f.speler) as speler,
       f.soort, f.tekst, f.plaats, f.scherm, f.level, f.onderdeel, f.zin, f.vraag,
       f.versie, f.toestel, f.os, f.browser, f.kleur, f.opgelost
from public.feedback f;
-- Per plaats en soort: waar komen de meeste meldingen vandaan?
create or replace view dashboard.feedback_per_plaats as
select coalesce(case when f.level = 17 then 'Eindtest' when f.level > 100 then 'Bonus ' || (f.level - 100) when f.level is not null then 'L' || f.level end, f.scherm, 'app') as plaats_groep,
       f.level, f.onderdeel, f.soort, count(*) as meldingen, count(distinct f.speler) as spelers,
       count(*) filter (where not f.opgelost) as open, max(f.tijd) at time zone 'Europe/Brussels' as laatste
from public.feedback f
group by 1, 2, 3, 4;
do $$ begin
  if exists (select from pg_roles where rolname = 'dashboard_lezer') then
    grant select on dashboard.feedback, dashboard.feedback_per_plaats to dashboard_lezer;
  end if;
end $$;

-- Na 12 maanden: de melding blijft, maar is niet meer aan een speler gekoppeld (tools/opruimen.py, dagelijks).
-- Wordt een account gewist, dan gebeurt dat meteen (on delete set null).
create or replace function public.anonimiseer_feedback(p_dagen int default 365)
returns int language sql security definer set search_path = public as $$
  with r as (update public.feedback set speler = null, bezoek = null where speler is not null and tijd < now() - make_interval(days => p_dagen) returning 1)
  select count(*)::int from r;
$$;
revoke all on function public.anonimiseer_feedback(int) from public, anon, authenticated;
grant execute on function public.anonimiseer_feedback(int) to service_role;
