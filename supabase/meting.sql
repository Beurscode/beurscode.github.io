-- Uitgebreide gebruiksmeting (bouwt verder op statistieken.sql: tabel 'gebeurtenissen' en schema 'dashboard').
-- Uitvoeren in Supabase › SQL Editor, NA statistieken.sql. Veilig om opnieuw te draaien.
-- Wat de app meet en waarom: zie docs/meting-woordenlijst.md. De app meet dit pas als in app/js/config.js
-- METING_UITGEBREID op true staat; tot dan blijft alles zoals het was.
--
-- Grenzen (de spelers zijn minderjarig): geen IP-adres, locatie, vrije tekst, namen of e-mailadressen.
-- Elke gebeurtenis staat op een vaste lijst met vaste velden; al de rest weigert de databank (stil: de rij valt weg).

-- ---------------------------------------------------------------------------
-- 1. Gebeurtenissen: extra kolommen, vaste lijst, controle en begrenzing
-- ---------------------------------------------------------------------------
alter table public.gebeurtenissen add column if not exists uid text;           -- unieke id per gebeurtenis (van het toestel): niets dubbel
alter table public.gebeurtenissen add column if not exists tijd_toestel timestamptz;  -- tijd volgens het toestel ('tijd' = tijd van de server)
alter table public.gebeurtenissen add column if not exists bezoek text;         -- id van het bezoek (zie tabel bezoeken)
alter table public.gebeurtenissen add column if not exists versie text;         -- versie van de app (de publicatie)
alter table public.gebeurtenissen add column if not exists os text;             -- bv. 'iOS 18', 'Android 14'
alter table public.gebeurtenissen add column if not exists browser text;        -- bv. 'Safari 18', 'Chrome 131'
alter table public.gebeurtenissen add column if not exists scherm_klasse text;  -- 'klein', 'gewoon', 'groot', 'tablet'
alter table public.gebeurtenissen add column if not exists online boolean;
create unique index if not exists gebeurtenissen_uid on public.gebeurtenissen (uid);
create index if not exists gebeurtenissen_speler_tijd on public.gebeurtenissen (speler, tijd);
create index if not exists gebeurtenissen_soort_tijd on public.gebeurtenissen (soort, tijd);

-- De vaste lijst, met per gebeurtenis de toegelaten velden in 'waarde'.
create table if not exists public.meting_lijst (
  soort  text primary key,
  velden text[] not null default '{}'
);
alter table public.meting_lijst enable row level security;
insert into public.meting_lijst (soort, velden) values
  ('app_geopend',        '{laadtijd_ms,beginscherm,stem_aan,kleurmodus}'),
  ('link_geopend',       '{code}'),
  ('account_gemaakt',    '{rol}'),
  ('beginscherm_eerst',  '{}'),
  ('level_gestart',      '{hervat}'),
  ('level_gestopt',      '{onderdeel,actief_s}'),
  ('level_afgewerkt',    '{duur_s,actief_s,herhalingen,stem_aan,stem_wissels,terug,vooruit,overslaan,onderdelen}'),
  ('animatie',           '{beeld,volledig,duur_s}'),
  ('sim_gestart',        '{sim}'),
  ('sim_klaar',          '{sim,keuzes,duur_s}'),
  ('getal_ontcijferd',   '{duur_s}'),
  ('eindtest_poging',    '{score,geslaagd,duur_s}'),
  ('kluis_geopend',      '{}'),
  ('bonus_verdeeld',     '{beleggingen}'),
  ('rapport_bekeken',    '{}'),
  ('melding_aangezet',   '{}'),
  ('melding_geweigerd',  '{}'),
  ('melding_uitgezet',   '{}'),
  ('melding_aangetikt',  '{}'),
  ('rondleiding',        '{deel,hoe,stap,stappen,gevraagd}'),
  ('level_verder',       '{keuze,dagen,onderdeel}'),
  ('knop',               '{knop}'),
  ('tevreden',           '{score}'),
  ('fout',               '{soort,bericht,bron,pagina,scherm,id,ms}')
on conflict (soort) do update set velden = excluded.velden;

alter table public.gebeurtenissen drop constraint if exists gebeurtenissen_soort_check;
alter table public.gebeurtenissen drop constraint if exists gebeurtenissen_soort_lijst;
alter table public.gebeurtenissen add constraint gebeurtenissen_soort_lijst foreign key (soort) references public.meting_lijst (soort);

-- Controle bij elke nieuwe rij: onbekende velden, te groot, te veel of geen echte tijd → de rij valt stil weg.
create or replace function public.gebeurtenis_controle()
returns trigger language plpgsql security definer set search_path = public as $$
declare toegelaten text[];
begin
  select velden into toegelaten from public.meting_lijst where soort = new.soort;
  if toegelaten is null then return null; end if;
  if new.waarde is not null and (jsonb_typeof(new.waarde) <> 'object'
       or exists (select 1 from jsonb_object_keys(new.waarde) k where k <> all (toegelaten))
       or pg_column_size(new.waarde) > 1500) then
    return null;
  end if;
  -- Tekstvelden kort houden (geen vrije tekst)
  new.toestel := left(new.toestel, 12); new.sessie := left(new.sessie, 40); new.bezoek := left(new.bezoek, 40);
  new.versie := left(new.versie, 16); new.os := left(new.os, 20); new.browser := left(new.browser, 20);
  new.scherm_klasse := left(new.scherm_klasse, 10); new.uid := left(new.uid, 40);
  new.tijd := now();  -- de tijd van de server telt; die van het toestel staat apart
  if new.tijd_toestel is not null and (new.tijd_toestel > now() + interval '1 day' or new.tijd_toestel < now() - interval '60 days') then
    new.tijd_toestel := null;
  end if;
  -- Begrenzen: hoogstens 3.000 per speler per dag; zonder account hoogstens 300 per minuut voor iedereen samen.
  if new.speler is not null then
    if (select count(*) from public.gebeurtenissen where speler = new.speler and tijd > now() - interval '1 day') >= 3000 then return null; end if;
  elsif (select count(*) from public.gebeurtenissen where speler is null and tijd > now() - interval '1 minute') >= 300 then
    return null;
  end if;
  return new;
