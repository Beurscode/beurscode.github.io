-- Uitnodigingsmails vanzelf versturen vanaf het adres van Beurscode.
-- Uitvoeren in Supabase › SQL Editor (één keer, na uitnodigingen.sql). Veilig om opnieuw te draaien.
--
-- De beheerder tikt in de app op 'Mail versturen': de mail komt in de wachtrij (mail_gevraagd_op). De taak
-- 'Uitnodigingsmails' in GitHub (tools/uitnodiging_mail.py) verstuurt ze en vult verstuurd_op in.
-- Enkel de beheerder kan iets in de wachtrij zetten: de toegangsregel van uitnodigingen.sql geldt ook hier.
alter table public.uitnodigingen add column if not exists mail_gevraagd_op timestamptz;
alter table public.uitnodigingen add column if not exists mail_onderwerp text;
alter table public.uitnodigingen add column if not exists mail_tekst text;
alter table public.uitnodigingen add column if not exists mail_fout text;

grant select, update (verstuurd_op, mail_gevraagd_op, mail_onderwerp, mail_tekst, mail_fout) on public.uitnodigingen to service_role;

notify pgrst, 'reload schema';
