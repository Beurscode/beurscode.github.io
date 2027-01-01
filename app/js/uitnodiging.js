// Uitnodigingen: de beheerder maakt per gezin een persoonlijke link; de ouder opent een welkomstpagina,
// leest de uitleg en de privacytekst, geeft toestemming en kiest een wachtwoord. Daarna speelt het kind.
// Later kan hier een betaalstap tussen komen (na de toestemming, vóór het account).
import { h, toon, toast, vraag } from './ui.js';
import { bewaarCode, isIos, moetInstalleren, installeerScherm } from './installeren.js';
import * as data from './data.js';
import * as meting from './meting.js';
import { APP_URL, HANDLEIDING_URL, VERANTWOORDELIJKE, NAAM, BASELINE } from './config.js';

const AANTAL_LEVELS = 16;
const TOESTEMMING = 'Ik ben ouder of voogd van dit kind. Ik geef toestemming dat mijn kind Beurscode gebruikt en dat de gegevens bewaard en gebruikt worden zoals in de privacytekst staat.';
// De tekst bij het vinkje, met 'privacytekst' als link (zoals in de meeste apps). Een tik op de link opent de tekst en vinkt niets aan.
const metLink = (tekst) => {
  const [voor, na] = tekst.split('privacytekst');
  return h('span', {}, voor, h('a', { href: '#', onclick: (e) => { e.preventDefault(); e.stopPropagation(); privacyVenster(); } }, 'privacytekst'), na);
};
const link = (code) => `${APP_URL}?uitnodiging=${encodeURIComponent(code)}`;
const kaart = (titel, ...inhoud) => h('div', { class: 'kaart', style: { display: 'flex', flexDirection: 'column', gap: '8px' } }, h('b', {}, titel), ...inhoud);
const p = (tekst) => h('p', { style: { margin: 0 } }, tekst);
const contact = () => VERANTWOORDELIJKE.email
  ? h('a', { href: `mailto:${VERANTWOORDELIJKE.email}` }, VERANTWOORDELIJKE.email) : 'een antwoord op de uitnodigingsmail';

// ---------------------------------------------------------------------------
// Welkomstpagina: kind kiezen of een kind toevoegen
// ---------------------------------------------------------------------------
export async function uitnodigingScherm(code, opties) {
  toon(h('main', { class: 'scherm' }, h('p', { class: 'zacht' }, 'Even geduld…')));
  let info = null;
  try { info = await data.uitnodigingInfo(code); } catch {
    return toon(h('main', { class: 'scherm' }, logo(),
      kaart('Geen verbinding', p('De namen konden niet geladen worden. Kijk of je internet hebt en probeer opnieuw.')),
      h('div', { class: 'duw-onder' }, h('button', { class: 'knop', onclick: () => uitnodigingScherm(code, opties) }, 'Opnieuw proberen'),
        h('button', { class: 'linkknop', type: 'button', onclick: opties.naarLogin }, 'Inloggen met e-mailadres'))));
  }
  const kinderen = info?.kinderen || [];
  // Vanzelf geopend op een toestel dat de link al kende: zonder namen heeft dit scherm geen zin.
  if (opties.vanzelf && !kinderen.length) return opties.naarLogin();
  if (!info || (!info.geldig && !kinderen.length)) {
    return toon(h('main', { class: 'scherm' }, logo(),
      kaart('Deze link werkt niet (meer)', p(info ? 'Deze gezinslink is verlopen. Vraag een nieuwe link aan de beheerder.' : 'Deze gezinslink bestaat niet of is ingetrokken. Vraag een nieuwe link aan de beheerder.')),
      h('div', { class: 'duw-onder' }, h('button', { class: 'knop', onclick: opties.naarLogin }, 'Naar inloggen'))));
  }
  bewaarCode(code);
  if (!kinderen.length) return kindToevoegen(code, info, opties, true);
  const aantalKinderen = kinderen.filter((k) => !k.ouder).length;
  const plaats = info.geldig && aantalKinderen < info.max_kinderen;
  const ouderSpeelt = kinderen.some((k) => k.ouder);
  toon(h('main', { class: 'scherm' }, logo(),
    h('h1', {}, 'Wie speelt op deze telefoon?'),
    h('div', { style: { display: 'flex', flexDirection: 'column', gap: '10px' } },
      kinderen.map((k) => h('button', { class: 'knop tweede', onclick: () => kindInloggen(k, opties) }, `${k.voornaam}${k.ouder ? ' (ouder)' : ''}`))),
    plaats ? h('button', { class: 'linkknop', onclick: () => kindToevoegen(code, info, opties, false) }, `Nog een kind toevoegen (nog ${info.max_kinderen - aantalKinderen})`)
      : h('p', { class: 'klein', style: { margin: 0 } }, info.geldig ? `Met deze link spelen al ${info.max_kinderen} kinderen mee.` : 'Nieuwe kinderen toevoegen kan niet meer: deze link is verlopen. Inloggen blijft wel werken.'),
    info.geldig && !ouderSpeelt ? h('button', { class: 'linkknop', onclick: () => ouderToevoegen(code, info, opties) }, 'Zelf ook meespelen als ouder') : null,
    opties.huidige ? null : h('button', { class: 'linkknop', type: 'button', onclick: opties.naarLogin }, 'Inloggen met e-mailadres'),
    h('div', { class: 'duw-onder', style: { display: 'flex', justifyContent: 'center', gap: '18px' } },
      h('button', { class: 'linkknop', type: 'button', onclick: () => overVenster() }, 'Over Beurscode'),
      h('button', { class: 'linkknop', type: 'button', onclick: () => privacyVenster() }, 'Privacy'))));
}