end $$;
drop trigger if exists gebeurtenis_controle on public.gebeurtenissen;
create trigger gebeurtenis_controle before insert on public.gebeurtenissen
  for each row execute function public.gebeurtenis_controle();

-- Zonder account mag de app enkel deze twee melden (gezinslink geopend, fout op het inlogscherm)
drop policy if exists gebeurtenis_anoniem on public.gebeurtenissen;
create policy gebeurtenis_anoniem on public.gebeurtenissen for insert to anon
  with check (speler is null and soort in ('link_geopend', 'fout'));

-- ---------------------------------------------------------------------------
-- 2. Bezoeken: één rij per bezoek, bijgewerkt terwijl de app openstaat
--    (een nieuw bezoek begint na 30 minuten afwezigheid; tijd op de achtergrond telt niet mee)
-- ---------------------------------------------------------------------------
create table if not exists public.bezoeken (
  id              text primary key check (length(id) between 8 and 40),
  speler          uuid references auth.users(id) on delete set null,
  begin_toestel   timestamptz,
  laatst_toestel  timestamptz,
  begin_server    timestamptz not null default now(),
  laatst_server   timestamptz not null default now(),
  actief_s        int not null default 0 check (actief_s between 0 and 86400),
  keer_open       int not null default 1 check (keer_open between 0 and 1000),
  schermen        jsonb check (schermen is null or (jsonb_typeof(schermen) = 'array' and jsonb_array_length(schermen) <= 120 and pg_column_size(schermen) < 8000)),
  laatste_scherm  text check (length(laatste_scherm) <= 40),
  laadtijd_ms     int check (laadtijd_ms between 0 and 600000),
  versie          text check (length(versie) <= 16),
  toestel         text check (length(toestel) <= 12),
  os              text check (length(os) <= 20),
  browser         text check (length(browser) <= 20),
  scherm_klasse   text check (length(scherm_klasse) <= 10),
  beginscherm     boolean
);
create index if not exists bezoeken_speler on public.bezoeken (speler, begin_server);
create index if not exists bezoeken_begin on public.bezoeken (begin_server);

-- De tijden van de server zet de databank zelf; een bezoek wisselt nooit van speler.
create or replace function public.bezoek_controle()
returns trigger language plpgsql security definer set search_path = public as $$
begin
  if tg_op = 'INSERT' then
    new.begin_server := now();
    if (select count(*) from public.bezoeken where speler = new.speler and begin_server > now() - interval '1 day') >= 200 then return null; end if;
  else
    new.begin_server := old.begin_server;
    if new.speler is not null then new.speler := old.speler; end if;  -- enkel leegmaken mag (bij het wissen van een account)
    new.actief_s := greatest(old.actief_s, new.actief_s);  -- actieve tijd kan enkel groeien
    new.keer_open := greatest(old.keer_open, new.keer_open);
  end if;
  new.laatst_server := now();
  return new;
end $$;
drop trigger if exists bezoek_controle on public.bezoeken;
create trigger bezoek_controle before insert or update on public.bezoeken
  for each row execute function public.bezoek_controle();

alter table public.bezoeken enable row level security;
drop policy if exists bezoek_maken on public.bezoeken;
create policy bezoek_maken on public.bezoeken for insert to authenticated with check (speler = auth.uid());
drop policy if exists bezoek_bijwerken on public.bezoeken;
create policy bezoek_bijwerken on public.bezoeken for update to authenticated using (speler = auth.uid()) with check (speler = auth.uid());
drop policy if exists bezoek_lezen on public.bezoeken;
create policy bezoek_lezen on public.bezoeken for select to authenticated using (speler = auth.uid() or public.is_beheerder());
grant select, insert, update on public.bezoeken to authenticated;

-- ---------------------------------------------------------------------------
-- 3. Antwoorden: antwoordtijd en poging erbij (geen aparte gebeurtenis, niets dubbel)
-- ---------------------------------------------------------------------------
alter table public.antwoorden add column if not exists duur_ms int;
alter table public.antwoorden add column if not exists poging int;
alter table public.antwoorden add column if not exists uid text;
alter table public.antwoorden drop constraint if exists antwoorden_duur_ms_check;
alter table public.antwoorden add constraint antwoorden_duur_ms_check check (duur_ms is null or duur_ms between 0 and 3600000);
alter table public.antwoorden drop constraint if exists antwoorden_poging_check;
alter table public.antwoorden add constraint antwoorden_poging_check check (poging is null or poging between 1 and 50);
create unique index if not exists antwoorden_uid on public.antwoorden (uid);

-- ---------------------------------------------------------------------------
-- 4. Test- en beheerdersaccounts apart markeren (standaard uit de overzichten gefilterd)
-- ---------------------------------------------------------------------------
alter table public.profielen add column if not exists test boolean not null default false;
create or replace function public.zet_test(p_speler uuid, p_test boolean)
returns void language plpgsql security definer set search_path = public as $$
begin
  if not public.is_beheerder() then raise exception 'Alleen voor de beheerder'; end if;
  update public.profielen set test = coalesce(p_test, false) where id = p_speler;
