// Uitnodigingen: de beheerder maakt per gezin een persoonlijke link; de ouder opent een welkomstpagina,
// leest de uitleg en de privacytekst, geeft toestemming en kiest een wachtwoord. Daarna speelt het kind.
// Later kan hier een betaalstap tussen komen (na de toestemming, vóór het account).
import { h, toon, toast } from './ui.js';
import * as data from './data.js';
import { APP_URL, VERANTWOORDELIJKE } from './config.js';

const AANTAL_LEVELS = 16;
const TOESTEMMING = 'Ik ben ouder of voogd van het kind dat met dit account speelt. Ik geef toestemming dat het Kraak de kluis gebruikt en dat de gegevens bewaard worden zoals in de privacytekst staat.';
const link = (code) => `${APP_URL}?uitnodiging=${encodeURIComponent(code)}`;
const kaart = (titel, ...inhoud) => h('div', { class: 'kaart', style: { display: 'flex', flexDirection: 'column', gap: '8px' } }, h('b', {}, titel), ...inhoud);
const p = (tekst) => h('p', { style: { margin: 0 } }, tekst);
const contact = () => VERANTWOORDELIJKE.email
  ? h('a', { href: `mailto:${VERANTWOORDELIJKE.email}` }, VERANTWOORDELIJKE.email) : 'een antwoord op de uitnodigingsmail';

// ---------------------------------------------------------------------------
// Welkomstpagina voor de ouder
// ---------------------------------------------------------------------------
export async function uitnodigingScherm(code, { naAccount, naarLogin, huidige }) {
  toon(h('main', { class: 'scherm' }, h('p', { class: 'zacht' }, 'Even geduld…')));
  let info = null;
  try { info = await data.uitnodigingInfo(code); } catch { info = null; }
  if (!info || !info.geldig) {
    return toon(h('main', { class: 'scherm' }, logo(),
      kaart('Deze link werkt niet (meer)', p(info ? 'Met deze uitnodiging werd al een account gemaakt. Log in met het e-mailadres en het wachtwoord dat je toen koos.' : 'Deze uitnodiging bestaat niet of is ingetrokken. Vraag een nieuwe link aan de beheerder.')),
      h('div', { class: 'duw-onder' }, h('button', { class: 'knop', onclick: naarLogin }, 'Naar inloggen'))));
  }
  const kind = info.voornaam_kind || 'je kind';
  const naam = h('input', { id: 'naam-ouder', type: 'text', autocomplete: 'name', value: info.voornaam_ouder || '', maxlength: 60 });
  const ww1 = h('input', { id: 'ww1', type: 'password', autocomplete: 'new-password', minlength: 8 });
  const ww2 = h('input', { id: 'ww2', type: 'password', autocomplete: 'new-password', minlength: 8 });
  const akkoord = h('input', { id: 'akkoord', type: 'checkbox', style: { width: '22px', height: '22px', flex: 'none', marginTop: '2px' } });
  const fout = h('p', { class: 'fout-tekst', role: 'alert' });
  const knop = h('button', { class: 'knop', type: 'submit' }, 'Account maken');
  const form = h('form', { class: 'scherm', onsubmit: async (e) => {
    e.preventDefault(); fout.textContent = '';
    if (!naam.value.trim()) { fout.textContent = 'Vul je naam in.'; return; }
    if (ww1.value.length < 8) { fout.textContent = 'Kies een wachtwoord van minstens 8 tekens.'; return; }
    if (ww1.value !== ww2.value) { fout.textContent = 'De twee wachtwoorden zijn niet gelijk.'; return; }
    if (!akkoord.checked) { fout.textContent = 'Zonder toestemming van een ouder of voogd kan je geen account maken.'; return; }
    knop.disabled = true; knop.textContent = 'Even geduld…';
    try {
      if (huidige) await data.uitloggen();
      const gebruiker = await data.maakAccount({ code, email: info.email, wachtwoord: ww1.value, naamOuder: naam.value.trim(), toestemmingTekst: TOESTEMMING, voornaamKind: info.voornaam_kind || '' });
      history.replaceState(null, '', location.pathname);
      klaar(gebruiker, kind, naAccount);
    } catch (err) { fout.textContent = err.message; knop.disabled = false; knop.textContent = 'Account maken'; }
  } },
  logo(),
  h('h1', {}, `Welkom${info.voornaam_ouder ? `, ${info.voornaam_ouder}` : ''}`),
  p(`Je bent uitgenodigd om ${kind} gratis te laten meespelen met Kraak de kluis, in de testfase.`),
  kaart('Wat is Kraak de kluis?',
    p('Een leer-app die jongeren stap voor stap uitlegt hoe sparen en beleggen werkt: rente, spreiden, kosten, risico en hoe je zelf rustig blijft als de beurs daalt.'),
    p(`Er zijn ${AANTAL_LEVELS} korte levels van 10 à 20 minuten, met uitleg, kleine animaties en vragen. Na elk level kraakt je kind een getal van de kluis; na een eindtest gaat de kluis open.`),
    p('Er gebeurt niets met echt geld, er is geen reclame, en de app geeft geen beleggingsadvies.')),
  kaart('De testfase',
    p('Meespelen is gratis. Op het einde vragen we je om een korte online enquête in te vullen, zodat we de app kunnen verbeteren.')),
  kaart('Privacy',
    p('We bewaren enkel wat nodig is om de app te laten werken: je e-mailadres, de voornaam en het geboortejaar van je kind, en de voortgang en antwoorden in de app. We verkopen of delen niets, en je kan alles laten wissen.'),
    h('button', { class: 'linkknop', type: 'button', onclick: () => privacyVenster() }, 'Lees de volledige privacytekst')),
  h('div', { class: 'kaart', style: { display: 'flex', flexDirection: 'column', gap: '14px' } },
    h('b', {}, 'Je account'),
    h('div', { class: 'veld' }, h('label', {}, 'E-mailadres'), h('input', { type: 'email', value: info.email, readonly: true, autocomplete: 'username', style: { opacity: 0.75 } })),
    h('div', { class: 'veld' }, h('label', { for: 'naam-ouder' }, 'Je naam (ouder of voogd)'), naam),
    h('div', { class: 'veld' }, h('label', { for: 'ww1' }, 'Kies een wachtwoord (minstens 8 tekens)'), ww1),
    h('div', { class: 'veld' }, h('label', { for: 'ww2' }, 'Herhaal het wachtwoord'), ww2),
    h('label', { for: 'akkoord', style: { display: 'flex', gap: '10px', alignItems: 'flex-start', fontSize: '15px' } }, akkoord, TOESTEMMING),
    huidige ? h('p', { class: 'klein', style: { margin: 0 } }, 'Op dit toestel is nu iemand anders ingelogd. Die wordt eerst uitgelogd.') : null,
    fout),
  h('div', { class: 'duw-onder' }, knop,
    h('p', { class: 'klein', style: { textAlign: 'center', margin: 0 } }, `Vragen? Neem contact op via ${VERANTWOORDELIJKE.email || 'een antwoord op de uitnodigingsmail'}.`)));
  toon(form);
}