function kindInloggen(kind, opties) {
  // iPhone: eerst op het beginscherm, anders moet het wachtwoord daarna nog eens ingevuld worden.
  if (isIos && moetInstalleren()) return installeerScherm({ naam: kind.voornaam, verder: () => kindInloggen(kind, opties) });
  const { naAccount, huidige } = opties;
  const ww = h('input', { id: 'ww-kind', type: 'password', autocomplete: 'current-password' });
  const fout = h('p', { class: 'fout-tekst', role: 'alert' });
  const knop = h('button', { class: 'knop', type: 'submit' }, `Start voor ${kind.voornaam}`);
  toon(h('form', { class: 'scherm', onsubmit: async (e) => {
    e.preventDefault(); fout.textContent = ''; knop.disabled = true;
    try {
      if (huidige) await data.uitloggen();
      const u = await data.inloggen(kind.login, ww.value);
      history.replaceState(null, '', location.pathname);
      naAccount(u);
    } catch (err) { fout.textContent = /klopt niet/.test(err.message) ? 'Dat wachtwoord klopt niet.' : err.message; knop.disabled = false; }
  } }, logo(),
  h('h1', {}, kind.voornaam),
  p(kind.ouder ? 'Vul je wachtwoord in. Op deze telefoon hoeft dat daarna niet meer.' : `Vul het wachtwoord in dat bij ${kind.voornaam} hoort. Op deze telefoon hoeft dat daarna niet meer.`),
  h('div', { class: 'veld' }, h('label', { for: 'ww-kind' }, 'Wachtwoord'), ww), fout,
  h('div', { class: 'duw-onder' }, knop)));
}

