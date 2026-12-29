-- Gebruik meten en een dashboard in Looker Studio.
-- 1. Tabel 'gebeurtenissen': korte, vaste lijst momenten die de app zelf noteert (geen externe trackers).
--    Antwoorden en voortgang van gewiste accounts blijven anoniem bewaard (1b).
--    Na 12 maanden worden ze geanonimiseerd (niet gewist), zodat de cijfers over langere tijd blijven.
-- 2. Schema 'dashboard' met kant-en-klare overzichten ZONDER namen of e-mailadressen.
-- 3. Een aparte leesaccount 'dashboard_lezer' die enkel die overzichten kan lezen (voor Looker Studio).
-- Uitvoeren in Supabase › SQL Editor (na schema.sql, bonus.sql en uitnodigingen.sql). Veilig om opnieuw te draaien.
-- Het wachtwoord van de leesaccount staat NIET in dit bestand: zie onderaan.

-- ---------------------------------------------------------------------------
-- 1. Gebeurtenissen
-- ---------------------------------------------------------------------------
create table if not exists public.gebeurtenissen (
  id          bigint generated always as identity primary key,
  speler      uuid references auth.users(id) on delete set null,  -- leeg bij een gezinslink die nog niemand gebruikte, of na anonimiseren
  soort       text not null check (soort in ('app_geopend', 'level_gestart', 'level_gestopt', 'level_afgewerkt',
                'eindtest_poging', 'bonus_verdeeld', 'link_geopend', 'fout')),
  level       int,
  stap        int,
  waarde      jsonb check (waarde is null or pg_column_size(waarde) < 2000),
  toestel     text,              -- 'iphone', 'android', 'computer'
  beginscherm boolean,           -- app geopend vanaf het beginscherm (als app) of in de browser
  sessie      text,
  tijd        timestamptz not null default now()
);
create index if not exists gebeurtenissen_tijd on public.gebeurtenissen (tijd);
create index if not exists gebeurtenissen_speler on public.gebeurtenissen (speler, soort);

alter table public.gebeurtenissen enable row level security;
drop policy if exists gebeurtenis_eigen on public.gebeurtenissen;
create policy gebeurtenis_eigen on public.gebeurtenissen for insert to authenticated with check (speler = auth.uid());
drop policy if exists gebeurtenis_anoniem on public.gebeurtenissen;
create policy gebeurtenis_anoniem on public.gebeurtenissen for insert to anon
  with check (speler is null and soort in ('link_geopend', 'fout'));
drop policy if exists gebeurtenis_beheer on public.gebeurtenissen;
create policy gebeurtenis_beheer on public.gebeurtenissen for select using (public.is_beheerder());
grant insert on public.gebeurtenissen to anon, authenticated;
grant select on public.gebeurtenissen to authenticated;
-- Wordt een account gewist, dan blijven de gebeurtenissen bestaan, maar zonder koppeling aan die persoon.
alter table public.gebeurtenissen drop constraint if exists gebeurtenissen_speler_fkey;
alter table public.gebeurtenissen add constraint gebeurtenissen_speler_fkey
  foreign key (speler) references auth.users(id) on delete set null;

-- Anonimiseren na 12 maanden: de koppeling met de speler, de sessie en de code van een gezinslink verdwijnen.
-- Wat overblijft (soort, level, stap, duur, toestel, tijd) zegt niets meer over wie het was, en blijft bewaard.
create or replace function public.anonimiseer_gebeurtenissen(p_dagen int default 365)
returns int language plpgsql security definer set search_path = public as $$
declare n int;
begin
  update public.gebeurtenissen
     set speler = null, sessie = null, waarde = case when waarde ? 'code' then waarde - 'code' else waarde end
   where tijd < now() - make_interval(days => p_dagen) and (speler is not null or sessie is not null or waarde ? 'code');
  get diagnostics n = row_count;
  return n;
end $$;
revoke all on function public.anonimiseer_gebeurtenissen(int) from public, anon, authenticated;
grant execute on function public.anonimiseer_gebeurtenissen(int) to service_role;

-- ---------------------------------------------------------------------------
-- 1b. Antwoorden en voortgang blijven anoniem bewaard als een account gewist wordt.
-- ---------------------------------------------------------------------------
-- Antwoorden: de koppeling met de speler verdwijnt, het antwoord blijft (voor 'welke vragen zijn moeilijk').
alter table public.antwoorden alter column speler drop not null;
alter table public.antwoorden drop constraint if exists antwoorden_speler_fkey;
alter table public.antwoorden add constraint antwoorden_speler_fkey
  foreign key (speler) references public.profielen(id) on delete set null;