function logo() {
  return h('div', { style: { display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '8px', paddingTop: '16px' } },
    h('img', { src: 'img/logo.webp', alt: '', style: { width: '80px', height: '80px', borderRadius: '20px' } }),
    h('b', {}, 'Kraak de kluis'), h('span', { class: 'zacht klein' }, 'leren beleggen is de sleutel'));
}

function klaar(gebruiker, kind, verder) {
  toon(h('main', { class: 'scherm' }, logo(),
    kaart('Je account is klaar',
      p(`Geef de telefoon nu aan ${kind}. Daarna stelt ${kind === 'je kind' ? 'het' : kind} zelf alles in: naam, kleur en begeleider.`),
      p('Tip: zet de app op het beginscherm. Op een iPhone: in Safari op Deel tikken en dan op ‘Zet op beginscherm’. Op Android: in Chrome het menu met de drie puntjes en dan ‘Toevoegen aan startscherm’.')),
    h('div', { class: 'duw-onder' }, h('button', { class: 'knop', onclick: () => verder(gebruiker) }, `Start voor ${kind}`))));
}

// ---------------------------------------------------------------------------
// Privacytekst
// ---------------------------------------------------------------------------
export function privacyInhoud() {
  const v = VERANTWOORDELIJKE;
  const blok = (titel, ...tekst) => h('section', { style: { display: 'flex', flexDirection: 'column', gap: '6px' } }, h('h3', { style: { margin: 0 } }, titel), ...tekst.map(p));
  return h('div', { style: { display: 'flex', flexDirection: 'column', gap: '16px' } },
    blok('Wie is verantwoordelijk?', `Kraak de kluis wordt gemaakt en beheerd door ${v.naam}.`, h('span', {}, 'Contact: ', contact(), '.')),
    blok('Welke gegevens bewaren we?',
      'Het e-mailadres en de naam van de ouder of voogd, en wanneer toestemming gegeven werd.',
      'Een wachtwoord, versleuteld opgeslagen: niemand kan het lezen, ook de beheerder niet.',
      'De voornaam en het geboortejaar van het kind, en de keuzes in de app (kleur, begeleider).',
      'De voortgang in de app: welke levels af zijn, de antwoorden op de vragen en de getallen van de kluis. In het bonuslevel ook de gekozen verdeling van de € 1.000.'),
    blok('Waarvoor?',
      'Om de app te laten werken en de voortgang te bewaren, om het niveau aan te passen en uitleg te verbeteren, en om korte e-mails te sturen over het bonuslevel.',
      'We gebruiken de gegevens niet voor reclame, maken er geen profiel van en verkopen of delen ze met niemand.'),
    blok('Waar staan ze?',
      'De app staat bij GitHub Pages. De gegevens staan in een beveiligde databank bij Supabase. E-mails worden verstuurd via een gewone e-maildienst. Die diensten verwerken de gegevens enkel om de app te laten werken.'),
    blok('Hoe lang?',
      'Zolang het account bestaat. Na de testfase, of als je dat vraagt, wissen we het account en alle gegevens die erbij horen.'),
    blok('Je rechten',
      'Je kan altijd vragen om de gegevens in te kijken, te verbeteren of te wissen, en je kan je toestemming intrekken. Stuur daarvoor een bericht naar het contactadres hierboven.',
      'Ben je niet tevreden, dan kan je een klacht indienen bij de Gegevensbeschermingsautoriteit (gegevensbeschermingsautoriteit.be).'),
    blok('De enquête',
      'De enquête op het einde loopt via een aparte online dienst. Je hoeft er geen naam in te geven.'));
}