function kindToevoegen(code, info, opties, eerste) {
  const nu = new Date().getFullYear();
  const naam = h('input', { id: 'naam-ouder', type: 'text', autocomplete: 'name', value: info.voornaam_ouder || '', maxlength: 60 });
  // Enkel zolang er nog geen tweede ouder is (undefined: de databank kent het veld nog niet).
  const tweede = info.tweede_ouder === false ? h('input', { id: 'mail-tweede', type: 'email', autocomplete: 'off', maxlength: 200 }) : null;
  const kind = h('input', { id: 'naam-kind', type: 'text', autocomplete: 'off', maxlength: 20 });
  const jaar = h('select', { id: 'jaar-kind', style: { minHeight: '48px', borderRadius: '12px', border: '1.5px solid var(--rand)', background: 'var(--card)', padding: '0 10px', fontSize: '17px' } },
    h('option', { value: '' }, 'Kies het geboortejaar'), Array.from({ length: 13 }, (_, k) => nu - 8 - k).map((j) => h('option', { value: j }, String(j))));
  const ww1 = h('input', { id: 'ww1', type: 'password', autocomplete: 'new-password', minlength: 8 });
  const ww2 = h('input', { id: 'ww2', type: 'password', autocomplete: 'new-password', minlength: 8 });
  const akkoord = h('input', { id: 'akkoord', type: 'checkbox', style: { width: '22px', height: '22px', flex: 'none', marginTop: '2px' } });
  const fout = h('p', { class: 'fout-tekst', role: 'alert' });
  const knop = h('button', { class: 'knop', type: 'submit' }, 'Kind toevoegen');
  const form = h('form', { class: 'scherm', onsubmit: async (e) => {
    e.preventDefault(); fout.textContent = '';
    const v = kind.value.trim().replace(/\s+/g, ' ');
    if (!naam.value.trim()) { fout.textContent = 'Vul je eigen naam in.'; return; }
    const mail2 = tweede?.value.trim().toLowerCase() || '';
    if (mail2 && !/^[^\s@,;<>]+@[^\s@,;<>]+\.[^\s@,;<>]+$/.test(mail2)) { fout.textContent = 'Het e-mailadres van de tweede ouder klopt niet.'; return; }
    if (!v) { fout.textContent = 'Vul de voornaam van je kind in.'; return; }
    if (!jaar.value) { fout.textContent = 'Kies het geboortejaar van je kind.'; return; }
    if (ww1.value.length < 8) { fout.textContent = 'Kies een wachtwoord van minstens 8 tekens.'; return; }
    if (ww1.value !== ww2.value) { fout.textContent = 'De twee wachtwoorden zijn niet gelijk.'; return; }
    if (!akkoord.checked) { fout.textContent = 'Zonder toestemming van een ouder of voogd kan je geen account maken.'; return; }
    knop.disabled = true; knop.textContent = 'Even geduld…';
    try {
      if (opties.huidige) await data.uitloggen();
      const u = await data.maakKind({ code, ouderEmail: info.email, voornaam: v, geboortejaar: Number(jaar.value), wachtwoord: ww1.value,
        naamOuder: naam.value.trim(), toestemmingTekst: TOESTEMMING });
      meting.wisselSpeler(); data.meld('account_gemaakt', { waarde: { rol: 'kind' } });
      if (mail2 && mail2 !== info.email.toLowerCase() && !await data.zetTweedeOuder(mail2)) toast('Het adres van de tweede ouder is niet bewaard. Geef het door aan de beheerder.');
      history.replaceState(null, '', location.pathname);
      klaar(u, v, info.max_kinderen - (info.kinderen || []).length - 1, opties.naAccount);
    } catch (err) { fout.textContent = err.message; knop.disabled = false; knop.textContent = 'Kind toevoegen'; }
  } },
  logo(),
  eerste ? h('h1', {}, `Welkom${info.voornaam_ouder ? `, ${info.voornaam_ouder}` : ''}`) : h('h1', {}, 'Nog een kind toevoegen'),
  eerste ? p(`Je bent uitgenodigd om gratis mee te spelen met Beurscode, in de testfase. Met deze link kunnen tot ${info.max_kinderen} kinderen meespelen, elk met een eigen account.`) : null,
  eerste ? kaart('Wat is Beurscode?',
    p('Een leer-app waarmee jongeren spelend de basis van sparen en beleggen ontdekken: rente, spreiden, kosten, risico en hoe je zelf rustig blijft als de beurs daalt.'),
    p(`Er zijn ${AANTAL_LEVELS} korte levels van 10 à 20 minuten, met uitleg, kleine animaties en vragen. Na elk level ontcijfert je kind een getal van de code; na een eindtest gaat de kluis open. Daarin zit een startkapitaal, dat je kind zelf verdeelt en een jaar opvolgt. Jij krijgt elke maand een idee om er samen over te praten.`),
    p('Beurscode is vooral bedoeld voor de tweede en derde graad van het secundair, ongeveer 14 tot 18 jaar. Zit je kind nog in de eerste graad en is het gemotiveerd? Dan kan het ook, het liefst als jij meespeelt.'),
    p('De app vraagt nooit geld of bankgegevens en er is geen reclame.'),
    p('Beurscode legt uit hoe beleggen werkt. We kennen je persoonlijke situatie niet en raden nooit aan om iets te kopen of te verkopen. Het is dus geen beleggingsadvies. Wie belegt, kan geld verliezen. Het verleden is geen garantie voor de toekomst.')) : null,
  eerste ? kaart('De testfase', p('Meespelen is gratis. Op het einde vragen we je om een korte online enquête in te vullen, zodat we de app kunnen verbeteren.'),
    p('Wil je zelf ook bijleren? Met dezelfde link kan je ook een account voor jezelf maken. Dat telt niet mee bij de kinderen.'),
    h('button', { class: 'linkknop', type: 'button', style: { alignSelf: 'flex-start', padding: '4px 0' }, onclick: () => ouderToevoegen(code, info, opties) }, 'Eerst zelf een account maken')) : null,
  kaart('Privacy',
    p('We bewaren enkel wat nodig is om de app te laten werken: je e-mailadres, de voornaam en het geboortejaar van je kind, en de voortgang en antwoorden in de app. We verkopen of delen niets, en je kan alles laten wissen.'),
    h('button', { class: 'linkknop', type: 'button', onclick: () => privacyVenster() }, 'Lees de volledige privacytekst')),
  h('div', { class: 'kaart', style: { display: 'flex', flexDirection: 'column', gap: '14px' } },
    h('b', {}, eerste ? 'Je eerste kind toevoegen' : 'Gegevens van je kind'),
    h('div', { class: 'veld' }, h('label', {}, 'Jouw e-mailadres'), h('input', { type: 'email', value: info.email, readonly: true, style: { opacity: 0.75 } })),
    h('p', { class: 'klein', style: { margin: 0 } }, 'Alle mails van Beurscode gaan naar dit adres. Klopt het niet? Laat het de beheerder weten voor je verdergaat.'),
    h('div', { class: 'veld' }, h('label', { for: 'naam-ouder' }, 'Jouw naam (ouder of voogd)'), naam),
    tweede ? h('div', { class: 'veld' }, h('label', { for: 'mail-tweede' }, 'E-mailadres van een tweede ouder (optioneel)'), tweede,
      h('p', { class: 'klein', style: { margin: 0 } }, 'Enkel voor de rapporten van de kinderen. Vraag eerst of dat mag.')) : null,
    h('div', { class: 'veld' }, h('label', { for: 'naam-kind' }, 'Voornaam van je kind'), kind),
    h('div', { class: 'veld' }, h('label', { for: 'jaar-kind' }, 'Geboortejaar van je kind'), jaar),
    h('div', { class: 'veld' }, h('label', { for: 'ww1' }, 'Wachtwoord voor dit kind (minstens 8 tekens)'), ww1),
    h('div', { class: 'veld' }, h('label', { for: 'ww2' }, 'Herhaal het wachtwoord'), ww2),
    h('p', { class: 'klein', style: { margin: 0 } }, 'Tip: kies hetzelfde wachtwoord voor al je kinderen. Bewaar het goed. Op een iPhone vul je het straks nog één keer in, en later ook op een nieuwe telefoon.'),
    h('label', { for: 'akkoord', style: { display: 'flex', gap: '10px', alignItems: 'flex-start', fontSize: '15px' } }, akkoord, metLink(TOESTEMMING)),
    opties.huidige ? h('p', { class: 'klein', style: { margin: 0 } }, 'Op deze telefoon is nu iemand anders ingelogd. Die wordt eerst uitgelogd.') : null,
    fout),
  h('div', { class: 'duw-onder' }, knop,
    !eerste ? h('button', { class: 'linkknop', type: 'button', onclick: () => uitnodigingScherm(code, opties) }, 'Terug') : null,
    h('p', { class: 'klein', style: { textAlign: 'center', margin: 0 } }, `Vragen? Neem contact op via ${VERANTWOORDELIJKE.email || 'een antwoord op de uitnodigingsmail'}.`)));
  toon(form);
}

