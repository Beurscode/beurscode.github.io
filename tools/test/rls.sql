\set ON_ERROR_STOP 0
alter table auth.users disable trigger bij_nieuw_account_uitnodiging;
insert into auth.users (id, email, raw_user_meta_data) values
 ('aaaaaaaa-0000-0000-0000-000000000001','a@x.be','{"voornaam":"A","geboortejaar":2012}'),
 ('bbbbbbbb-0000-0000-0000-000000000002','b@x.be','{"voornaam":"B","geboortejaar":2011}'),
 ('cccccccc-0000-0000-0000-000000000003','c@x.be','{}') on conflict do nothing;
insert into public.profielen (id) values ('aaaaaaaa-0000-0000-0000-000000000001'),('bbbbbbbb-0000-0000-0000-000000000002'),('cccccccc-0000-0000-0000-000000000003') on conflict do nothing;
update public.profielen set rol='beheerder' where id='cccccccc-0000-0000-0000-000000000003';
-- Speler A
set role authenticated; set request.jwt.claim.sub = 'aaaaaaaa-0000-0000-0000-000000000001';
insert into public.gebeurtenissen (uid, speler, soort, level, waarde, tijd_toestel) values ('u1','aaaaaaaa-0000-0000-0000-000000000001','level_gestart',1,'{"hervat":false}', now());
insert into public.gebeurtenissen (uid, speler, soort, level, waarde) values ('u1','aaaaaaaa-0000-0000-0000-000000000001','level_gestart',1,'{"hervat":false}') on conflict (uid) do nothing; -- dubbel: genegeerd
insert into public.gebeurtenissen (uid, speler, soort, waarde) values ('u2','aaaaaaaa-0000-0000-0000-000000000001','level_gestart','{"naam":"Lotte"}'); -- onbekend veld: valt weg
insert into public.gebeurtenissen (uid, speler, soort) values ('u3','aaaaaaaa-0000-0000-0000-000000000001','iets_anders'); -- onbekende soort: fout
insert into public.gebeurtenissen (uid, speler, soort) values ('u4','bbbbbbbb-0000-0000-0000-000000000002','app_geopend'); -- voor iemand anders: geweigerd
insert into public.gebeurtenissen (uid, speler, soort, tijd) values ('u5','aaaaaaaa-0000-0000-0000-000000000001','app_geopend', '2020-01-01'); -- tijd wordt servertijd
insert into public.bezoeken (id, speler, actief_s, schermen) values ('bezoek-a-1','aaaaaaaa-0000-0000-0000-000000000001', 30, '[["leerpad",5000]]');
insert into public.bezoeken (id, speler, actief_s, schermen) values ('bezoek-a-1','aaaaaaaa-0000-0000-0000-000000000001', 90, '[["leerpad",5000],["level",40000]]')
  on conflict (id) do update set actief_s = excluded.actief_s, schermen = excluded.schermen;
insert into public.bezoeken (id, speler, actief_s) values ('bezoek-a-1','aaaaaaaa-0000-0000-0000-000000000001', 10) on conflict (id) do update set actief_s = excluded.actief_s; -- mag niet dalen
insert into public.antwoorden (speler, level, vraag, soort, gekozen, juist, duur_ms, poging, uid) values ('aaaaaaaa-0000-0000-0000-000000000001',1,'B1','basis','x',true,4200,1,'a1');
insert into public.antwoorden (speler, level, vraag, soort, gekozen, juist, duur_ms, poging, uid) values ('aaaaaaaa-0000-0000-0000-000000000001',1,'B1','basis','x',true,4200,1,'a1') on conflict (uid) do nothing;
select 'A ziet eigen gebeurtenissen (verwacht 0: enkel beheerder leest)', count(*) from public.gebeurtenissen;
select 'A ziet bezoeken', count(*) from public.bezoeken;
select 'A leest dashboard?' ; select count(*) from dashboard.bezoeken;
select 'A leest geheim?'; select count(*) from meting_intern.geheim;
select 'A zet test?'; select public.zet_test('aaaaaaaa-0000-0000-0000-000000000001', true);
-- Speler B
set request.jwt.claim.sub = 'bbbbbbbb-0000-0000-0000-000000000002';
select 'B ziet bezoeken van A (verwacht 0)', count(*) from public.bezoeken;
update public.bezoeken set actief_s = 9999 where id = 'bezoek-a-1';
insert into public.bezoeken (id, speler, actief_s) values ('bezoek-a-1','bbbbbbbb-0000-0000-0000-000000000002', 5) on conflict (id) do update set actief_s = excluded.actief_s;
select 'B ziet antwoorden van A (verwacht 0)', count(*) from public.antwoorden;
reset role;
select 'TOTAAL gebeurtenissen (verwacht 2: u1, u5)', count(*), string_agg(uid || ':' || (tijd > now() - interval '1 minute')::text, ',') from public.gebeurtenissen;
select 'BEZOEK', actief_s, jsonb_array_length(schermen), speler from public.bezoeken;
select 'ANTWOORDEN (verwacht 1)', count(*) from public.antwoorden;
-- Anoniem
set role anon; set request.jwt.claim.sub = '';
insert into public.gebeurtenissen (uid, soort, waarde) values ('n1','link_geopend','{"code":"abc123"}');
insert into public.gebeurtenissen (uid, soort) values ('n2','app_geopend');
reset role;
select 'ANONIEM (verwacht 1 link_geopend)', count(*) from public.gebeurtenissen where speler is null;
-- Dashboardlezer
set role dashboard_lezer;
select 'LEZER bezoeken', count(*) from dashboard.bezoeken;
select 'LEZER verbeteren', count(*) from dashboard.verbeteren;
select 'LEZER trechter', count(*) from dashboard.trechter;
select 'LEZER mag tabel lezen?'; select count(*) from public.gebeurtenissen;
select 'LEZER geheim?'; select * from meting_intern.geheim;
reset role;
-- Account wissen: alles ontkoppeld
delete from auth.users where id = 'aaaaaaaa-0000-0000-0000-000000000001';
select 'NA WISSEN gebeurtenissen met speler/bezoek', count(*) filter (where speler is not null or bezoek is not null), count(*) from public.gebeurtenissen;
select 'NA WISSEN bezoeken met speler', count(*) filter (where speler is not null), count(*) from public.bezoeken;
select 'NA WISSEN antwoorden met speler', count(*) filter (where speler is not null), count(*) from public.antwoorden;