export function privacyVenster() {
  const venster = h('div', { class: 'venster-achter', role: 'dialog', 'aria-modal': 'true', 'aria-label': 'Privacytekst',
    style: { position: 'fixed', inset: 0, background: 'rgba(0,0,0,.45)', zIndex: 50, display: 'flex', alignItems: 'flex-end', justifyContent: 'center' },
    onclick: (e) => { if (e.target === venster) venster.remove(); } },
  h('div', { class: 'kaart', style: { maxWidth: '560px', width: '100%', maxHeight: '85dvh', overflow: 'auto', borderRadius: '20px 20px 0 0', display: 'flex', flexDirection: 'column', gap: '14px' } },
    h('h2', { style: { margin: 0 } }, 'Privacytekst'), privacyInhoud(),
    h('button', { class: 'knop', type: 'button', onclick: () => venster.remove() }, 'Sluiten')));
  document.body.append(venster);
}

// ---------------------------------------------------------------------------
// Beheer: gezinnen uitnodigen
// ---------------------------------------------------------------------------
export function mailVoor(u) {
  const kind = u.voornaam_kind || 'je kind';
  const onderwerp = `Uitnodiging: Kraak de kluis, een leer-app over beleggen${u.voornaam_kind ? ` voor ${u.voornaam_kind}` : ''}`;
  const tekst = [
    `Hallo${u.voornaam_ouder ? ` ${u.voornaam_ouder}` : ''},`, '',
    `Ik werk aan een leer-app die jongeren stap voor stap uitlegt hoe sparen en beleggen werkt: Kraak de kluis – leren beleggen is de sleutel. Ik zou het fijn vinden als ${kind} wil meetesten. Meespelen is gratis.`, '',
    'Hoe werkt het?',
    `• ${AANTAL_LEVELS} korte levels van 10 à 20 minuten, met uitleg, kleine animaties en vragen.`,
    `• Na elk level kraakt ${kind} een getal van de kluis. Na een eindtest gaat de kluis open.`,
    '• Er gebeurt niets met echt geld, er is geen reclame, en de app geeft geen beleggingsadvies.',
    '• De app werkt op elke smartphone, gewoon in de browser. Je hoeft niets te installeren.', '',
    'Zo begin je:',
    `1. Open deze persoonlijke link: ${link(u.code)}`,
    '2. Lees de korte uitleg en de privacytekst, geef toestemming als ouder en kies een wachtwoord.',
    `3. Geef de telefoon aan ${kind}. Daarna stelt ${kind === 'je kind' ? 'je kind' : kind} zelf alles in.`, '',
    'Op het einde vraag ik je om een korte online enquête in te vullen. Zo kan ik de app verbeteren.', '',
    'De link is persoonlijk en werkt één keer. Vragen? Antwoord gewoon op deze mail.', '',
    'Vriendelijke groeten,',
  ].join('\n');
  return { onderwerp, tekst, href: `mailto:${encodeURIComponent(u.email)}?subject=${encodeURIComponent(onderwerp)}&body=${encodeURIComponent(tekst)}` };
}

