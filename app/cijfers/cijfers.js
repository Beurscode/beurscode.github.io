// Cijferpagina voor de beheerder. De gegevens komen uit public.cijfers() (supabase/cijfers.sql), die enkel de beheerder antwoordt.
// Een extra overzicht tonen? Zet de naam uit het schema 'dashboard' in LIJST: daar is geen nieuwe SQL voor nodig.
import { SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY } from '../js/config.js';

const LIJST = ['week', 'spelersprofiel', 'nu', 'speeldagen', 'speler_level', 'levelgebruik', 'trechter', 'vraagdetail', 'gekozen_antwoorden', 'stopplaatsen_detail', 'feedback', 'foutgroepen'];
// Eigen sessie, los van de app: hier in- of uitloggen verandert niets aan wie op dit toestel in de app zit.
const sb = window.supabase.createClient(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY, { auth: { persistSession: true, autoRefreshToken: true, storageKey: 'kdk-cijfers' } });
const pagina = document.getElementById('pagina'); const tip = document.getElementById('tip');

function h(naam, attrs = {}, ...kinderen) {
  const el = document.createElement(naam);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === undefined || v === null || v === false) continue;
    if (k.startsWith('on')) el[k] = v; else if (k === 'style') Object.assign(el.style, v); else el.setAttribute(k, v === true ? '' : v);
  }
  el.append(...kinderen.flat(3).filter((x) => x !== null && x !== undefined && x !== false));
  return el;
}
const getal = (n, d = 0) => (n === null || n === undefined ? '–' : Number(n).toLocaleString('nl-BE', { maximumFractionDigits: d }));
const duur = (min) => (min === null || min === undefined ? '–' : min >= 60 ? `${Math.floor(Math.round(min) / 60)} u ${Math.round(min) % 60} min` : `${getal(min, min < 10 ? 1 : 0)} min`);
const meervoud = (n, een, meer) => `${getal(n)} ${Number(n) === 1 ? een : meer}`;
const levelNaam = (n) => (n === 17 ? 'Eindtest' : n > 100 ? `Bonus ${n - 100}` : `Level ${n}`);
const naamVan = (s) => String(s || 'onbekend').replace(/ · [0-9a-f]{4}$/, '');
const datum = (d) => new Date(d).toLocaleDateString('nl-BE', { day: 'numeric', month: 'short' });
const isoDag = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
function geleden(t) {
  if (!t) return 'nog niet';
  const m = Math.round((Date.now() - new Date(t)) / 60000);
  if (m < 3) return 'nu bezig'; if (m < 60) return `${m} min geleden`; if (m < 24 * 60) return `${Math.round(m / 60)} uur geleden`;
  return datum(t);
}
const ONDERDEEL = { start: 'start', opwarmer: 'opwarmer', terugblik: 'herhaling', simulatie: 'simulatie', vragen: 'vragen', afsluiting: 'afsluiting', getal: 'getal' };
const onderdeel = (o) => ONDERDEEL[o] || (/^blok(\d+)$/.test(o || '') ? `uitleg, deel ${o.slice(4)}` : o || '?');
const FB = { tekst: 'Tekst', werkt_niet: 'Werkt niet', geluid: 'Geluid', te_moeilijk: 'Te moeilijk', te_makkelijk: 'Te makkelijk', idee: 'Idee' };
const SCHERM = { leerpad: 'Leerpad', kluis: 'Kluis', ik: 'Ik', login: 'Inloggen', kennismaking: 'Kennismaking', installeren: 'Installeren', 'eindtest-intro': 'Eindtest, intro', 'eindtest-vragen': 'Eindtest, vragen' };
const scherm = (s) => { const m = /^L(\d+)-(.+)$/.exec(s || ''); return m ? `${levelNaam(Number(m[1]))}, ${onderdeel(m[2])}` : SCHERM[s] || s || '–'; };

