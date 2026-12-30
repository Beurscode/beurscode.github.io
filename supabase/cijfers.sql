-- Cijferpagina (app/cijfers): geeft de overzichten uit het schema 'dashboard' aan de beheerder, en aan niemand anders.
-- Uitvoeren in Supabase › SQL Editor, na statistieken.sql, meting.sql en feedback.sql. Mag opnieuw.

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

-- De smileyvraag (na level 2, level 9 en de eindtest): score 1 tot 5
insert into public.meting_lijst (soort, velden) values ('tevreden', '{score}') on conflict (soort) do update set velden = excluded.velden;

-- De losse rijen voor het dashboard, compact en zonder id's of e-mailadressen. De pagina rekent er zelf mee, zodat
-- filteren op periode of groep en nieuwe grafieken geen nieuwe SQL vragen. Enkel voor de beheerder, enkel lezen.
-- Spelers krijgen een volgnummer; hun naam staat één keer in 'spelers' (voornaam of schuilnaam, zie meting.sql).
create or replace function public.cijfers_rijen(p_dagen int default 365) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare sinds timestamptz := now() - make_interval(days => greatest(1, least(coalesce(p_dagen, 365), 400))); grens int := 60000;
begin
  if not coalesce(public.is_beheerder(), false) then raise exception 'Alleen voor de beheerder'; end if;
  return (
    with s as materialized (select e.id, (row_number() over (order by p.aangemaakt, e.id))::int as k, dashboard.schuilnaam(e.id) as naam, p.aangemaakt
                 from meting_intern.echt e join public.profielen p on p.id = e.id),
    a as materialized (select s.k, x.level, x.vraag, x.soort, x.juist, x.poging, x.duur_ms, left(x.gekozen, 200) as gekozen, x.tijd, x.id
                 from public.antwoorden x join s on s.id = x.speler where x.tijd > sinds order by x.id desc limit grens),
    t as materialized (select q.gekozen, (row_number() over (order by q.gekozen) - 1)::int as nr from (select distinct a.gekozen from a where a.gekozen is not null) q),
    g as materialized (select s.k, x.soort, x.level, x.waarde, x.tijd, x.id, x.os, x.browser, x.versie, x.online
                 from public.gebeurtenissen x join s on s.id = x.speler where x.tijd > sinds and x.soort <> 'app_geopend' order by x.id desc limit grens)
    select jsonb_build_object(
      'nu', extract(epoch from now())::bigint,
      'afgekapt', (select count(*) from a) >= grens or (select count(*) from g) >= grens,
      'spelers', (select coalesce(jsonb_agg((to_jsonb(d) - 'speler') || jsonb_build_object('k', s.k, 'naam', s.naam, 'sinds', extract(epoch from s.aangemaakt)::bigint) order by s.k), '[]'::jsonb)
                    from s join dashboard.spelersprofiel d on d.speler = s.naam),
      'voortgang', (select coalesce(jsonb_agg(jsonb_build_array(s.k, v.level, v.sterren, v.basis_juist, v.basis_totaal, v.extra_juist, v.extra_totaal, v.herhalingen, v.afgewerkt,
                      extract(epoch from v.afgewerkt_op)::bigint) order by s.k, v.level), '[]'::jsonb) from public.voortgang v join s on s.id = v.speler),
      'gekozen', (select coalesce(jsonb_agg(t.gekozen order by t.nr), '[]'::jsonb) from t),
      'antwoorden', (select coalesce(jsonb_agg(jsonb_build_array(a.k, a.level, a.vraag, a.soort, a.juist, a.poging, round(a.duur_ms / 1000.0, 1), t.nr, extract(epoch from a.tijd)::bigint) order by a.id), '[]'::jsonb)
                      from a left join t on t.gekozen = a.gekozen),
      'gebeurtenissen', (select coalesce(jsonb_agg(jsonb_build_array(g.k, g.soort, g.level, g.waarde, extract(epoch from g.tijd)::bigint) order by g.id), '[]'::jsonb) from g where g.soort <> 'fout'),
      'fouten', (select coalesce(jsonb_agg(jsonb_build_array(g.k, extract(epoch from g.tijd)::bigint, coalesce(g.waarde ->> 'soort', 'js'), left(g.waarde ->> 'bericht', 160), left(g.waarde ->> 'bron', 80),
                      g.waarde ->> 'scherm', g.level, g.versie, g.os, g.browser) order by g.id), '[]'::jsonb) from g
                  where g.soort = 'fout' and not (g.online is false and coalesce(g.waarde ->> 'soort', 'js') in ('audio', 'db'))),
      'bezoeken', (select coalesce(jsonb_agg(jsonb_build_array(s.k, extract(epoch from b.begin_server)::bigint, b.actief_s, b.keer_open, b.laatste_scherm, b.schermen, b.toestel, b.os, b.browser, b.versie, b.laadtijd_ms, b.beginscherm,
                      extract(epoch from b.laatst_server)::bigint) order by b.begin_server), '[]'::jsonb) from public.bezoeken b join s on s.id = b.speler where b.begin_server > sinds),
      'feedback', (select coalesce(jsonb_agg(jsonb_build_object('k', s.k, 't', extract(epoch from f.tijd)::bigint, 'soort', f.soort, 'tekst', f.tekst, 'plaats', f.plaats, 'scherm', f.scherm, 'level', f.level,
                      'onderdeel', f.onderdeel, 'zin', f.zin, 'vraag', f.vraag, 'os', f.os, 'versie', f.versie, 'opgelost', f.opgelost) order by f.tijd desc), '[]'::jsonb)
                    from public.feedback f left join s on s.id = f.speler where f.tijd > sinds)));
end $$;
revoke all on function public.cijfers_rijen(int) from public, anon;
grant execute on function public.cijfers_rijen(int) to authenticated;

do $$ begin
  if exists (select from pg_roles where rolname = 'dashboard_lezer') then
    grant select on dashboard.nu, dashboard.speeldagen, dashboard.speler_level to dashboard_lezer;
  end if;
end $$;
