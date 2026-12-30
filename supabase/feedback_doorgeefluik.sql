-- Doorgeefluik: laat een privé-repo op GitHub enkel de feedback ophalen en afvinken, met een eigen code.
-- Geen namen, e-mailadressen, leeftijden of resultaten; wel ouder of kind en basis of verdieping.
-- Uitvoeren in Supabase › SQL Editor, na feedback.sql. Mag opnieuw. Uitleg: docs/feedback-doorgeefluik.md.

create table if not exists meting_intern.feedbackcode (id int primary key default 1 check (id = 1), hash text not null, gemaakt timestamptz not null default now());
revoke all on meting_intern.feedbackcode from public, anon, authenticated, service_role;

-- Maakt een nieuwe code en toont ze één keer. De databank bewaart enkel de afdruk (hash); een vorige code vervalt meteen.
create or replace function meting_intern.nieuwe_feedbackcode() returns text
language plpgsql security definer set search_path = '' as $$
declare c text := replace(pg_catalog.gen_random_uuid()::text || pg_catalog.gen_random_uuid()::text, '-', '');
begin
  insert into meting_intern.feedbackcode (id, hash) values (1, encode(sha256(convert_to(c, 'UTF8')), 'hex'))
  on conflict (id) do update set hash = excluded.hash, gemaakt = now();
  return c;
end $$;
revoke all on function meting_intern.nieuwe_feedbackcode() from public, anon, authenticated, service_role;

create or replace function meting_intern.feedbackcode_klopt(p_code text) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from meting_intern.feedbackcode f where f.hash = encode(sha256(convert_to(coalesce(p_code, ''), 'UTF8')), 'hex'));
$$;
revoke all on function meting_intern.feedbackcode_klopt(text) from public, anon, authenticated, service_role;

-- Alle open meldingen, en wat de laatste 60 dagen opgelost werd (om het kaartje op GitHub te sluiten).
create or replace function public.feedback_ophalen(p_code text) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
begin
  if not meting_intern.feedbackcode_klopt(p_code) then raise exception 'Code klopt niet'; end if;
  return (select coalesce(jsonb_agg(to_jsonb(t) order by t.tijd), '[]'::jsonb) from (
    select f.id, f.tijd, f.soort, f.tekst, f.plaats, f.scherm, f.level, f.onderdeel, f.zin, f.vraag, f.versie, f.toestel, f.os, f.browser, f.kleur, f.opgelost,
           case when f.speler is null then null when p.rol = 'beheerder' then 'beheerder'
                when gl.ouder or (u.raw_user_meta_data ->> 'rol') = 'ouder' then 'ouder' else 'kind' end as wie,
           p.niveau
      from public.feedback f
      left join public.profielen p on p.id = f.speler
      left join auth.users u on u.id = f.speler
      left join public.gezin_leden gl on gl.speler = f.speler
     where not f.opgelost or f.opgelost_op > now() - interval '60 days'
     order by f.tijd desc limit 500) t);
end $$;

create or replace function public.feedback_afvinken(p_code text, p_ids text[]) returns int
language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  if not meting_intern.feedbackcode_klopt(p_code) then raise exception 'Code klopt niet'; end if;
  update public.feedback set opgelost = true, opgelost_op = now() where id::text = any (p_ids) and not opgelost;
  get diagnostics n = row_count; return n;
end $$;
revoke all on function public.feedback_ophalen(text) from public; revoke all on function public.feedback_afvinken(text, text[]) from public;
grant execute on function public.feedback_ophalen(text) to anon; grant execute on function public.feedback_afvinken(text, text[]) to anon;
