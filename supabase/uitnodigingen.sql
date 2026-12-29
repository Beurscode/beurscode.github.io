-- Gezinslinks: de beheerder stuurt een ouder één persoonlijke link. Daarmee kan de ouder tot 3 kinderen laten
-- meespelen. Elk kind krijgt een eigen account (eigen voortgang en kluis), gekoppeld aan het adres van de ouder.
-- De ouder kan met dezelfde link ook zelf een account maken; dat telt niet mee bij de 3 kinderen.
-- Uitvoeren in Supabase › SQL Editor (één keer). Veilig om opnieuw te draaien.
--
-- Daarna in Supabase › Authentication:
--   • Sign In / Providers › Email: 'Allow new users to sign up' AAN en 'Confirm email' UIT.
--     (Zonder geldige gezinslink kan toch niemand een account maken: dat houdt de controle hieronder tegen.)
--   • URL Configuration › Site URL: https://vangoolpieter.github.io/beleggingsapp/

create table if not exists public.uitnodigingen (
  code            text primary key,
  email           text not null,          -- het echte adres van de ouder
  voornaam_ouder  text,
  max_kinderen    int not null default 3,
  geldig_tot      timestamptz not null default now() + interval '30 days',
  aangemaakt      timestamptz not null default now(),
  verstuurd_op    timestamptz
);
-- Velden van een eerdere versie van dit script opruimen (als die al gedraaid werd).
alter table public.uitnodigingen add column if not exists max_kinderen int not null default 3;
alter table public.uitnodigingen add column if not exists geldig_tot timestamptz not null default now() + interval '30 days';
-- Tweede ouder (optioneel): krijgt enkel de rapporten van de kinderen, heeft geen account nodig.
alter table public.uitnodigingen add column if not exists tweede_email text;
alter table public.uitnodigingen drop column if exists voornaam_kind, drop column if exists niveau, drop column if exists gebruikt_op,
  drop column if exists speler, drop column if exists toestemming_op, drop column if exists toestemming_naam, drop column if exists toestemming_tekst;

-- Eén rij per kind dat met een gezinslink een account kreeg.
create table if not exists public.gezin_leden (
  speler            uuid primary key references auth.users(id) on delete cascade,
  code              text not null references public.uitnodigingen(code) on delete cascade,
  voornaam          text not null,
  geboortejaar      int,
  login             text not null,        -- het e-mailadres waarmee dit lid inlogt (bij een kind afgeleid van dat van de ouder)
  ouder             boolean not null default false,
  toestemming_op    timestamptz not null default now(),
  toestemming_naam  text,
  toestemming_tekst text
);

alter table public.uitnodigingen enable row level security;
alter table public.gezin_leden enable row level security;
drop policy if exists uitnodigingen_beheer on public.uitnodigingen;
create policy uitnodigingen_beheer on public.uitnodigingen for all
  using (public.is_beheerder()) with check (public.is_beheerder());
drop policy if exists gezin_leden_lezen on public.gezin_leden;
create policy gezin_leden_lezen on public.gezin_leden for select using (speler = auth.uid() or public.is_beheerder());
alter table public.gezin_leden add column if not exists ouder boolean not null default false;
grant select, insert, update, delete on public.uitnodigingen to authenticated;
grant select on public.gezin_leden to authenticated;
grant select on public.uitnodigingen, public.gezin_leden to service_role;  -- voor de e-mails van het bonuslevel

-- Wat de welkomstpagina mag weten (zonder in te loggen): enkel wie de code heeft.
drop function if exists public.uitnodiging_info(text);
create or replace function public.uitnodiging_info(p_code text)
returns table (email text, voornaam_ouder text, geldig boolean, max_kinderen int, kinderen jsonb, tweede_ouder boolean)
language sql security definer set search_path = public stable as $$
  select u.email, u.voornaam_ouder, u.geldig_tot > now(), u.max_kinderen,
         coalesce((select jsonb_agg(jsonb_build_object('voornaam', g.voornaam, 'login', g.login, 'ouder', g.ouder) order by g.ouder desc, g.toestemming_op)
                   from public.gezin_leden g where g.code = u.code), '[]'::jsonb),
         u.tweede_email is not null   -- enkel of er één is, nooit het adres zelf
  from public.uitnodigingen u where u.code = p_code;