end $$;
revoke execute on function public.zet_test(uuid, boolean) from public, anon;
grant execute on function public.zet_test(uuid, boolean) to authenticated;

-- ---------------------------------------------------------------------------
-- 5. Bewaren: na 12 maanden (of bij het wissen van een account) anoniem
-- ---------------------------------------------------------------------------
alter table public.bezoeken drop constraint if exists bezoeken_speler_fkey;
alter table public.bezoeken add constraint bezoeken_speler_fkey foreign key (speler) references auth.users(id) on delete set null;

create or replace function public.anonimiseer_gebeurtenissen(p_dagen int default 365)
returns int language plpgsql security definer set search_path = public as $$
declare n int; m int;
begin
  update public.gebeurtenissen
     set speler = null, sessie = null, bezoek = null,
         waarde = case when waarde ? 'code' then waarde - 'code' else waarde end
   where tijd < now() - make_interval(days => p_dagen)
     and (speler is not null or sessie is not null or bezoek is not null or waarde ? 'code');
  get diagnostics n = row_count;
  update public.bezoeken set speler = null where begin_server < now() - make_interval(days => p_dagen) and speler is not null;
  get diagnostics m = row_count;
  return n + m;
end $$;
revoke all on function public.anonimiseer_gebeurtenissen(int) from public, anon, authenticated;
grant execute on function public.anonimiseer_gebeurtenissen(int) to service_role;

-- Bij het wissen van een account: ook de id van het bezoek in de gebeurtenissen weg (anders hangen ze nog samen).
create or replace function public.ontkoppel_bij_wissen()
returns trigger language plpgsql security definer set search_path = public as $$
begin
  update public.gebeurtenissen set bezoek = null, sessie = null,
         waarde = case when waarde ? 'code' then waarde - 'code' else waarde end
   where speler = old.id;
  return old;
end $$;
drop trigger if exists ontkoppel_bij_wissen on auth.users;
create trigger ontkoppel_bij_wissen before delete on auth.users
  for each row execute function public.ontkoppel_bij_wissen();

-- ---------------------------------------------------------------------------
-- 6. Schuilnaam met een geheime waarde in de databank (niet meer de vaste tekst uit de openbare code)
--    Opgelet: daardoor krijgen alle spelers een nieuwe schuilnaam.
-- ---------------------------------------------------------------------------
create schema if not exists meting_intern;
revoke all on schema meting_intern from public, anon, authenticated;
create table if not exists meting_intern.geheim (id int primary key default 1 check (id = 1), waarde text not null);
insert into meting_intern.geheim (waarde) values (replace(gen_random_uuid()::text || gen_random_uuid()::text, '-', '')) on conflict (id) do nothing;
revoke all on meting_intern.geheim from public, anon, authenticated;

-- Testfase: zolang namen_tonen aan staat, tonen de overzichten de voornaam (met 4 tekens erachter, om gelijke namen
-- uit elkaar te houden), zodat feedback van een speler met de cijfers te vergelijken is. Bij de echte lancering:
--   update meting_intern.instellingen set namen_tonen = false;
-- Na 12 maanden (of bij het wissen van een account) verdwijnt de koppeling met de speler sowieso.
create table if not exists meting_intern.instellingen (id int primary key default 1 check (id = 1), namen_tonen boolean not null default true);
insert into meting_intern.instellingen (namen_tonen) values (true) on conflict (id) do nothing;
revoke all on meting_intern.instellingen from public, anon, authenticated;

create or replace function dashboard.schuilnaam(id uuid) returns text
language sql stable security definer set search_path = public, meting_intern as $$
  select case
    when id is null then null
    when (select namen_tonen from meting_intern.instellingen where instellingen.id = 1) then
      coalesce(nullif((select coalesce(p.weergavenaam, u.raw_user_meta_data ->> 'voornaam') from auth.users u
                        left join public.profielen p on p.id = u.id where u.id = schuilnaam.id), ''), 'speler')
        || ' · ' || left(md5(id::text || (select waarde from meting_intern.geheim where geheim.id = 1)), 4)
    else left(md5(id::text || (select waarde from meting_intern.geheim where geheim.id = 1)), 8)
  end;
$$;
revoke execute on function dashboard.schuilnaam(uuid) from public, anon, authenticated;

-- Wie telt mee in de overzichten: geen beheerder, geen testaccount.
create or replace view meting_intern.echt as
select p.id from public.profielen p where p.rol <> 'beheerder' and not p.test;

-- Belgische tijd
create or replace function meting_intern.be(t timestamptz) returns timestamp language sql immutable as $$
  select t at time zone 'Europe/Brussels';
$$;

-- ---------------------------------------------------------------------------
-- 7. Overzichten in 'dashboard' (zonder namen of e-mailadressen; test en beheerder eruit)
-- ---------------------------------------------------------------------------

-- 1. Bezoeken: wanneer, hoe vaak open, hoe lang actief
create or replace view dashboard.bezoeken as
select dashboard.schuilnaam(b.speler) as speler,
       meting_intern.be(b.begin_server)::date as dag,
       extract(hour from meting_intern.be(b.begin_server))::int as uur,
       to_char(meting_intern.be(b.begin_server), 'ID')::int as weekdag,   -- 1 = maandag
       round(b.actief_s / 60.0, 1) as actief_min,
       b.keer_open, b.laatste_scherm as vertrokken_op,
       coalesce(jsonb_array_length(b.schermen), 0) as schermen,
       b.toestel, b.os, b.browser, b.scherm_klasse, b.beginscherm, b.versie, b.laadtijd_ms