function tabel(koppen, rijen) {
  const kop = koppen.map((k) => (typeof k === 'string' ? { t: k } : k));
  const cel = (c, i) => h('td', { class: kop[i]?.r ? 'r' : null }, c);
  return h('div', { class: 'schuif' }, h('table', {}, h('thead', {}, h('tr', {}, kop.map((k) => h('th', { class: k.r ? 'r' : null }, k.t)))),
    h('tbody', {}, rijen.map((r) => (r instanceof Node ? r : h('tr', {}, r.map(cel)))))));
}
const kaart = (titel, uitleg, breed, ...inhoud) => h('section', { class: `kaart${breed ? ' breed' : ''}` }, h('h2', {}, titel), uitleg && h('p', { class: 'zacht' }, uitleg), inhoud);
const leeg = (t) => h('p', { class: 'zacht', style: { marginTop: '10px' } }, t);
const balk = (deel) => h('div', { class: 'balk' }, h('i', { style: { width: `${Math.max(0, Math.min(100, deel * 100))}%` } }));
function metTip(el, tekst) {
  el.tabIndex = 0; el.setAttribute('aria-label', tekst);
  const toon = () => { const r = el.getBoundingClientRect(); tip.textContent = tekst; tip.hidden = false; const b = tip.offsetWidth / 2 + 6;
    tip.style.left = `${Math.max(b, Math.min(innerWidth - b, r.left + r.width / 2))}px`; tip.style.top = `${Math.max(50, r.top + 20)}px`; };
  el.onmouseenter = toon; el.onfocus = toon; el.onclick = toon; el.onmouseleave = el.onblur = () => { tip.hidden = true; };
  return el;
}

// ---------- De kaarten ----------
function tegels(D) {
  const w = [...D.week].sort((a, b) => (a.week < b.week ? 1 : -1)); const nu = w[0] || {}; const vorig = w[1] || {};
  const tegel = (naam, k, vorm = getal) => h('div', { class: 'kaart tegel' }, h('span', { class: 'zacht' }, naam), h('b', {}, vorm(nu[k] ?? 0)), h('span', { class: 'zacht' }, `vorige week: ${vorm(vorig[k] ?? 0)}`));
  return h('div', { class: 'tegels' }, tegel('Actieve spelers', 'actieve_spelers'), tegel('Bezoeken', 'bezoeken'), tegel('Speeltijd', 'actieve_uren', (u) => duur(u * 60)),
    tegel('Levels afgewerkt', 'levels_afgewerkt'), tegel('Nieuwe accounts', 'nieuwe_accounts'), tegel('Fouten in de app', 'fouten'));
}

const open = new Set(); let gekozenSpeler = null;
function spelers(D) {
  const nu = Object.fromEntries(D.nu.map((n) => [n.speler, n]));
  const lijst = D.spelersprofiel.filter((s) => s.telt_mee).sort((a, b) => String(nu[b.speler]?.laatst || '').localeCompare(String(nu[a.speler]?.laatst || '')));
  const rijen = lijst.flatMap((s) => {
    const n = nu[s.speler]; const lv = D.speler_level.filter((x) => x.speler === s.speler).sort((a, b) => a.level - b.level);
    const detail = h('tr', { class: 'detail', hidden: !open.has(s.speler) }, h('td', { colspan: 7 }, lv.length
      ? tabel(['', 'Sterren', { t: 'Basisvragen', r: 1 }, { t: 'Extra vragen', r: 1 }, { t: 'Herhaald', r: 1 }, { t: 'Speeltijd', r: 1 }, 'Klaar op'],
        lv.map((v) => [levelNaam(v.level), v.level <= 16 && v.sterren ? '★'.repeat(v.sterren) : '–', v.basis_totaal ? `${v.basis_juist}/${v.basis_totaal}` : '–', v.extra_totaal ? `${v.extra_juist}/${v.extra_totaal}` : '–', getal(v.herhalingen), duur(v.actief_min), v.afgewerkt && v.afgewerkt_op ? datum(v.afgewerkt_op) : '–']))
      : leeg('Nog geen level afgewerkt.')));
    const wissel = () => { detail.hidden = !detail.hidden; rij.setAttribute('aria-expanded', String(!detail.hidden)); if (detail.hidden) open.delete(s.speler); else open.add(s.speler); };
    const rij = h('tr', { class: 'klik', tabindex: 0, role: 'button', 'aria-expanded': String(open.has(s.speler)), onclick: wissel, onkeydown: (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); wissel(); } } },
      h('td', {}, naamVan(s.speler), h('div', { class: 'zacht', style: { fontWeight: 400 } }, [s.rol, s.leeftijd && `${s.leeftijd} jaar`, s.niveau].filter(Boolean).join(' · '))),
      h('td', {}, geleden(n?.laatst)), h('td', {}, n ? scherm(n.scherm) : '–'),
      h('td', { style: { minWidth: '110px' } }, `${getal(s.levels_af)} van 16`, balk(s.levels_af / 16)),
      h('td', { class: 'r' }, getal(s.sterren)), h('td', { class: 'r' }, duur(s.actieve_minuten)), h('td', { class: 'r' }, getal(s.bezoeken)));
    return [rij, detail];
  });
  return kaart('Per speler', 'Tik op een speler voor de resultaten per level.', true, rijen.length
    ? tabel(['Speler', 'Laatst actief', 'Laatste scherm', 'Levels klaar', { t: 'Sterren', r: 1 }, { t: 'Speeltijd', r: 1 }, { t: 'Bezoeken', r: 1 }], rijen)
    : leeg('Nog geen spelers. De beheerder en testaccounts tellen hier niet mee.'));
}