function ouderToevoegen(code, info, opties) {
  const nu = new Date().getFullYear();
  const naam = h('input', { id: 'naam-ouder', type: 'text', autocomplete: 'given-name', value: info.voornaam_ouder || '', maxlength: 20 });
  const jaar = h('select', { id: 'jaar-ouder', style: { minHeight: '48px', borderRadius: '12px', border: '1.5px solid var(--rand)', background: 'var(--card)', padding: '0 10px', fontSize: '17px' } },
    h('option', { value: '' }, 'Kies je geboortejaar'), Array.from({ length: nu - 18 - 1930 + 1 }, (_, k) => nu - 18 - k).map((j) => h('option', { value: j }, String(j))));
  const ww1 = h('input', { id: 'ww1', type: 'password', autocomplete: 'new-password', minlength: 8 });
  const ww2 = h('input', { id: 'ww2', type: 'password', autocomplete: 'new-password', minlength: 8 });
  const akkoord = h('input', { id: 'akkoord', type: 'checkbox', style: { width: '22px', height: '22px', flex: 'none', marginTop: '2px' } });
  const fout = h('p', { class: 'fout-tekst', role: 'alert' });
  const knop = h('button', { class: 'knop', type: 'submit' }, 'Mijn account maken');
  toon(h('form', { class: 'scherm', onsubmit: async (e) => {
    e.preventDefault(); fout.textContent = '';
    const v = naam.value.trim().replace(/\s+/g, ' ');
    if (!v) { fout.textContent = 'Vul je voornaam in.'; return; }
    if (!jaar.value) { fout.textContent = 'Kies je geboortejaar.'; return; }
    if (ww1.value.length < 8) { fout.textContent = 'Kies een wachtwoord van minstens 8 tekens.'; return; }
    if (ww1.value !== ww2.value) { fout.textContent = 'De twee wachtwoorden zijn niet gelijk.'; return; }
    if (!akkoord.checked) { fout.textContent = 'Lees eerst de privacytekst en vink het vakje aan.'; return; }
    knop.disabled = true; knop.textContent = 'Even geduld…';
    try {
      if (opties.huidige) await data.uitloggen();
      const u = await data.maakOuder({ code, email: info.email, voornaam: v, geboortejaar: Number(jaar.value), wachtwoord: ww1.value });
      meting.wisselSpeler(); data.meld('account_gemaakt', { waarde: { rol: 'ouder' } });
      history.replaceState(null, '', location.pathname);
      toon(h('main', { class: 'scherm' }, logo(),
        kaart('Je account is klaar',
          p('Je speelt dezelfde levels als je kinderen, met je eigen voortgang. Na de eindtest verdeel je ook zelf een startkapitaal. Zo kan je meepraten over wat ze leren.'),
          p('Opnieuw inloggen, bijvoorbeeld op een andere telefoon: open de gezinslink, kies je naam en vul je wachtwoord in. Of log gewoon in met je e-mailadres.'),
          p('Je kinderen voeg je toe door de gezinslink op hun telefoon te openen.')),
        h('div', { class: 'duw-onder' }, h('button', { class: 'knop', onclick: () => opties.naAccount(u) }, 'Start'))));
    } catch (err) { fout.textContent = err.message; knop.disabled = false; knop.textContent = 'Mijn account maken'; }
  } }, logo(),
  h('h1', {}, 'Zelf meespelen'),
  p('Leer zelf mee wat je kinderen leren. Je account telt niet mee bij de kinderen van deze gezinslink.'),
  h('div', { class: 'kaart', style: { display: 'flex', flexDirection: 'column', gap: '14px' } },
    h('div', { class: 'veld' }, h('label', {}, 'Je e-mailadres (om in te loggen)'), h('input', { type: 'email', value: info.email, readonly: true, autocomplete: 'username', style: { opacity: 0.75 } })),
    h('p', { class: 'klein', style: { margin: 0 } }, 'Alle mails van Beurscode gaan naar dit adres. Klopt het niet? Laat het de beheerder weten voor je verdergaat.'),
    h('div', { class: 'veld' }, h('label', { for: 'naam-ouder' }, 'Je voornaam'), naam),
    h('div', { class: 'veld' }, h('label', { for: 'jaar-ouder' }, 'Je geboortejaar'), jaar),
    h('div', { class: 'veld' }, h('label', { for: 'ww1' }, 'Kies een wachtwoord (minstens 8 tekens)'), ww1),
    h('div', { class: 'veld' }, h('label', { for: 'ww2' }, 'Herhaal het wachtwoord'), ww2),
    h('label', { for: 'akkoord', style: { display: 'flex', gap: '10px', alignItems: 'flex-start', fontSize: '15px' } }, akkoord,
      metLink('Ik heb de privacytekst gelezen en ga akkoord dat mijn gegevens zo bewaard en gebruikt worden.')),
    h('button', { class: 'linkknop', type: 'button', style: { alignSelf: 'flex-start', padding: '4px 0' }, onclick: () => privacyVenster() }, 'Lees de privacytekst'),
    opties.huidige ? h('p', { class: 'klein', style: { margin: 0 } }, 'Op deze telefoon is nu iemand anders ingelogd. Die wordt eerst uitgelogd.') : null,
    fout),
  h('div', { class: 'duw-onder' }, knop, h('button', { class: 'linkknop', type: 'button', onclick: () => uitnodigingScherm(code, opties) }, 'Terug'))));
}