from public.bezoeken b
where b.speler is null or b.speler in (select id from meting_intern.echt);

create or replace view dashboard.bezoeken_per_uur as
select weekdag, uur, count(*) as bezoeken, round(avg(actief_min), 1) as gem_actief_min
from dashboard.bezoeken group by 1, 2;

-- 2. Schermen: welke, hoe lang, in welke volgorde, waar men vertrekt
create or replace view meting_intern.schermstappen as
select b.id as bezoek, (s.nr)::int as nr, s.el ->> 0 as scherm, nullif(s.el ->> 1, '')::int as ms
from public.bezoeken b
cross join lateral jsonb_array_elements(coalesce(b.schermen, '[]'::jsonb)) with ordinality as s(el, nr)
where b.speler is null or b.speler in (select id from meting_intern.echt);

create or replace view dashboard.schermen as
select s.scherm, count(*) as keer, count(distinct s.bezoek) as bezoeken,
       round((percentile_cont(0.5) within group (order by s.ms) / 1000.0)::numeric, 1) as mediaan_s,
       (select count(*) from dashboard.bezoeken b where b.vertrokken_op = s.scherm) as vertrekpunt
from meting_intern.schermstappen s group by 1;

create or replace view dashboard.schermovergangen as
select a.scherm as van, b.scherm as naar, count(*) as aantal
from meting_intern.schermstappen a join meting_intern.schermstappen b on b.bezoek = a.bezoek and b.nr = a.nr + 1
group by 1, 2;

-- 3. Levels: gestart, hervat, gestopt, afgewerkt, actieve duur, terugbladeren, overslaan, stem
create or replace view meting_intern.g as
select e.* from public.gebeurtenissen e
where e.speler is null or e.speler in (select id from meting_intern.echt);

create or replace view dashboard.levelgebruik as
select l.level,
       count(distinct g.speler) filter (where g.soort = 'level_gestart') as spelers_gestart,
       count(*) filter (where g.soort = 'level_gestart' and (g.waarde ->> 'hervat')::boolean) as keer_hervat,
       count(*) filter (where g.soort = 'level_gestopt') as keer_gestopt,
       count(*) filter (where g.soort = 'level_afgewerkt') as keer_afgewerkt,
       round((percentile_cont(0.5) within group (order by (g.waarde ->> 'actief_s')::numeric) filter (where g.soort = 'level_afgewerkt') / 60)::numeric, 1) as mediaan_actief_min,
       round(avg((g.waarde ->> 'terug')::numeric) filter (where g.soort = 'level_afgewerkt'), 1) as gem_terug,
       round(avg((g.waarde ->> 'overslaan')::numeric) filter (where g.soort = 'level_afgewerkt'), 1) as gem_overslaan,
       round(100.0 * count(*) filter (where g.soort = 'level_afgewerkt' and not (g.waarde ->> 'stem_aan')::boolean)
             / nullif(count(*) filter (where g.soort = 'level_afgewerkt' and g.waarde ? 'stem_aan'), 0), 0) as pct_stem_uit
from generate_series(1, 103) as l(level)
left join meting_intern.g g on g.level = l.level and g.soort in ('level_gestart', 'level_gestopt', 'level_afgewerkt')
where l.level <= 16 or l.level >= 101
group by 1;

create or replace view dashboard.onderdelen as
select g.level, o.key as onderdeel, count(*) as keer,
       round((percentile_cont(0.5) within group (order by o.value::numeric))::numeric, 0) as mediaan_s
from meting_intern.g g cross join lateral jsonb_each_text(coalesce(g.waarde -> 'onderdelen', '{}'::jsonb)) o
where g.soort = 'level_afgewerkt'
group by 1, 2;

create or replace view dashboard.stopplaatsen_detail as
select level, waarde ->> 'onderdeel' as onderdeel, count(*) as aantal,
       round(avg((waarde ->> 'actief_s')::numeric) / 60, 1) as gem_actief_min_voor_stop
from meting_intern.g where soort = 'level_gestopt' group by 1, 2;

-- Verdergaan waar je zat: wat kiest wie een level heropent, en waar zat hij
create or replace view dashboard.verdergaan as
select level, waarde ->> 'onderdeel' as onderdeel, count(*) as keer_heropend, count(distinct speler) as spelers,
       count(*) filter (where waarde ->> 'keuze' = 'verder') as verdergegaan,
       count(*) filter (where waarde ->> 'keuze' = 'opnieuw') as opnieuw_begonnen,
       count(*) filter (where waarde ->> 'keuze' = 'weg') as niet_gekozen,
       round(avg((waarde ->> 'dagen')::numeric), 1) as gem_dagen_ertussen
from meting_intern.g where soort = 'level_verder' group by 1, 2;

-- Rondleiding: uitgekeken of overgeslagen, en bij welke stap (0 = de aankondiging)
create or replace view dashboard.rondleiding as
select case waarde ->> 'deel' when 'thuis' then 'leerpad' else 'eerste level' end as deel,
       case when (waarde ->> 'gevraagd')::boolean then 'zelf gevraagd via Ik' else 'vanzelf' end as gestart,
       case waarde ->> 'hoe' when 'klaar' then 'helemaal bekeken' else 'overgeslagen' end as afloop,
       (waarde ->> 'stap')::int as laatste_stap, (waarde ->> 'stappen')::int as stappen,
       count(*) as keer, count(distinct speler) as spelers
