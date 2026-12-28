-- Uitnodigingen: nieuwe gezinnen krijgen een persoonlijke link van de beheerder.
-- De ouder maakt met die link zelf een account, geeft toestemming en kiest een wachtwoord.
-- Uitvoeren in Supabase › SQL Editor (één keer). Veilig om opnieuw te draaien.
--
-- Daarna in Supabase › Authentication:
--   • Sign In / Providers › Email: 'Allow new users to sign up' AAN en 'Confirm email' UIT.
--     (Iemand zonder geldige uitnodiging kan toch geen account maken: dat houdt de controle hieronder tegen.)
--   • URL Configuration › Site URL: https://vangoolpieter.github.io/beleggingsapp/

create table if not exists public.uitnodigingen (
  code             text primary key,
  email            text not null,
  voornaam_ouder   text,
  voornaam_kind    text,
  niveau           text not null default 'basis' check (niveau in ('basis', 'verdieping')),
  aangemaakt       timestamptz not null default now(),
  verstuurd_op     timestamptz,
  gebruikt_op      timestamptz,
  speler           uuid references auth.users(id) on delete set null,
  toestemming_op   timestamptz,
  toestemming_naam text,
  toestemming_tekst text
);

alter table public.uitnodigingen enable row level security;
drop policy if exists uitnodigingen_beheer on public.uitnodigingen;
create policy uitnodigingen_beheer on public.uitnodigingen for all
  using (public.is_beheerder()) with check (public.is_beheerder());
grant select, insert, update, delete on public.uitnodigingen to authenticated;

-- Wat de welkomstpagina mag weten over één uitnodiging (zonder in te loggen): enkel via de code.
create or replace function public.uitnodiging_info(p_code text)
returns table (email text, voornaam_ouder text, voornaam_kind text, geldig boolean)
language sql security definer set search_path = public stable as $$
  select u.email, u.voornaam_ouder, u.voornaam_kind, u.gebruikt_op is null
  from public.uitnodigingen u where u.code = p_code;
$$;
revoke all on function public.uitnodiging_info(text) from public;
grant execute on function public.uitnodiging_info(text) to anon, authenticated;

-- Controle bij elk nieuw account: alleen met een geldige, ongebruikte uitnodiging voor dat e-mailadres,
-- en met toestemming van een ouder of voogd.
create or replace function public.controleer_uitnodiging()
returns trigger language plpgsql security definer set search_path = public as $$
declare
  c text := new.raw_user_meta_data ->> 'uitnodiging';
  u public.uitnodigingen;
begin
  if c is null then
    raise exception 'Een nieuw account kan je enkel maken met een uitnodiging.';
  end if;
  select * into u from public.uitnodigingen where code = c for update;
  if not found or u.gebruikt_op is not null or lower(u.email) <> lower(new.email) then
    raise exception 'Deze uitnodiging is niet (meer) geldig.';
  end if;
  if coalesce(new.raw_user_meta_data ->> 'toestemming', '') <> 'ja' then
    raise exception 'Zonder toestemming van een ouder of voogd kan je geen account maken.';
  end if;
  update public.uitnodigingen
     set gebruikt_op = now(), toestemming_op = now(),
         toestemming_naam = new.raw_user_meta_data ->> 'toestemming_naam',
         toestemming_tekst = new.raw_user_meta_data ->> 'toestemming_tekst'
   where code = c;
  return new;
end $$;

drop trigger if exists bij_nieuw_account_uitnodiging on auth.users;
create trigger bij_nieuw_account_uitnodiging before insert on auth.users
  for each row execute function public.controleer_uitnodiging();

-- Na het aanmaken: de speler koppelen aan de uitnodiging en het niveau overnemen.
create or replace function public.na_uitnodiging()
returns trigger language plpgsql security definer set search_path = public as $$
declare
  c text := new.raw_user_meta_data ->> 'uitnodiging';
  n text;
begin
  if c is null then return new; end if;
  update public.uitnodigingen set speler = new.id where code = c returning niveau into n;
  insert into public.profielen (id, niveau, weergavenaam)
  values (new.id, coalesce(n, 'basis'), (select voornaam_kind from public.uitnodigingen where code = c))
  on conflict (id) do update set niveau = excluded.niveau,
    weergavenaam = coalesce(public.profielen.weergavenaam, excluded.weergavenaam);
  return new;
end $$;

drop trigger if exists bij_nieuw_account_koppel on auth.users;
create trigger bij_nieuw_account_koppel after insert on auth.users
  for each row execute function public.na_uitnodiging();