$$;
revoke all on function public.uitnodiging_info(text) from public;
grant execute on function public.uitnodiging_info(text) to anon, authenticated;

-- Een ouder vult bij het toevoegen van een kind het adres van een tweede ouder in. Dat kan één keer per gezin, vlak nadat
-- een lid van dat gezin een account kreeg. Wijzigen of wissen doet de beheerder.
create or replace function public.zet_tweede_ouder(p_email text)
returns boolean language plpgsql security definer set search_path = public as $$
declare
  adres text := lower(trim(p_email));
begin
  if adres !~ '^[^[:space:]@,;<>]+@[^[:space:]@,;<>]+[.][^[:space:]@,;<>]+$' or length(adres) > 200 then
    raise exception 'Dat e-mailadres klopt niet.';
  end if;
  update public.uitnodigingen u set tweede_email = adres
  from public.gezin_leden g
  where g.speler = auth.uid() and g.code = u.code and g.toestemming_op > now() - interval '15 minutes'
    and u.tweede_email is null and lower(u.email) <> adres;
  return found;
end $$;
revoke all on function public.zet_tweede_ouder(text) from public, anon;
grant execute on function public.zet_tweede_ouder(text) to authenticated;

-- Controle bij elk nieuw account: alleen met een geldige gezinslink, met plaats voor nog een kind,
-- met een login die bij het adres van de ouder hoort, en met toestemming van een ouder of voogd.
drop trigger if exists bij_nieuw_account_uitnodiging on auth.users;
create or replace function public.controleer_uitnodiging()
returns trigger language plpgsql security definer set search_path = public as $$
declare
  c text := new.raw_user_meta_data ->> 'uitnodiging';
  u public.uitnodigingen;
begin
  if c is null then
    raise exception 'Een nieuw account kan je enkel maken met een gezinslink.';
  end if;
  select * into u from public.uitnodigingen where code = c for update;
  if not found or u.geldig_tot <= now() then
    raise exception 'Deze gezinslink is niet (meer) geldig.';
  end if;
  if new.raw_user_meta_data ->> 'rol' = 'ouder' then
    -- De ouder zelf: met het eigen adres van de uitnodiging, en maar één keer.
    if lower(new.email) <> lower(u.email) then
      raise exception 'Deze login hoort niet bij de gezinslink.';
    end if;
    if exists (select 1 from public.gezin_leden where code = c and ouder) then
      raise exception 'Met deze gezinslink speelt de ouder al mee.';
    end if;
  else
    if (select count(*) from public.gezin_leden where code = c and not ouder) >= u.max_kinderen then
      raise exception 'Met deze gezinslink kunnen geen kinderen meer bijkomen.';
    end if;
    if lower(new.email) not like lower(split_part(u.email, '@', 1)) || '+kdk-%@' || lower(split_part(u.email, '@', 2)) then
      raise exception 'Deze login hoort niet bij de gezinslink.';
    end if;
  end if;
  if coalesce(new.raw_user_meta_data ->> 'toestemming', '') <> 'ja' or coalesce(new.raw_user_meta_data ->> 'voornaam', '') = '' then
    raise exception 'Zonder toestemming van een ouder of voogd kan je geen account maken.';
  end if;
  return new;
end $$;
create trigger bij_nieuw_account_uitnodiging before insert on auth.users
  for each row execute function public.controleer_uitnodiging();