function logo() {
  return h('div', { style: { display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '8px', paddingTop: '16px' } },
    h('img', { src: 'img/logo.webp', alt: '', style: { width: '80px', height: '80px', borderRadius: '20px' } }),
    h('b', {}, NAAM), h('span', { class: 'zacht klein', style: { textAlign: 'center' } }, BASELINE));
}

function klaar(gebruiker, kind, nogPlaats, verder) {
  toon(h('main', { class: 'scherm' }, logo(),
    kaart(`${kind} kan beginnen`,
      p(`Geef de telefoon nu aan ${kind}. Daarna stelt ${kind} zelf alles in: kleur en begeleider.`),
      nogPlaats > 0 ? p(`Speelt er nog een kind mee? Open dezelfde link op zijn of haar telefoon en kies ‘Nog een kind toevoegen’. Dat kan nog voor ${nogPlaats} ${nogPlaats === 1 ? 'kind' : 'kinderen'}.`) : null,
      p('Opnieuw inloggen, bijvoorbeeld op een nieuwe telefoon: open dezelfde link, kies de naam en vul het wachtwoord in.'),
      p(`Is dit de gsm van ${kind}? Tik dan op Start. De app helpt eerst om ze op het beginscherm te zetten.`)),
    h('div', { class: 'duw-onder' }, h('button', { class: 'knop', onclick: () => verder(gebruiker) }, `Start voor ${kind}`))));
}