-- Voortgang: per level een anonieme kopie vlak voor het wissen (de tabel zelf heeft de speler nodig als sleutel).
create table if not exists public.voortgang_anoniem (
  id            bigint generated always as identity primary key,
  level         int not null,
  sterren       int,
  basis_juist   int,
  basis_totaal  int,
  extra_juist   int,
  extra_totaal  int,
  herhalingen   int,
  afgewerkt     boolean,
  afgewerkt_op  date,
  gewist_op     date not null default current_date
);
alter table public.voortgang_anoniem enable row level security;
drop policy if exists voortgang_anoniem_beheer on public.voortgang_anoniem;
create policy voortgang_anoniem_beheer on public.voortgang_anoniem for select using (public.is_beheerder());
grant select on public.voortgang_anoniem to authenticated;

create or replace function public.bewaar_voortgang_anoniem()
returns trigger language plpgsql security definer set search_path = public as $$
begin
  insert into public.voortgang_anoniem (level, sterren, basis_juist, basis_totaal, extra_juist, extra_totaal, herhalingen, afgewerkt, afgewerkt_op)
  values (old.level, old.sterren, old.basis_juist, old.basis_totaal, old.extra_juist, old.extra_totaal, old.herhalingen, old.afgewerkt, old.afgewerkt_op::date);
  return old;
end $$;
drop trigger if exists voortgang_anoniem_bewaren on public.voortgang;
create trigger voortgang_anoniem_bewaren before delete on public.voortgang
  for each row execute function public.bewaar_voortgang_anoniem();

-- ---------------------------------------------------------------------------
-- 2. Overzichten voor het dashboard (zonder namen of e-mailadressen)
-- ---------------------------------------------------------------------------
create schema if not exists dashboard;

-- Een korte, vaste schuilnaam per speler (8 tekens), zodat je spelers kan volgen zonder te weten wie het is.
-- Sinds meting.sql gebruikt de schuilnaam een geheime waarde in de databank; die versie blijft dan staan.
do $do$ begin
  if to_regclass('meting_intern.geheim') is null then
    execute $f$ create or replace function dashboard.schuilnaam(id uuid) returns text language sql immutable as $$
      select left(md5(id::text || 'kraak-de-kluis'), 8);
    $$ $f$;
  end if;
end $do$;

create or replace view dashboard.spelers as
select dashboard.schuilnaam(p.id) as speler,
       p.niveau,
       case when g.ouder then 'ouder' when g.speler is not null then 'kind (gezinslink)' when p.rol = 'beheerder' then 'beheerder' else 'speler' end as soort,
       extract(year from now())::int - nullif(u.raw_user_meta_data ->> 'geboortejaar', '')::int as leeftijd,
       p.aangemaakt::date as aangemaakt,
       (select count(*) from public.voortgang v where v.speler = p.id and v.afgewerkt and v.level between 1 and 16) as levels_af,
       exists (select 1 from public.voortgang v where v.speler = p.id and v.level = 17 and v.afgewerkt) as eindtest_geslaagd,
       exists (select 1 from public.bonus_portefeuille b where b.speler = p.id) as bonus_verdeeld,
       (select max(e.tijd)::date from public.gebeurtenissen e where e.speler = p.id) as laatst_actief,
       (select e.toestel from public.gebeurtenissen e where e.speler = p.id and e.toestel is not null order by e.tijd desc limit 1) as toestel
from public.profielen p
join auth.users u on u.id = p.id
left join public.gezin_leden g on g.speler = p.id;

create or replace view dashboard.dagelijks as
select tijd::date as dag,
       count(distinct speler) filter (where speler is not null) as actieve_spelers,
       count(distinct sessie) as sessies,
       count(*) filter (where soort = 'level_afgewerkt') as levels_afgewerkt,
       count(*) filter (where soort = 'link_geopend') as gezinslinks_geopend,
       count(*) filter (where soort = 'fout') as fouten
from public.gebeurtenissen
group by 1;