-- Na het aanmaken: het kind aan het gezin koppelen, en het niveau volgens de leeftijd (vanaf 15 jaar: verdieping).
drop trigger if exists bij_nieuw_account_koppel on auth.users;
create or replace function public.na_uitnodiging()
returns trigger language plpgsql security definer set search_path = public as $$
declare
  c text := new.raw_user_meta_data ->> 'uitnodiging';
  jaar int := nullif(new.raw_user_meta_data ->> 'geboortejaar', '')::int;
  naam text := new.raw_user_meta_data ->> 'voornaam';
begin
  if c is null then return new; end if;
  insert into public.gezin_leden (speler, code, voornaam, geboortejaar, login, ouder, toestemming_naam, toestemming_tekst)
  values (new.id, c, naam, jaar, lower(new.email), coalesce(new.raw_user_meta_data ->> 'rol', '') = 'ouder',
          new.raw_user_meta_data ->> 'toestemming_naam', new.raw_user_meta_data ->> 'toestemming_tekst');
  insert into public.profielen (id, niveau, weergavenaam)
  values (new.id, case when jaar is not null and extract(year from now())::int - jaar >= 15 then 'verdieping' else 'basis' end, naam)
  on conflict (id) do update set niveau = excluded.niveau,
    weergavenaam = coalesce(public.profielen.weergavenaam, excluded.weergavenaam);
  return new;
end $$;
create trigger bij_nieuw_account_koppel after insert on auth.users
  for each row execute function public.na_uitnodiging();

-- ---------------------------------------------------------------------------
-- Vergelijken binnen het gezin: wie met dezelfde gezinslink speelt, ziet elkaars bonusportefeuille en naam.
-- (Voer eerst supabase/bonus.sql uit, daarna dit bestand.)
-- ---------------------------------------------------------------------------
create or replace function public.zelfde_gezin(p_speler uuid)
returns boolean language sql security definer set search_path = public stable as $$
  select exists (select 1 from public.gezin_leden a join public.gezin_leden b on a.code = b.code
                 where a.speler = auth.uid() and b.speler = p_speler);
$$;
revoke all on function public.zelfde_gezin(uuid) from public;
grant execute on function public.zelfde_gezin(uuid) to authenticated;

drop policy if exists gezin_leden_lezen on public.gezin_leden;
create policy gezin_leden_lezen on public.gezin_leden for select
  using (speler = auth.uid() or public.is_beheerder() or public.zelfde_gezin(speler));

drop policy if exists bonus_lezen on public.bonus_portefeuille;
create policy bonus_lezen on public.bonus_portefeuille for select
  using (speler = auth.uid() or public.is_beheerder() or public.zelfde_gezin(speler));

-- De beheerder kan bestaande accounts (van vóór de gezinslinks) aan een gezin koppelen, of ontkoppelen (p_code leeg).
create or replace function public.koppel_aan_gezin(p_speler uuid, p_code text, p_ouder boolean default false)
returns void language plpgsql security definer set search_path = public as $$
declare
  u auth.users;
begin
  if not public.is_beheerder() then raise exception 'Alleen voor de beheerder'; end if;
  if p_code is null or p_code = '' then
    delete from public.gezin_leden where speler = p_speler;
    return;
  end if;
  select * into u from auth.users where id = p_speler;
  insert into public.gezin_leden (speler, code, voornaam, geboortejaar, login, ouder, toestemming_naam, toestemming_tekst)
  values (p_speler, p_code,
          coalesce(nullif(u.raw_user_meta_data ->> 'voornaam', ''), (select weergavenaam from public.profielen where id = p_speler), 'Speler'),
          nullif(u.raw_user_meta_data ->> 'geboortejaar', '')::int, lower(u.email), p_ouder, 'beheerder', 'Gekoppeld door de beheerder')
  on conflict (speler) do update set code = excluded.code, ouder = excluded.ouder;
end $$;
revoke all on function public.koppel_aan_gezin(uuid, text, boolean) from public;
grant execute on function public.koppel_aan_gezin(uuid, text, boolean) to authenticated;

notify pgrst, 'reload schema';