from meting_intern.g where soort = 'rondleiding' group by 1, 2, 3, 4, 5;

-- Knoppen zonder eigen gebeurtenis (sleutels: zie docs/meting-woordenlijst.md)
create or replace view dashboard.knoppen as
select waarde ->> 'knop' as knop, level, count(*) as keer, count(distinct speler) as spelers, max(meting_intern.be(tijd))::date as laatst
from meting_intern.g where soort = 'knop' group by 1, 2;

-- 4. Vragen: antwoordtijd, gekozen antwoord, juist of fout, pogingen (uit de tabel antwoorden)
create or replace view dashboard.vraagdetail as
select a.level, a.vraag, a.soort,
       count(*) as antwoorden,
       round(100.0 * count(*) filter (where a.juist and coalesce(a.poging, 1) = 1) / nullif(count(*) filter (where coalesce(a.poging, 1) = 1), 0), 0) as pct_juist_eerste_poging,
       round((percentile_cont(0.5) within group (order by a.duur_ms) / 1000.0)::numeric, 1) as mediaan_antwoordtijd_s,
       round(avg(a.poging), 2) as gem_poging,
       count(*) filter (where a.soort = 'herkansing') as herkansingen
from public.antwoorden a
where a.speler is null or a.speler in (select id from meting_intern.echt)
group by 1, 2, 3;

create or replace view dashboard.gekozen_antwoorden as
select a.level, a.vraag, left(a.gekozen, 120) as gekozen, a.juist, count(*) as aantal
from public.antwoorden a
where (a.speler is null or a.speler in (select id from meting_intern.echt)) and a.gekozen is not null
group by 1, 2, 3, 4;

-- 5. Animaties, simulaties en spelletjes
create or replace view dashboard.simulaties as
select level, waarde ->> 'sim' as sim,
       count(*) filter (where soort = 'sim_gestart') as gestart,
       count(*) filter (where soort = 'sim_klaar') as uitgespeeld,
       round((percentile_cont(0.5) within group (order by (waarde ->> 'duur_s')::numeric) filter (where soort = 'sim_klaar'))::numeric, 0) as mediaan_s
from meting_intern.g where soort in ('sim_gestart', 'sim_klaar') group by 1, 2;

create or replace view dashboard.simulatiekeuzes as
select level, waarde ->> 'sim' as sim, k.keuze, count(*) as aantal
from meting_intern.g cross join lateral jsonb_array_elements_text(coalesce(waarde -> 'keuzes', '[]'::jsonb)) k(keuze)
where soort = 'sim_klaar' group by 1, 2, 3;

create or replace view dashboard.animaties as
select level, waarde ->> 'beeld' as beeld, count(*) as getoond,
       round(100.0 * count(*) filter (where (waarde ->> 'volledig')::boolean) / nullif(count(*), 0), 0) as pct_volledig,
       round((percentile_cont(0.5) within group (order by (waarde ->> 'duur_s')::numeric))::numeric, 0) as mediaan_s
from meting_intern.g where soort = 'animatie' group by 1, 2;

create or replace view dashboard.wiel as
select level, count(*) as keer, round((percentile_cont(0.5) within group (order by (waarde ->> 'duur_s')::numeric))::numeric, 0) as mediaan_s
from meting_intern.g where soort = 'getal_ontcijferd' group by 1;

-- 6. Trechter: link geopend > account > beginscherm > level 1 > ... > eindtest > kluis > verdeling > rapport
create or replace view meting_intern.trechterstappen as
with eerste as (
  select speler, 'account' as stap, min(tijd) as t from meting_intern.g where soort = 'account_gemaakt' group by 1
  union all select p.id, 'account', p.aangemaakt from public.profielen p where p.id in (select id from meting_intern.echt)
  union all select speler, 'beginscherm', min(tijd) from meting_intern.g where soort = 'beginscherm_eerst' or (soort = 'app_geopend' and beginscherm) group by 1
  union all select speler, 'level ' || lpad(level::text, 2, '0'), min(tijd) from meting_intern.g where soort = 'level_afgewerkt' and level <= 16 group by speler, level
  union all select v.speler, 'level ' || lpad(v.level::text, 2, '0'), coalesce(v.afgewerkt_op, v.bijgewerkt) from public.voortgang v where v.afgewerkt and v.level <= 16 and v.speler in (select id from meting_intern.echt)
  union all select speler, 'eindtest geslaagd', min(tijd) from meting_intern.g where soort = 'eindtest_poging' and (waarde ->> 'geslaagd')::boolean group by 1
  union all select speler, 'kluis open', min(tijd) from meting_intern.g where soort = 'kluis_geopend' group by 1
  union all select b.speler, 'verdeling', b.start::timestamptz from public.bonus_portefeuille b where b.speler in (select id from meting_intern.echt)
  union all select speler, 'rapport bekeken', min(tijd) from meting_intern.g where soort = 'rapport_bekeken' group by 1
)
select speler, stap, min(t) as t from eerste where speler is not null group by 1, 2;

create or replace view dashboard.trechter as
with volgorde(stap, nr) as (values ('link geopend', 0), ('account', 1), ('beginscherm', 2),
  ('level 01', 3), ('level 02', 4), ('level 03', 5), ('level 04', 6), ('level 05', 7), ('level 06', 8), ('level 07', 9), ('level 08', 10),
  ('level 09', 11), ('level 10', 12), ('level 11', 13), ('level 12', 14), ('level 13', 15), ('level 14', 16), ('level 15', 17), ('level 16', 18),
  ('eindtest geslaagd', 19), ('kluis open', 20), ('verdeling', 21), ('rapport bekeken', 22)),