export async function uitnodigingenKaart() {
  const lijst = h('div', { style: { display: 'flex', flexDirection: 'column', gap: '10px' } });
  const veld = (id, label, extra = {}) => { const i = h('input', { id, ...extra }); return [i, h('div', { class: 'veld' }, h('label', { for: id }, label), i)]; };
  const [email, emailVeld] = veld('ui-email', 'E-mailadres van de ouder', { type: 'email', autocomplete: 'off' });
  const [ouder, ouderVeld] = veld('ui-ouder', 'Voornaam van de ouder', { type: 'text', maxlength: 40 });
  const [kind, kindVeld] = veld('ui-kind', 'Voornaam van het kind', { type: 'text', maxlength: 30 });
  const niveau = h('select', { id: 'ui-niveau', style: { minHeight: '44px', borderRadius: '10px', border: '1.5px solid var(--rand)', background: 'var(--card)', padding: '0 8px' } },
    h('option', { value: 'basis' }, 'Basis (vanaf ± 12 jaar)'), h('option', { value: 'verdieping' }, 'Verdieping (vanaf ± 15 jaar)'));
  const fout = h('p', { class: 'fout-tekst', role: 'alert' });
  const knop = h('button', { class: 'knop', type: 'submit' }, 'Maak uitnodiging');
  const form = h('form', { style: { display: 'flex', flexDirection: 'column', gap: '12px' }, onsubmit: async (e) => {
    e.preventDefault(); fout.textContent = '';
    if (!/^\S+@\S+\.\S+$/.test(email.value.trim())) { fout.textContent = 'Vul een geldig e-mailadres in.'; return; }
    knop.disabled = true;
    try {
      const u = await data.maakUitnodiging({ email: email.value.trim().toLowerCase(), voornaam_ouder: ouder.value.trim() || null, voornaam_kind: kind.value.trim() || null, niveau: niveau.value });
      email.value = ''; ouder.value = ''; kind.value = '';
      await vul(); toast(`Uitnodiging voor ${u.email} gemaakt`);
    } catch (err) { fout.textContent = err.message; }
    knop.disabled = false;
  } }, emailVeld, ouderVeld, kindVeld, h('div', { class: 'veld' }, h('label', { for: 'ui-niveau' }, 'Niveau'), niveau), fout, knop);

  function rij(u) {
    const m = mailVoor(u);
    const status = u.gebruikt_op ? `Account gemaakt op ${new Date(u.gebruikt_op).toLocaleDateString('nl-BE')}`
      : u.verstuurd_op ? `Verstuurd op ${new Date(u.verstuurd_op).toLocaleDateString('nl-BE')}, nog niet gebruikt` : 'Nog niet verstuurd';
    return h('div', { class: 'bonus-kaart', style: { display: 'flex', flexDirection: 'column', gap: '8px' } },
      h('b', {}, `${u.voornaam_kind || 'Kind'}${u.voornaam_ouder ? ` · ${u.voornaam_ouder}` : ''}`),
      h('span', { class: 'klein' }, `${u.email} · ${u.niveau}`), h('span', { class: 'klein' }, status),
      u.gebruikt_op ? null : h('div', { style: { display: 'flex', gap: '8px', flexWrap: 'wrap' } },
        h('a', { class: 'knop klein-knop', href: m.href, onclick: () => { data.markeerVerstuurd(u.code).then(vul); } }, 'Mail versturen'),
        h('button', { class: 'knop tweede klein-knop', type: 'button', onclick: async () => {
          try { await navigator.clipboard.writeText(link(u.code)); toast('Link gekopieerd'); } catch { window.prompt('Kopieer de link:', link(u.code)); }
        } }, 'Link kopiëren'),
        h('button', { class: 'linkknop', type: 'button', onclick: async () => {
          if (!window.confirm(`De uitnodiging voor ${u.email} intrekken? De link werkt daarna niet meer.`)) return;
          try { await data.wisUitnodiging(u.code); vul(); } catch (err) { toast(err.message); }
        } }, 'Intrekken')));
  }
  async function vul() {
    try {
      const rijen = await data.laadUitnodigingen();
      lijst.replaceChildren(...(rijen.length ? rijen.map(rij) : [h('p', { class: 'klein', style: { margin: 0 } }, 'Nog geen uitnodigingen.')]));
    } catch (err) {
      lijst.replaceChildren(h('p', { class: 'klein', style: { margin: 0 } }, err.message === 'niet-klaar'
        ? 'Voer eerst supabase/uitnodigingen.sql uit in Supabase (SQL Editor). Daarna kan je hier gezinnen uitnodigen.' : 'De uitnodigingen konden niet geladen worden.'));
    }
  }
  vul();
  return h('div', { class: 'kaart', style: { display: 'flex', flexDirection: 'column', gap: '12px' } },
    h('h3', { style: { margin: 0 } }, 'Gezinnen uitnodigen'),
    h('p', { class: 'klein', style: { margin: 0 } }, 'Maak per gezin een persoonlijke link. ‘Mail versturen’ opent je eigen mailprogramma met een kant-en-klare tekst; je verstuurt hem zelf. De ouder geeft toestemming en kiest een wachtwoord.'),
    form, h('h3', { style: { margin: '6px 0 0' } }, 'Verstuurde uitnodigingen'), lijst);
}