create or replace view dashboard.levels as
select l.level,
       (select count(distinct e.speler) from public.gebeurtenissen e where e.soort = 'level_gestart' and e.level = l.level) as spelers_gestart,
       (select count(*) from public.voortgang v where v.level = l.level and v.afgewerkt)
         + (select count(*) from public.voortgang_anoniem a where a.level = l.level and a.afgewerkt) as spelers_afgewerkt,
       (select count(*) from public.gebeurtenissen e where e.soort = 'level_gestopt' and e.level = l.level) as keer_gestopt,
       (select round((percentile_cont(0.5) within group (order by (e.waarde ->> 'duur_s')::numeric) / 60)::numeric, 1)
          from public.gebeurtenissen e where e.soort = 'level_afgewerkt' and e.level = l.level) as mediane_duur_min,
       (select round(100.0 * sum(x.basis_juist) / nullif(sum(x.basis_totaal), 0), 0) from (
          select basis_juist, basis_totaal from public.voortgang v where v.level = l.level and v.afgewerkt
          union all select basis_juist, basis_totaal from public.voortgang_anoniem a where a.level = l.level and a.afgewerkt) x) as pct_basis_juist,
       (select count(*) from public.voortgang v where v.level = l.level and v.herhalingen > 0)
         + (select count(*) from public.voortgang_anoniem a where a.level = l.level and a.herhalingen > 0) as spelers_met_herhaling
from generate_series(1, 16) as l(level);

create or replace view dashboard.stopplaatsen as
select level, stap, count(*) as aantal
from public.gebeurtenissen where soort = 'level_gestopt'
group by 1, 2;

create or replace view dashboard.vragen as
select level, vraag, soort,
       count(*) as antwoorden,
       round(100.0 * count(*) filter (where juist) / nullif(count(*), 0), 0) as pct_juist
from public.antwoorden
group by 1, 2, 3;

create or replace view dashboard.eindtest as
select tijd::date as dag, count(*) as pogingen,
       count(*) filter (where (waarde ->> 'geslaagd')::boolean) as geslaagd,
       round(avg((waarde ->> 'score')::numeric), 1) as gemiddelde_score
from public.gebeurtenissen where soort = 'eindtest_poging'
group by 1;

create or replace view dashboard.bonus as
select b.key as belegging,
       count(*) filter (where b.value::numeric > 0) as spelers,
       round(avg(b.value::numeric), 0) as gemiddeld_bedrag,
       sum(b.value::numeric) as totaal_bedrag
from public.bonus_portefeuille p, jsonb_each_text(p.verdeling) b
group by 1;

create or replace view dashboard.gezinslinks as
select left(md5(u.code), 6) as link,
       u.aangemaakt::date as aangemaakt,
       u.verstuurd_op is not null as verstuurd,
       u.geldig_tot > now() as nog_geldig,
       (select count(*) from public.gebeurtenissen e where e.soort = 'link_geopend' and e.waarde ->> 'code' = u.code) as keer_geopend,
       (select count(*) from public.gezin_leden g where g.code = u.code and not g.ouder) as kinderen,
       exists (select 1 from public.gezin_leden g where g.code = u.code and g.ouder) as ouder_speelt
from public.uitnodigingen u;

create or replace view dashboard.toestellen as
select coalesce(toestel, 'onbekend') as toestel, coalesce(beginscherm, false) as beginscherm,
       count(distinct speler) as spelers
from public.gebeurtenissen where soort = 'app_geopend'
group by 1, 2;

create or replace view dashboard.fouten as
select tijd::date as dag, left(waarde ->> 'bericht', 200) as bericht, count(*) as aantal
from public.gebeurtenissen where soort = 'fout'
group by 1, 2;

-- ---------------------------------------------------------------------------
-- 3. Leesaccount voor Looker Studio: enkel het schema 'dashboard', alleen lezen.
-- ---------------------------------------------------------------------------
do $$ begin
  if not exists (select from pg_roles where rolname = 'dashboard_lezer') then
    create role dashboard_lezer with login;
  end if;
end $$;
revoke all on all tables in schema public from dashboard_lezer;
grant usage on schema dashboard to dashboard_lezer;
grant select on all tables in schema dashboard to dashboard_lezer;
grant execute on function dashboard.schuilnaam(uuid) to dashboard_lezer;
revoke all on schema dashboard from anon, authenticated;

-- Wachtwoord instellen (één keer, apart uitvoeren, met je eigen sterk wachtwoord, en nergens anders bewaren dan in je wachtwoordbeheerder):
--   alter role dashboard_lezer with password 'jouw-sterk-wachtwoord';
