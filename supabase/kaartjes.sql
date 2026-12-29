-- Persoonlijk kaartje per speler: een tekst bij de start, een tekst als de kluis opengaat, en bij elk een eigen opname en foto.
-- Uitvoeren in Supabase › SQL Editor (één keer). Veilig om opnieuw te draaien. Namen, teksten, opnames en foto's staan
-- enkel in de databank, nooit in de (openbare) code. Alleen de speler zelf en de beheerder kunnen ze lezen.

create table if not exists public.kaartjes (
  speler       uuid primary key references auth.users(id) on delete cascade,
  kaart        text,                         -- het kaartje bij de start
  kluis        text,                         -- de tekst als de kluis opengaat
  audio_kaart  text check (length(audio_kaart) < 6000000), -- opname als data-URL
  audio_kluis  text check (length(audio_kluis) < 6000000),
  heeft_audio_kaart boolean generated always as (audio_kaart is not null) stored,
  heeft_audio_kluis boolean generated always as (audio_kluis is not null) stored
);
-- Foto's, ook als de tabel al bestond.
alter table public.kaartjes
  add column if not exists foto_kaart text check (length(foto_kaart) < 3000000), -- foto als data-URL
  add column if not exists foto_kluis text check (length(foto_kluis) < 3000000);
alter table public.kaartjes
  add column if not exists heeft_foto_kaart boolean generated always as (foto_kaart is not null) stored,
  add column if not exists heeft_foto_kluis boolean generated always as (foto_kluis is not null) stored;
alter table public.kaartjes enable row level security;

drop policy if exists kaartjes_lezen on public.kaartjes;
create policy kaartjes_lezen on public.kaartjes for select using (speler = auth.uid() or public.is_beheerder());
drop policy if exists kaartjes_maken on public.kaartjes;
create policy kaartjes_maken on public.kaartjes for insert with check (public.is_beheerder());
drop policy if exists kaartjes_wijzigen on public.kaartjes;
create policy kaartjes_wijzigen on public.kaartjes for update using (public.is_beheerder()) with check (public.is_beheerder());
drop policy if exists kaartjes_wissen on public.kaartjes;
create policy kaartjes_wissen on public.kaartjes for delete using (public.is_beheerder());

revoke all on public.kaartjes from anon;
grant select, insert, update, delete on public.kaartjes to authenticated;
notify pgrst, 'reload schema';