function speeltijd(D) {
  const namen = [...new Set(D.speeldagen.map((r) => r.speler))].sort();
  if (gekozenSpeler && !namen.includes(gekozenSpeler)) gekozenSpeler = null;
  const dagen = Array.from({ length: 14 }, (_, i) => { const d = new Date(); d.setHours(12, 0, 0, 0); d.setDate(d.getDate() - 13 + i); return d; });
  const vak = h('div', {});
  const teken = () => {
    const som = dagen.map((d) => D.speeldagen.filter((r) => r.dag === isoDag(d) && (!gekozenSpeler || r.speler === gekozenSpeler)).reduce((t, r) => t + Number(r.actief_min), 0));
    const max = Math.max(...som, 1); const top = som.indexOf(Math.max(...som));
    vak.replaceChildren(
      namen.length > 1 ? h('div', { class: 'chips' }, [null, ...namen].map((n) => h('button', { type: 'button', 'aria-pressed': String(n === gekozenSpeler), onclick: () => { gekozenSpeler = n; teken(); } }, n ? naamVan(n) : 'Iedereen'))) : '',
      h('div', { class: 'dagen' }, som.map((m, i) => metTip(h('div', { class: 'dag' }, m && (i === top || i === 13) ? h('span', {}, `${getal(m)}`) : null, h('i', { style: { height: m ? `${Math.max(2, m / max * 86)}%` : '0' } })), `${dagen[i].toLocaleDateString('nl-BE', { weekday: 'short', day: 'numeric', month: 'short' })}: ${duur(m)}`))),
      h('div', { class: 'daglabels', 'aria-hidden': 'true' }, dagen.map((d, i) => h('span', {}, i === 13 ? 'nu' : i % 3 === 1 ? `${d.getDate()}/${d.getMonth() + 1}` : ''))));
  };
  teken();
  return kaart('Speeltijd per dag', 'In minuten, de laatste 14 dagen. Alleen tijd met de app in beeld.', false, vak);
}

function levels(D, titels) {
  const klaar = Object.fromEntries(D.trechter.filter((t) => /^level \d+$/.test(t.stap)).map((t) => [Number(t.stap.slice(6)), t.aantal]));
  const totaal = Math.max(1, D.spelersprofiel.filter((s) => s.telt_mee).length);
  const actief = D.levelgebruik.filter((l) => l.spelers_gestart || l.keer_afgewerkt || klaar[l.level]).sort((a, b) => a.level - b.level);
  return kaart('Per level', 'Klaar = aantal spelers. Gestopt = hoe vaak iemand tussendoor stopte. Tijd = de middelste speler.', false, actief.length
    ? tabel(['Level', 'Klaar', { t: 'Gestart', r: 1 }, { t: 'Gestopt', r: 1 }, { t: 'Tijd', r: 1 }], actief.map((l) => {
      const k = l.level <= 16 ? klaar[l.level] || 0 : null;
      return [h('div', {}, h('b', {}, levelNaam(l.level)), h('div', { class: 'zacht' }, titels[l.level] || '')), k === null ? '–' : h('div', {}, getal(k), balk(k / totaal)), getal(l.spelers_gestart), getal(l.keer_gestopt), duur(l.mediaan_actief_min)];
    })) : leeg('Nog geen levels gespeeld.'));
}