// ---------------------------------------------------------------------------
// Privacytekst
// ---------------------------------------------------------------------------
export function privacyInhoud() {
  const v = VERANTWOORDELIJKE;
  const blok = (titel, ...tekst) => h('section', { style: { display: 'flex', flexDirection: 'column', gap: '6px' } },
    h('h3', { style: { margin: 0 } }, titel), ...tekst.map((t) => (typeof t === 'string' ? p(t) : t)));
  const lijst = (...items) => h('ul', { style: { margin: 0, paddingLeft: '20px', display: 'flex', flexDirection: 'column', gap: '4px' } }, ...items.map((t) => h('li', {}, t)));
  return h('div', { style: { display: 'flex', flexDirection: 'column', gap: '16px' } },
    blok('Wie?', h('p', { style: { margin: 0 } }, `Beurscode wordt gemaakt door ${v.naam}. Vragen: `, contact(), '.')),
    blok('Wat bewaren we?',
      lijst('Het account: naam en e-mailadres van de ouder, voornaam en geboortejaar van het kind, een versleuteld wachtwoord.',
        'De voortgang: afgewerkte levels, antwoorden en de code.',
        'Het gebruik: welke schermen en knoppen, hoe lang, op welk soort toestel, hoe leuk je kind Beurscode vindt (drie keer gevraagd, niet verplicht) en meldingen via de feedbackknop.'),
      'Zonder het e-mailadres van een ouder en de voornaam van het kind kan er geen account gemaakt worden.'),
    blok('Waarvoor?', 'Om Beurscode te laten werken, de voortgang te bewaren, rapporten naar de ouders te sturen en de app te verbeteren. Nooit voor reclame. We verkopen niets en nemen geen automatische beslissingen over je kind.'),
    blok('Gemaakt met AI', 'De beelden en de stem van de begeleider zijn met AI gemaakt. Je kind praat niet met een AI: de begeleider zegt vaste, vooraf ingesproken teksten.'),
    blok('Op welke grond?', 'De toestemming die de ouder geeft bij het aanmaken van het account. Die kan je altijd intrekken.'),
    blok('Waar en hoe lang?', 'In een beveiligde databank in Zwitserland, zolang het account bestaat. Gebruiksgegevens zijn na 12 maanden anoniem. Wis je het account, dan verdwijnen naam, e-mailadres en geboortejaar. Wat overblijft is anoniem.'),
    blok('Je rechten', 'Je kan je gegevens inkijken, verbeteren, wissen, het gebruik ervan beperken, er bezwaar tegen maken of ze in een bestand krijgen. Stuur ons een mail. Niet tevreden? Dan kan je een klacht indienen bij de Gegevensbeschermingsautoriteit (gegevensbeschermingsautoriteit.be).'),
    h('details', {}, h('summary', { style: { fontWeight: 700, cursor: 'pointer' } }, 'Meer details'),
      h('div', { style: { marginTop: '8px' } }, lijst(
        'Diensten: Supabase (databank, Zürich), GitHub (de app zelf en, zonder naam, de meldingen via de feedbackknop), Google (e-mails), Google of Apple (seintjes op de gsm). GitHub en Google houden voor de veiligheid technische logboeken bij, met IP-adressen, ook in de VS onder het EU-VS-gegevensprivacykader. Wij gebruiken die gegevens niet.',
        'Op het toestel bewaren we enkel wat nodig is om ingelogd te blijven en je instellingen te onthouden. Geen trackers, dus geen cookiemelding.',
        'Testfase: in de overzichten van de beheerder staat de voornaam. Bij de lancering wordt dat een schuilnaam.',
        'De enquête loopt via een aparte dienst, zonder naam.'))));
}

export const privacyVenster = () => leesVenster('Privacytekst', privacyInhoud());

// Over Beurscode: wat het wel en niet is (geen beleggingsadvies).
export const overVenster = () => leesVenster('Over Beurscode', h('div', { style: { display: 'flex', flexDirection: 'column', gap: '10px' } },
  p('Beurscode legt uit hoe beleggen werkt. We kennen je persoonlijke situatie niet en raden nooit aan om iets te kopen of te verkopen. Het is dus geen beleggingsadvies.'),
  p('Voorbeelden en cijfers dienen om te leren. Productnamen staan er als voorbeeld, niet als aanbeveling.'),
  p('Wie belegt, kan geld verliezen. Het verleden is geen garantie voor de toekomst.')));

function leesVenster(titel, inhoud) {
  const venster = h('div', { class: 'venster-achter', role: 'dialog', 'aria-modal': 'true', 'aria-label': titel,
    style: { position: 'fixed', inset: 0, background: 'rgba(0,0,0,.45)', zIndex: 50, display: 'flex', alignItems: 'flex-end', justifyContent: 'center' },
    onclick: (e) => { if (e.target === venster) venster.remove(); } },
  h('div', { class: 'kaart', style: { maxWidth: '560px', width: '100%', maxHeight: '85dvh', overflow: 'auto', borderRadius: '20px 20px 0 0', display: 'flex', flexDirection: 'column', gap: '14px' } },
    h('h2', { style: { margin: 0 } }, titel), inhoud,
    h('button', { class: 'knop', type: 'button', onclick: () => venster.remove() }, 'Sluiten')));
  document.body.append(venster);
}

