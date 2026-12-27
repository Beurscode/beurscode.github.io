-- Bonuslevel 'Beleg je € 1.000': één verdeling per speler, één jaar lang gevolgd.
-- Uitvoeren in Supabase › SQL Editor (één keer). Veilig om opnieuw te draaien.

create table if not exists public.bonus_portefeuille (
  speler      uuid primary key references auth.users(id) on delete cascade,
  start       date not null,                 -- dag van de aankoop
  inleg       numeric not null default 1000, -- euro
  verdeling   jsonb not null,                -- { "aandelen": 500, "goud": 200, ... } in euro
  aankoop     jsonb not null,                -- { "aandelen": { "koers": 132.06, "stukken": 3.77, "kosten": 2.60, "datum": "2026-12-24" }, ... }
  aangemaakt  timestamptz not null default now()
);

create table if not exists public.bonus_meldingen (
  id          bigserial primary key,
  speler      uuid not null references auth.users(id) on delete cascade,
  soort       text not null,                 -- 'daling10' of 'maandrapport'
  sleutel     text not null,                 -- bv. 'goud' of '2027-01'
  datum       date not null default current_date,
  inhoud      jsonb,
  verstuurd   boolean not null default false,
  unique (speler, soort, sleutel)
);

alter table public.bonus_portefeuille enable row level security;
alter table public.bonus_meldingen enable row level security;

-- Een speler ziet en maakt enkel zijn eigen verdeling; de beheerder ziet alles. Achteraf wijzigen kan niet.
drop policy if exists bonus_lezen on public.bonus_portefeuille;
create policy bonus_lezen on public.bonus_portefeuille for select using (speler = auth.uid() or public.is_beheerder());
drop policy if exists bonus_maken on public.bonus_portefeuille;
create policy bonus_maken on public.bonus_portefeuille for insert with check (speler = auth.uid());
-- De beheerder mag een verdeling wissen (om opnieuw te laten beginnen).
drop policy if exists bonus_wissen on public.bonus_portefeuille;
create policy bonus_wissen on public.bonus_portefeuille for delete using (public.is_beheerder());

drop policy if exists bonus_meldingen_lezen on public.bonus_meldingen;
create policy bonus_meldingen_lezen on public.bonus_meldingen for select using (speler = auth.uid() or public.is_beheerder());

grant select, insert, delete on public.bonus_portefeuille to authenticated;
grant select on public.bonus_meldingen to authenticated;
-- De dagelijkse koersjob (met de geheime sleutel) leest de verdelingen en schrijft de meldingen.
grant select on public.bonus_portefeuille to service_role;
grant select, insert, update on public.bonus_meldingen to service_role;
grant usage, select on sequence public.bonus_meldingen_id_seq to service_role;