function vragen(D, inhoud) {
  const lijst = D.vraagdetail.filter((v) => ['basis', 'extra'].includes(v.soort) && v.level <= 200 && v.pct_juist_eerste_poging !== null && v.pct_juist_eerste_poging < 100)
    .sort((a, b) => a.pct_juist_eerste_poging - b.pct_juist_eerste_poging || b.antwoorden - a.antwoorden).slice(0, 5);
  return kaart('Moeilijkste vragen', 'Hoe vaak juist bij de eerste poging. Bij weinig antwoorden zegt het percentage nog niet veel.', false, lijst.length ? lijst.map((v) => {
    const mis = D.gekozen_antwoorden.filter((g) => g.level === v.level && g.vraag === v.vraag && g.juist === false).sort((a, b) => b.aantal - a.aantal)[0];
    return h('div', { class: 'item' }, h('b', {}, `${getal(v.pct_juist_eerste_poging)}% juist`), h('span', { class: 'zacht' }, ` · ${levelNaam(v.level)}, vraag ${v.vraag}${v.soort === 'extra' ? ' (verdieping)' : ''} · ${meervoud(v.antwoorden, 'antwoord', 'antwoorden')}`),
      h('div', {}, inhoud[v.level]?.vragen?.[v.vraag]?.vraag || ''), mis && h('div', { class: 'zacht' }, `Vaakst fout gekozen: ${mis.gekozen}`));
  }) : leeg('Nog geen foute antwoorden.'));
}

function stoppen(D) {
  const lijst = [...D.stopplaatsen_detail].sort((a, b) => b.aantal - a.aantal).slice(0, 8);
  return kaart('Waar ze stoppen', 'Plaatsen waar iemand met het kruisje uit een level ging.', false, lijst.length
    ? tabel(['Plaats', { t: 'Keer', r: 1 }, { t: 'Na gemiddeld', r: 1 }], lijst.map((s) => [`${levelNaam(s.level)}, ${onderdeel(s.onderdeel)}`, getal(s.aantal), duur(s.gem_actief_min_voor_stop)])) : leeg('Nog niemand stopte tussendoor.'));
}

function feedback(D) {
  const lijst = [...D.feedback].sort((a, b) => (a.opgelost - b.opgelost) || (a.tijd < b.tijd ? 1 : -1)); const openstaand = lijst.filter((f) => !f.opgelost).length;
  return kaart('Feedback', openstaand ? `${meervoud(openstaand, 'open melding', 'open meldingen')}. Afvinken doe je in de app: Ik › Beheer › Feedback.` : 'Geen open meldingen.', false, lijst.slice(0, 12).map((f) => h('div', { class: 'item' },
    h('b', {}, FB[f.soort] || f.soort), h('span', { class: 'zacht' }, ` · ${naamVan(f.speler)} · ${new Date(f.tijd).toLocaleString('nl-BE', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })}${f.opgelost ? ' · opgelost' : ''}`),
    f.tekst && h('div', {}, f.tekst), h('div', { class: 'zacht' }, [f.plaats || scherm(f.scherm), f.toestel, f.os].filter(Boolean).join(' · ')))));
}

function fouten(D) {
  const lijst = [...D.foutgroepen].sort((a, b) => (a.laatst < b.laatst ? 1 : a.laatst > b.laatst ? -1 : b.aantal - a.aantal)).slice(0, 10);
  return kaart('Fouten in de app', 'Gelijke fouten samen, de recentste eerst.', false, lijst.length ? lijst.map((f) => h('div', { class: 'item' }, h('b', {}, `${getal(f.aantal)}×`), ` ${f.bericht || f.bron || f.soort}`,
    h('div', { class: 'zacht' }, [f.soort, f.scherm && scherm(f.scherm), meervoud(f.spelers, 'speler', 'spelers'), f.os, `laatst ${datum(f.laatst)}`].filter(Boolean).join(' · ')))) : leeg('Geen fouten. Goed zo.'));
}