// ---------------------------------------------------------------------------
// Beheer: gezinnen uitnodigen
// ---------------------------------------------------------------------------
// afzender: de voornaam van de ingelogde beheerder (nooit hier invullen: de repo is openbaar).
export function mailVoor(u, afzender = '') {
  const onderwerp = 'Je kind leren beleggen? Probeer gratis Beurscode';
  const tot = u.geldig_tot ? new Date(u.geldig_tot).toLocaleDateString('nl-BE', { day: 'numeric', month: 'long' }) : null;
  const tekst = [
    `Hallo${u.voornaam_ouder ? ` ${u.voornaam_ouder}` : ''},`, '',
    'Als ouder wil je je kinderen meegeven wat ze later echt nodig hebben. Leren omgaan met geld hoort daar voor mij zeker bij. Op school leren jongeren wel iets over budget en sparen, maar hoe beleggen werkt, blijft voor veel tieners een ver-van-mijn-bedshow. Terwijl net zij de tijd aan hun kant hebben.', '',
    'Daarom maakte ik Beurscode: een leer-app die tieners spelend de basis van sparen en beleggen uitlegt. Daarna verdelen ze een virtueel startkapitaal en volgen ze dat een jaar op, samen met jou. Eerlijk en rustig, zonder hype. Ik zou het fijn vinden als jouw kinderen willen meetesten. Meespelen is gratis.', '',
    'Voor wie is het? Vooral voor de tweede en derde graad van het secundair, ongeveer 14 tot 18 jaar. Maar zeker ook voor elke jongere die wil leren over beleggen en de beurs. Zit je kind nog in de eerste graad en is het gemotiveerd? Dan kan het ook, het liefst als jij meespeelt.', '',
    'Wat leren ze?',
    '• Waarom geld op een spaarrekening minder waard kan worden, en hoe de rentesneeuwbal werkt.',
    '• Wat aandelen, obligaties en ETF’s zijn, en waarom spreiden belangrijk is.',
    '• Hoe kosten en belastingen de opbrengst verkleinen.',
    '• Hoe je rustig blijft als de beurs daalt, en hoe je oplichting herkent.', '',
    'Hoe werkt het?',
    `• ${AANTAL_LEVELS} korte levels van 10 à 20 minuten, met uitleg, animaties en vragen. Na elk level ontcijfert je kind een getal van de code.`,
    '• Er gebeurt niets met echt geld, er is geen reclame, en de app geeft geen beleggingsadvies. Je kind leert begrijpen hoe het werkt; wat het daar later mee doet, blijft een eigen keuze.',
    '• De app werkt op elke smartphone, gewoon in de browser.', '',
    `Zo begin je (tot ${u.max_kinderen || 3} kinderen, elk met een eigen account):`,
    `1. Open deze persoonlijke link op de telefoon van je kind: ${link(u.code)}`,
    '2. Geef toestemming als ouder en vul de voornaam en het geboortejaar van je kind in.',
    '3. Zet de app op het beginscherm van die telefoon, nog voor je kind begint. De app toont hoe het moet. Op een iPhone kies je daarna in de app op het beginscherm nog één keer de naam en vul je het wachtwoord in.',
    '4. Geef de telefoon aan je kind. Nog een kind? Open dezelfde link op zijn of haar telefoon.', '',
    `Lukt het niet meteen? In de handleiding staat alles stap voor stap, met beelden: ${HANDLEIDING_URL}`, '',
    `De link blijft ${tot ? `tot ${tot}` : '30 dagen'} geldig om kinderen toe te voegen. Op het einde vraag ik je om een korte online enquête in te vullen, zodat ik de app kan verbeteren.`, '',
    'Wil je zelf ook bijleren? Met dezelfde link kan je ook een account voor jezelf maken.', '',
    'Na de laatste test mag je kind een virtueel startkapitaal verdelen over verschillende beleggingen en volgt het die een jaar lang met echte koersen. Jij krijgt dan elke maand een korte mail met een idee om er samen over te praten. Zo blijft het gesprek over geld thuis levendig.', '',
    'Vragen? Antwoord gewoon op deze mail.', '',
    'Vriendelijke groeten,', ...(afzender ? [afzender] : []),
  ].join('\n');
  return { onderwerp, tekst, href: `mailto:${encodeURIComponent(u.email)}?subject=${encodeURIComponent(onderwerp)}&body=${encodeURIComponent(tekst)}` };
}