per_stap as (
  select v.stap, v.nr,
         case when v.stap = 'link geopend' then (select count(distinct waarde ->> 'code') from meting_intern.g where soort = 'link_geopend')
              else (select count(distinct t.speler) from meting_intern.trechterstappen t where t.stap = v.stap) end as aantal,
         (select round((percentile_cont(0.5) within group (order by extract(epoch from (t.t - a.t)) / 86400))::numeric, 1)
            from meting_intern.trechterstappen t join meting_intern.trechterstappen a on a.speler = t.speler and a.stap = 'account'
           where t.stap = v.stap) as mediaan_dagen_sinds_account
  from volgorde v)
select stap, nr, aantal,
       case when lag(aantal) over (order by nr) >= aantal   -- meer dan in de vorige stap (bv. accounts zonder gezinslink): geen uitval
            then round(100.0 * (lag(aantal) over (order by nr) - aantal) / nullif(lag(aantal) over (order by nr), 0), 0) end as pct_uitval_tov_vorige,
       mediaan_dagen_sinds_account
from per_stap;

-- 7. Terugkeer: na 1, 7 en 30 dagen; dagen tussen bezoeken; stilgevallen spelers
create or replace view meting_intern.actieve_dagen as
select distinct speler, meting_intern.be(begin_server)::date as dag from public.bezoeken
where speler in (select id from meting_intern.echt)
union
select distinct speler, meting_intern.be(tijd)::date from public.gebeurtenissen
where speler in (select id from meting_intern.echt) and soort = 'app_geopend';

create or replace view dashboard.terugkeer as
with start as (select speler, min(dag) as dag0 from meting_intern.actieve_dagen group by 1)
select date_trunc('week', s.dag0)::date as startweek, count(*) as spelers,
       round(100.0 * count(*) filter (where exists (select 1 from meting_intern.actieve_dagen a where a.speler = s.speler and a.dag = s.dag0 + 1)) / count(*), 0) as pct_dag1,
       round(100.0 * count(*) filter (where exists (select 1 from meting_intern.actieve_dagen a where a.speler = s.speler and a.dag between s.dag0 + 6 and s.dag0 + 8)) / count(*), 0) as pct_dag7,
       round(100.0 * count(*) filter (where exists (select 1 from meting_intern.actieve_dagen a where a.speler = s.speler and a.dag between s.dag0 + 28 and s.dag0 + 32)) / count(*), 0) as pct_dag30
from start s group by 1;

create or replace view dashboard.dagen_tussen_bezoeken as
with d as (select speler, dag, dag - lag(dag) over (partition by speler order by dag) as tussen from meting_intern.actieve_dagen)
select dashboard.schuilnaam(speler) as speler, count(*) as actieve_dagen,
       round(avg(tussen), 1) as gem_dagen_tussen, max(tussen) as langste_pauze
from d group by speler;

create or replace view dashboard.stilgevallen as
select dashboard.schuilnaam(p.id) as speler,
       (select max(dag) from meting_intern.actieve_dagen a where a.speler = p.id) as laatst_actief,
       current_date - (select max(dag) from meting_intern.actieve_dagen a where a.speler = p.id) as dagen_stil,
       (select count(*) from public.voortgang v where v.speler = p.id and v.afgewerkt and v.level <= 16) as levels_af
from public.profielen p
where p.id in (select id from meting_intern.echt)
  and not exists (select 1 from public.voortgang v where v.speler = p.id and v.level = 17 and v.afgewerkt)
  and coalesce(current_date - (select max(dag) from meting_intern.actieve_dagen a where a.speler = p.id), 999) >= 7;

-- 8. Meldingen en mails (van mails enkel of ze verstuurd zijn)
create or replace view dashboard.meldingen as
with app as (
  select date_trunc('month', meting_intern.be(tijd))::date as maand, soort, count(*) as n
  from meting_intern.g where soort like 'melding_%' group by 1, 2),
verstuurd as (
  select date_trunc('month', datum)::date as maand,
         count(*) filter (where soort in ('herinnering', 'push_rapport')) as pushmeldingen_verstuurd,
         count(*) filter (where soort in ('maandrapport', 'daling10')) as mails_verstuurd
  from public.bonus_meldingen where verstuurd and (speler in (select id from meting_intern.echt)) group by 1)
select coalesce(a.maand, v.maand) as maand,
       sum(a.n) filter (where a.soort = 'melding_aangezet') as aangezet,
       sum(a.n) filter (where a.soort = 'melding_geweigerd') as geweigerd,
       sum(a.n) filter (where a.soort = 'melding_uitgezet') as uitgezet,
       sum(a.n) filter (where a.soort = 'melding_aangetikt') as aangetikt,
       max(v.pushmeldingen_verstuurd) as pushmeldingen_verstuurd,
       max(v.mails_verstuurd) as mails_verstuurd
from app a full join verstuurd v on v.maand = a.maand
group by 1;

-- 9. Fouten, gegroepeerd
create or replace view dashboard.foutgroepen as
select coalesce(waarde ->> 'soort', 'js') as soort,
       left(regexp_replace(coalesce(waarde ->> 'bericht', ''), '[0-9a-f]{8}-[0-9a-f-]{27}', '…', 'g'), 160) as bericht,
       left(case when waarde ? 'id' then regexp_replace(waarde ->> 'id', '-[0-9]+$', '') else coalesce(waarde ->> 'bron', '') end, 80) as bron,  -- ontbrekende opnames per blokje samen
       count(*) as aantal, count(distinct speler) as spelers,
       min(tijd)::date as eerst, max(tijd)::date as laatst,
       mode() within group (order by versie) as versie, mode() within group (order by os) as os,
       mode() within group (order by browser) as browser,
       count(*) filter (where online = false) as offline,
       mode() within group (order by waarde ->> 'scherm') as scherm,
       mode() within group (order by level) as level