// ---------- Inloggen en laden ----------
function login(melding = '') {
  const mail = h('input', { type: 'email', autocomplete: 'username', required: true, id: 'mail' }); const ww = h('input', { type: 'password', autocomplete: 'current-password', required: true, id: 'ww' });
  const knop = h('button', { class: 'hoofd' }, 'Inloggen'); const fout = h('p', { class: 'fout', role: 'alert' }, melding);
  pagina.replaceChildren(h('form', { onsubmit: async (e) => {
    e.preventDefault(); knop.disabled = true; fout.textContent = '';
    const { error } = await sb.auth.signInWithPassword({ email: mail.value.trim(), password: ww.value });
    knop.disabled = false;
    if (error) { fout.textContent = /invalid login/i.test(error.message) ? 'Dat e-mailadres of wachtwoord klopt niet.' : 'Inloggen lukte niet. Probeer opnieuw.'; return; }
    laad();
  } }, h('h1', {}, 'Cijfers'), h('p', { class: 'zacht' }, 'Alleen voor de beheerder van Beurscode.'), h('label', { for: 'mail' }, 'E-mailadres'), mail, h('label', { for: 'ww' }, 'Wachtwoord'), ww, knop, fout));
}
const uitloggen = async () => { await sb.auth.signOut({ scope: 'local' }); login(); };

const inhoud = {}; let titels = null; let bezig = false; let geladen = 0;
async function laad() {
  if (bezig) return; bezig = true;
  try {
    const { data, error } = await sb.rpc('cijfers', { p_lijst: LIJST });
    if (error) {
      const m = `${error.code} ${error.message}`;
      if (/Alleen voor de beheerder/.test(m)) { await sb.auth.signOut({ scope: 'local' }); return login('Dit account is niet dat van de beheerder.'); }
      if (/PGRST301|JWT/i.test(m)) return login('Je sessie is verlopen. Log opnieuw in.');
      const tekst = /PGRST202|42883/.test(m) ? 'Voer eerst supabase/cijfers.sql uit in Supabase › SQL Editor.' : 'De cijfers konden niet geladen worden. Controleer je internet en probeer opnieuw.';
      return pagina.replaceChildren(h('h1', {}, 'Cijfers'), h('p', { class: 'fout', role: 'alert', style: { margin: '12px 0' } }, tekst), h('button', { class: 'hoofd', onclick: laad }, 'Opnieuw proberen'), ' ', h('button', { onclick: uitloggen }, 'Uitloggen'));
    }
    const D = Object.fromEntries(LIJST.map((n) => [n, data[n] || []]));
    const haal = (n) => fetch(`../content/${n}.json`).then((r) => r.json()).catch(() => null);
    if (!titels) { const l = await haal('levels'); titels = Object.fromEntries((Array.isArray(l) ? l : l?.levels || []).map((x) => [x.level, x.titel])); }
    await Promise.all([...new Set(D.vraagdetail.map((v) => v.level))].filter((n) => n <= 16 && !inhoud[n]).map(async (n) => { inhoud[n] = await haal(`level${n}`); }));
    geladen = Date.now(); tip.hidden = true;
    const ontbreekt = LIJST.filter((n) => !data[n]);
    pagina.replaceChildren(
      h('header', { class: 'kop' }, h('div', {}, h('h1', {}, 'Cijfers'), h('p', { class: 'zacht' }, `Deze week, vanaf maandag. Bijgewerkt om ${new Date().toLocaleTimeString('nl-BE', { hour: '2-digit', minute: '2-digit' })}.`)),
        h('button', { class: 'hoofd', onclick: laad }, 'Vernieuwen'), h('button', { onclick: uitloggen }, 'Uitloggen')),
      ontbreekt.length ? h('p', { class: 'fout', style: { marginBottom: '12px' } }, `Nog niet beschikbaar in de databank: ${ontbreekt.join(', ')}.`) : '',
      tegels(D), h('main', { class: 'raster' }, spelers(D), speeltijd(D), stoppen(D), levels(D, titels), vragen(D, inhoud), feedback(D), fouten(D)));
  } finally { bezig = false; }
}
// Vanzelf vernieuwen: elke 5 minuten zolang de pagina in beeld is, en als je terugkomt.
const ververs = () => { if (geladen && document.visibilityState === 'visible' && Date.now() - geladen > 290000 && !document.querySelector('form')) laad(); };
setInterval(ververs, 60000); document.addEventListener('visibilitychange', ververs);

sb.auth.getSession().then(({ data }) => (data.session ? laad() : login()));
