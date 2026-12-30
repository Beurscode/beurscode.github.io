-- Cijferpagina (app/cijfers): geeft de overzichten uit het schema 'dashboard' aan de beheerder, en aan niemand anders.
-- Eén keer uitvoeren in Supabase › SQL Editor, na statistieken.sql, meting.sql en feedback.sql. Mag opnieuw.

-- Waar zit elke speler nu
create or replace view dashboard.nu as
select distinct on (b.speler) dashboard.schuilnaam(b.speler) as speler, b.laatst_server as laatst, b.laatste_scherm as scherm
from public.bezoeken b
where b.speler in (select id from meting_intern.echt)
order by b.speler, b.laatst_server desc;

-- Speeltijd per speler per dag (laatste 60 dagen, Belgische tijd)
create or replace view dashboard.speeldagen as
select dashboard.schuilnaam(b.speler) as speler, meting_intern.be(b.begin_server)::date as dag,
       count(*) as bezoeken, round(sum(b.actief_s) / 60.0, 1) as actief_min
from public.bezoeken b
where b.speler in (select id from meting_intern.echt) and b.begin_server > now() - interval '60 days'
group by b.speler, 2;

-- Resultaat per speler per level (17 = eindtest, 101 en hoger = bonus)
create or replace view dashboard.speler_level as
select dashboard.schuilnaam(v.speler) as speler, v.level, v.sterren, v.basis_juist, v.basis_totaal, v.extra_juist, v.extra_totaal,
       v.herhalingen, v.afgewerkt, meting_intern.be(v.afgewerkt_op) as afgewerkt_op,
       (select round((e.waarde ->> 'actief_s')::numeric / 60, 1) from public.gebeurtenissen e
         where e.speler = v.speler and e.level = v.level and e.soort = 'level_afgewerkt' and e.waarde ? 'actief_s'
         order by e.tijd desc limit 1) as actief_min
from public.voortgang v where v.speler in (select id from meting_intern.echt);

-- Eén oproep voor alle overzichten. Enkel overzichten uit 'dashboard' die echt bestaan, enkel voor de beheerder, enkel lezen.
create or replace function public.cijfers(p_lijst text[]) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare naam text; deel jsonb; uit jsonb := '{}'::jsonb;
begin
  if not coalesce(public.is_beheerder(), false) then raise exception 'Alleen voor de beheerder'; end if;
  if coalesce(array_length(p_lijst, 1), 0) > 40 then raise exception 'Te veel overzichten'; end if;
  for naam in select v.viewname from pg_catalog.pg_views v where v.schemaname = 'dashboard' and v.viewname = any (p_lijst) loop
    execute format('select coalesce(jsonb_agg(to_jsonb(t)), ''[]''::jsonb) from (select * from dashboard.%I limit 5000) t', naam) into deel;
    uit := uit || jsonb_build_object(naam, deel);
  end loop;
  return uit;
end $$;
revoke all on function public.cijfers(text[]) from public, anon;
grant execute on function public.cijfers(text[]) to authenticated;

do $$ begin
  if exists (select from pg_roles where rolname = 'dashboard_lezer') then
    grant select on dashboard.nu, dashboard.speeldagen, dashboard.speler_level to dashboard_lezer;
  end if;
end $$;
