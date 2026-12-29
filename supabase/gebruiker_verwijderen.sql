-- De beheerder verwijdert een account (Ik › Beheer › Account verwijderen).
-- Eén keer uitvoeren in de SQL Editor van Supabase.
-- Alles van die speler verdwijnt mee: profiel, voortgang, antwoorden, code, kaartje, portefeuille,
-- pushmeldingen en gezinskoppeling (die tabellen verwijzen allemaal met 'on delete cascade' naar het account).
-- Gebruiksgegevens blijven, maar zonder koppeling aan de speler ('on delete set null').

create or replace function public.verwijder_gebruiker(p_speler uuid)
returns void language plpgsql security definer set search_path = public, auth as $$
begin
  if not public.is_beheerder() then raise exception 'Alleen voor de beheerder'; end if;
  if p_speler = auth.uid() then raise exception 'Je kan je eigen account niet verwijderen'; end if;
  if exists (select 1 from public.profielen where id = p_speler and rol = 'beheerder') then
    raise exception 'Een beheerder kan je hier niet verwijderen';
  end if;
  delete from auth.users where id = p_speler;
end $$;

revoke execute on function public.verwijder_gebruiker(uuid) from public, anon;
grant execute on function public.verwijder_gebruiker(uuid) to authenticated;