from meting_intern.g
where soort = 'fout'
  and not (online = false and coalesce(waarde ->> 'soort', 'js') in ('audio', 'db'))  -- geen internet: daar kan de app niets aan doen
group by 1, 2, 3;

-- 10. Techniek
create or replace view dashboard.techniek as
select versie, toestel, os, browser, scherm_klasse, count(distinct speler) as spelers, count(*) as bezoeken,
       (percentile_cont(0.5) within group (order by laadtijd_ms))::int as mediaan_laadtijd_ms
from public.bezoeken
where speler is null or speler in (select id from meting_intern.echt)
group by 1, 2, 3, 4, 5;

-- Weekoverzicht
create or replace view dashboard.week as
select w.week,
       (select count(distinct speler) from public.bezoeken b where date_trunc('week', meting_intern.be(b.begin_server))::date = w.week and b.speler in (select id from meting_intern.echt)) as actieve_spelers,
       (select count(*) from public.bezoeken b where date_trunc('week', meting_intern.be(b.begin_server))::date = w.week and b.speler in (select id from meting_intern.echt)) as bezoeken,
       (select round(sum(actief_s) / 3600.0, 1) from public.bezoeken b where date_trunc('week', meting_intern.be(b.begin_server))::date = w.week and b.speler in (select id from meting_intern.echt)) as actieve_uren,
       (select count(*) from meting_intern.g g where g.soort = 'level_afgewerkt' and date_trunc('week', meting_intern.be(g.tijd))::date = w.week) as levels_afgewerkt,
       (select count(*) from public.profielen p where date_trunc('week', meting_intern.be(p.aangemaakt))::date = w.week and p.id in (select id from meting_intern.echt)) as nieuwe_accounts,
       (select count(*) from meting_intern.g g where g.soort = 'fout' and date_trunc('week', meting_intern.be(g.tijd))::date = w.week) as fouten
from (select generate_series(date_trunc('week', now() - interval '26 weeks'), date_trunc('week', now()), interval '1 week')::date as week) w;

-- Wat eerst verbeteren: moeilijkste vragen, waar men het vaakst stopt, meest voorkomende fouten
create or replace view dashboard.verbeteren as
(select 'vraag' as soort, 'Level ' || level || ' · ' || vraag as wat, pct_juist_eerste_poging as waarde,
        antwoorden || ' antwoorden, ' || coalesce(pct_juist_eerste_poging, 0) || '% juist bij de eerste poging' as uitleg
   from dashboard.vraagdetail where soort in ('basis', 'extra') and antwoorden >= 5 and pct_juist_eerste_poging < 60
  order by pct_juist_eerste_poging limit 10)
union all
(select 'stopplaats', 'Level ' || level || ' · ' || coalesce(onderdeel, '?'), aantal, aantal || ' keer gestopt' from dashboard.stopplaatsen_detail
  order by aantal desc limit 10)
union all
(select 'fout', soort || ' · ' || left(bericht, 80) || case when bron <> '' then ' (' || bron || ')' else '' end, aantal - offline,
        (aantal - offline) || ' keer met internet, bij ' || spelers || ' spelers, laatst ' || laatst from dashboard.foutgroepen
  where aantal > offline order by aantal - offline desc limit 10);

-- De bestaande lijst met spelers, zonder test- en beheerdersaccounts
create or replace view dashboard.spelers_echt as
select s.* from dashboard.spelers s
where s.speler in (select dashboard.schuilnaam(id) from meting_intern.echt);

-- ---------------------------------------------------------------------------
-- Alles over een account op één rij: gezin, rol, leeftijd, keuzes en gebruik.
-- Met 'speler' (en 'gezin') koppel je in Looker Studio aan elk ander overzicht.
-- Bevat ook beheerder en testaccounts: filter op kolom 'telt_mee'.
-- ---------------------------------------------------------------------------
create or replace function dashboard.gezinsnaam(p_code text) returns text
language sql stable security definer set search_path = public, meting_intern as $$
  select case
    when p_code is null then null
    when (select namen_tonen from meting_intern.instellingen where instellingen.id = 1) then
      coalesce(nullif((select u.voornaam_ouder from public.uitnodigingen u where u.code = p_code), ''), 'gezin')
        || ' · ' || left(md5(p_code || (select waarde from meting_intern.geheim where geheim.id = 1)), 4)
    else 'gezin ' || left(md5(p_code || (select waarde from meting_intern.geheim where geheim.id = 1)), 6)
  end;
$$;
revoke execute on function dashboard.gezinsnaam(text) from public, anon, authenticated;