// naWissen: het hele beheerscherm opnieuw laden, zodat het gezin ook uit de keuzelijsten bij de spelers verdwijnt.
export async function uitnodigingenKaart(naWissen, afzender = '') {
  const lijst = h('div', { style: { display: 'flex', flexDirection: 'column', gap: '10px' } });
  const veld = (id, label, extra = {}) => { const i = h('input', { id, ...extra }); return [i, h('div', { class: 'veld' }, h('label', { for: id }, label), i)]; };
  const [email, emailVeld] = veld('ui-email', 'E-mailadres van de ouder', { type: 'email', autocomplete: 'off' });
  const [ouder, ouderVeld] = veld('ui-ouder', 'Voornaam van de ouder', { type: 'text', maxlength: 40 });
  const fout = h('p', { class: 'fout-tekst', role: 'alert' });
  const knop = h('button', { class: 'knop', type: 'submit' }, 'Maak uitnodiging');
  const form = h('form', { style: { display: 'flex', flexDirection: 'column', gap: '12px' }, onsubmit: async (e) => {
    e.preventDefault(); fout.textContent = '';
    if (!/^\S+@\S+\.\S+$/.test(email.value.trim())) { fout.textContent = 'Vul een geldig e-mailadres in.'; return; }
    knop.disabled = true;
    try {
      const u = await data.maakUitnodiging({ email: email.value.trim().toLowerCase(), voornaam_ouder: ouder.value.trim() || null });
      email.value = ''; ouder.value = '';
      await vul(); toast(`Uitnodiging voor ${u.email} gemaakt`);
    } catch (err) { fout.textContent = err.message; }
    knop.disabled = false;
  } }, emailVeld, ouderVeld, fout, knop);

  function rij(u) {
    const m = mailVoor(u, afzender);
    const leden = u.gezin_leden || [];
    const geldig = new Date(u.geldig_tot) > new Date();
    const datum = (d) => new Date(d).toLocaleDateString('nl-BE', { day: 'numeric', month: 'long', year: 'numeric' });
    return h('div', { class: 'bonus-kaart', style: { display: 'flex', flexDirection: 'column', gap: '8px' } },
      h('b', {}, `${u.voornaam_ouder || 'Gezin'} · ${u.email}`),
      h('span', { class: 'klein' }, leden.some((k) => !k.ouder) ? `Kinderen (${leden.filter((k) => !k.ouder).length} van ${u.max_kinderen}): ${leden.filter((k) => !k.ouder).map((k) => `${k.voornaam}${k.geboortejaar ? ` (${k.geboortejaar})` : ''}`).join(', ')}` : 'Nog geen kinderen toegevoegd'),
      leden.some((k) => k.ouder) ? h('span', { class: 'klein' }, 'De ouder speelt zelf ook mee.') : null,
      h('span', { class: 'klein' }, `${u.verstuurd_op ? `Verstuurd op ${datum(u.verstuurd_op)} · ` : 'Nog niet verstuurd · '}${geldig ? `geldig tot ${datum(u.geldig_tot)}` : 'verlopen'}`),
      u.tweede_email === undefined ? null : h('div', { class: 'veld' }, h('label', { class: 'klein', for: `tweede-${u.code}` }, 'Rapporten ook naar (tweede ouder)'),
        h('input', { id: `tweede-${u.code}`, type: 'email', autocomplete: 'off', placeholder: 'optioneel', value: u.tweede_email || '', onchange: async (e) => {
          const v = e.target.value.trim().toLowerCase();
          if (v && !/^[^\s@,;<>]+@[^\s@,;<>]+\.[^\s@,;<>]+$/.test(v)) { toast('Dat e-mailadres klopt niet.'); return; }
          try { await data.wijzigTweedeOuder(u.code, v || null); toast(v ? 'Tweede ouder bewaard' : 'Tweede ouder gewist'); } catch (err) { toast(err.message); }
        } })),
      h('div', { style: { display: 'flex', gap: '8px', flexWrap: 'wrap' } },
        geldig ? h('a', { class: 'knop klein-knop', href: m.href, onclick: () => { data.markeerVerstuurd(u.code).then(vul); } }, 'Mail versturen') : null,
        h('button', { class: 'knop tweede klein-knop', type: 'button', onclick: async () => {
          try { await navigator.clipboard.writeText(link(u.code)); toast('Link gekopieerd'); } catch { window.prompt('Kopieer de link:', link(u.code)); }
        } }, 'Link kopiëren'),
        geldig ? h('button', { class: 'knop tweede klein-knop', type: 'button', onclick: async () => {
          try { await navigator.clipboard.writeText(`${m.onderwerp}\n\n${m.tekst}`); toast('Onderwerp en tekst gekopieerd'); } catch { window.prompt('Kopieer de tekst:', m.tekst); }
        } }, 'Tekst kopiëren') : null,
        h('button', { class: 'linkknop', type: 'button', onclick: async () => {
          const wat = leden.length
            ? `Het gezin ${u.voornaam_ouder || u.email} verwijderen? De gezinslink werkt daarna niet meer en ${leden.map((k) => k.voornaam).join(', ')} ${leden.length > 1 ? 'zijn' : 'is'} niet meer aan dit gezin gekoppeld. Accounts en voortgang blijven bestaan.`
            : `De uitnodiging voor ${u.email} intrekken? De link werkt daarna niet meer.`;
          if (!await vraag(wat, { ja: leden.length ? 'Verwijderen' : 'Intrekken' })) return;
          try { await data.wisUitnodiging(u.code); toast(leden.length ? 'Gezin verwijderd' : 'Uitnodiging ingetrokken'); if (naWissen) naWissen(); else vul(); } catch (err) { toast(err.message); }
        } }, leden.length ? 'Gezin verwijderen' : 'Intrekken')));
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
    h('p', { class: 'klein', style: { margin: 0 } }, 'Maak per gezin één persoonlijke link, voor tot 3 kinderen en 30 dagen geldig om kinderen toe te voegen. ‘Mail versturen’ opent je eigen mailprogramma met een kant-en-klare tekst. De ouder geeft per kind toestemming; het niveau volgt uit de leeftijd (vanaf 15 jaar verdieping) en kan je hieronder aanpassen.'),
    form, h('h3', { style: { margin: '6px 0 0' } }, 'Gezinslinks'), lijst);
}
