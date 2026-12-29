-- Pushmeldingen op de gsm van een speler (enkel als die dat zelf aanzet): herinnering na 3 dagen zonder level, en het maandrapport.
-- Uitvoeren in Supabase › SQL Editor (één keer). Veilig om opnieuw te draaien.

-- Eén toestel per rij. Het adres (endpoint) komt van de browser: Google, Apple, Mozilla of Microsoft.
create table if not exists public.push_toestellen (
  endpoint    text primary key check (endpoint ~ '^https://' and length(endpoint) < 1000),
  speler      uuid not null references auth.users(id) on delete cascade,
  p256dh      text not null check (length(p256dh) < 200),
  auth        text not null check (length(auth) < 100),
  aangemaakt  timestamptz not null default now()
);
-- Het sleutelpaar waarmee onze meldingen ondertekend worden. De dagelijkse job maakt het één keer aan.
create table if not exists public.push_sleutel (
  id       int primary key default 1 check (id = 1),
  publiek  text not null,
  geheim   text not null
);
-- Geen regels voor gewone gebruikers: enkel de functies hieronder en de dagelijkse job kunnen erbij.
alter table public.push_toestellen enable row level security;
alter table public.push_sleutel enable row level security;
revoke all on public.push_toestellen, public.push_sleutel from anon, authenticated;
grant select, delete on public.push_toestellen to service_role;
grant select, insert on public.push_sleutel to service_role;
-- Herinnering na 3 dagen zonder nieuw level: de dagelijkse job leest wanneer elk level afgewerkt werd.
grant select on public.voortgang to service_role;

create or replace function public.push_publiek()
returns text language sql security definer set search_path = public stable as $$ select publiek from public.push_sleutel where id = 1 $$;

create or replace function public.push_aan(p_endpoint text, p_p256dh text, p_auth text)
returns void language plpgsql security definer set search_path = public as $$
begin
  if auth.uid() is null then raise exception 'Niet ingelogd'; end if;
  insert into public.push_toestellen (endpoint, speler, p256dh, auth) values (p_endpoint, auth.uid(), p_p256dh, p_auth)
  on conflict (endpoint) do update set speler = excluded.speler, p256dh = excluded.p256dh, auth = excluded.auth, aangemaakt = now();
  -- Hoogstens 5 toestellen per speler: de oudste vallen weg.
  delete from public.push_toestellen where speler = auth.uid() and endpoint not in
    (select endpoint from public.push_toestellen where speler = auth.uid() order by aangemaakt desc, (endpoint = p_endpoint) desc limit 5);
end $$;

create or replace function public.push_uit(p_endpoint text)
returns void language sql security definer set search_path = public as $$
  delete from public.push_toestellen where endpoint = p_endpoint and speler = auth.uid() $$;

revoke all on function public.push_publiek(), public.push_aan(text, text, text), public.push_uit(text) from public, anon;
grant execute on function public.push_publiek(), public.push_aan(text, text, text), public.push_uit(text) to authenticated;
notify pgrst, 'reload schema';