create or replace view dashboard.spelersprofiel as
select dashboard.schuilnaam(p.id) as speler,
       dashboard.gezinsnaam(gl.code) as gezin,
       case when p.rol = 'beheerder' then 'beheerder' when gl.ouder or (u.raw_user_meta_data ->> 'rol') = 'ouder' then 'ouder'
            when gl.speler is not null then 'kind' else 'speler' end as rol,
       (p.id in (select id from meting_intern.echt)) as telt_mee, p.test,
       coalesce(gl.geboortejaar, nullif(u.raw_user_meta_data ->> 'geboortejaar', '')::int) as geboortejaar,
       extract(year from now())::int - coalesce(gl.geboortejaar, nullif(u.raw_user_meta_data ->> 'geboortejaar', '')::int) as leeftijd,
       p.niveau, p.begeleider, p.thema,
       meting_intern.be(p.aangemaakt)::date as aangemaakt,
       meting_intern.be(gl.toestemming_op)::date as toestemming_op,
       -- het gezin
       (select count(*) from public.gezin_leden k where k.code = gl.code and not k.ouder) as kinderen_in_gezin,
       exists (select 1 from public.gezin_leden k where k.code = gl.code and k.ouder) as ouder_speelt_mee,
       (select un.tweede_email is not null from public.uitnodigingen un where un.code = gl.code) as tweede_ouder_krijgt_rapport,
       -- voortgang
       (select count(*) from public.voortgang v where v.speler = p.id and v.afgewerkt and v.level <= 16) as levels_af,
       (select coalesce(sum(v.sterren), 0) from public.voortgang v where v.speler = p.id and v.level <= 16) as sterren,
       (select count(*) from public.voortgang v where v.speler = p.id and v.afgewerkt and v.level between 101 and 199) as bonuslevels_af,
       (select count(*) from public.code c where c.speler = p.id and c.gekraakt) as getallen_ontcijferd,
       coalesce((select v.afgewerkt from public.voortgang v where v.speler = p.id and v.level = 17), false) as eindtest_geslaagd,
       (select max((e.waarde ->> 'score')::int) from public.gebeurtenissen e where e.speler = p.id and e.soort = 'eindtest_poging') as eindtest_beste_score,
       (select count(*) from public.gebeurtenissen e where e.speler = p.id and e.soort = 'eindtest_poging') as eindtest_pogingen,
       exists (select 1 from public.bonus_portefeuille b where b.speler = p.id) as startkapitaal_verdeeld,
       -- gebruik
       (select count(*) from public.bezoeken b where b.speler = p.id) as bezoeken,
       (select round(sum(b.actief_s) / 60.0) from public.bezoeken b where b.speler = p.id) as actieve_minuten,
       (select count(distinct meting_intern.be(b.begin_server)::date) from public.bezoeken b where b.speler = p.id) as actieve_dagen,
       (select max(meting_intern.be(b.laatst_server))::date from public.bezoeken b where b.speler = p.id) as laatst_actief,
       current_date - (select max(meting_intern.be(b.laatst_server))::date from public.bezoeken b where b.speler = p.id) as dagen_stil,
       (select count(*) from public.antwoorden a where a.speler = p.id) as antwoorden,
       (select round(100.0 * count(*) filter (where a.juist) / nullif(count(*), 0)) from public.antwoorden a where a.speler = p.id and a.soort in ('basis', 'extra')) as pct_juist,
       exists (select 1 from public.push_toestellen t where t.speler = p.id) as seintjes_aan,
       (select b.toestel from public.bezoeken b where b.speler = p.id order by b.laatst_server desc limit 1) as toestel,
       (select b.os from public.bezoeken b where b.speler = p.id order by b.laatst_server desc limit 1) as os,
       (select b.browser from public.bezoeken b where b.speler = p.id order by b.laatst_server desc limit 1) as browser,
       (select bool_or(b.beginscherm) from public.bezoeken b where b.speler = p.id) as op_beginscherm,
       -- instellingen: naam van de coach, en (laatst gekend bij het openen van de app) stem aan of uit, licht of donker
       p.begeleider_naam as coach_naam,
       (select (g.waarde ->> 'stem_aan')::boolean from public.gebeurtenissen g where g.speler = p.id and g.soort = 'app_geopend' and g.waarde ? 'stem_aan' order by g.tijd desc limit 1) as stem_aan,
       (select g.waarde ->> 'kleurmodus' from public.gebeurtenissen g where g.speler = p.id and g.soort = 'app_geopend' and g.waarde ? 'kleurmodus' order by g.tijd desc limit 1) as kleurmodus
from public.profielen p
join auth.users u on u.id = p.id
left join public.gezin_leden gl on gl.speler = p.id;

-- Per gezin: hoe ver de kinderen staan, of de ouder meespeelt
create or replace view dashboard.gezinnen as
select gezin, count(*) filter (where rol = 'kind') as kinderen, bool_or(rol = 'ouder') as ouder_speelt_mee,
       round(avg(levels_af) filter (where rol = 'kind'), 1) as gem_levels_af_kinderen,
       count(*) filter (where rol = 'kind' and eindtest_geslaagd) as kinderen_eindtest_geslaagd,
       sum(actieve_minuten) as actieve_minuten_samen, max(laatst_actief) as laatst_actief,
       bool_or(tweede_ouder_krijgt_rapport) as tweede_ouder_krijgt_rapport
from dashboard.spelersprofiel where gezin is not null and telt_mee
group by gezin;

-- ---------------------------------------------------------------------------
-- 8. Leesaccount: ook de nieuwe overzichten, niets daarbuiten
-- ---------------------------------------------------------------------------
do $$ begin
  if not exists (select from pg_roles where rolname = 'dashboard_lezer') then create role dashboard_lezer with login; end if;
end $$;
grant usage on schema dashboard to dashboard_lezer;
grant select on all tables in schema dashboard to dashboard_lezer;
grant execute on function dashboard.schuilnaam(uuid) to dashboard_lezer;
grant execute on function dashboard.gezinsnaam(text) to dashboard_lezer;
revoke all on schema dashboard from anon, authenticated;
revoke all on schema meting_intern from dashboard_lezer;
