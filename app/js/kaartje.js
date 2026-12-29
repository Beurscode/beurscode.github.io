// Persoonlijk kaartje van de ouders (zie supabase/kaartjes.sql). Teksten en opnames staan enkel in de databank.
import { h, toon, toast } from './ui.js';
import { speler } from './audio.js';
import * as data from './data.js';

let klank = null;
export function stopOpname() { if (klank) { klank.pause(); klank = null; } }

// Knop om de opname te beluisteren; nog eens tikken stopt ze.
export function luisterKnop(spelerId, soort) {
  const rust = 'Luister naar papa';
  let bron = null;
  const laden = data.laadOpname(spelerId, soort).then((b) => { bron = b; }, () => {}); // vooraf laden: iPhone speelt enkel af vlak na een tik
  const knop = h('button', { class: 'knop tweede', type: 'button', onclick: async () => {
    if (klank) { stopOpname(); knop.textContent = rust; return; }
    if (!bron) { knop.textContent = 'Even geduld…'; await laden; }
    if (!bron) { knop.textContent = rust; toast('De opname kon niet geladen worden.'); return; }
    speler.stop();
    const a = new Audio(bron); klank = a; knop.textContent = 'Stop';
    a.onended = () => { if (klank === a) klank = null; knop.textContent = rust; };
    a.play().catch(() => { if (klank === a) klank = null; knop.textContent = rust; toast('Tik nog eens om te luisteren.'); });
  } }, rust);
  return knop;
}

const sleutel = (id) => `kdk-kaartje-${id}`;
export const kaartjeGezien = (id) => localStorage.getItem(sleutel(id)) === '1';

export function toonKaartje(kaartje, spelerId, verder, knopTekst = 'Let’s go!') {
  toon(h('main', { class: 'scherm' },
    h('div', { style: { fontSize: '56px', textAlign: 'center', paddingTop: '12px' }, 'aria-hidden': 'true' }, '🎁'),
    kaartje.heeft_audio_kaart ? luisterKnop(spelerId, 'kaart') : null,
    h('div', { class: 'kaart persoonlijk-kaartje' }, kaartje.kaart),
    h('div', { class: 'duw-onder' },
      h('button', { class: 'knop', onclick: () => { stopOpname(); localStorage.setItem(sleutel(spelerId), '1'); verder(); } }, knopTekst))));
}

// Beheer: het kaartje van één speler schrijven, met een eigen opname erbij.
export function kaartjeBeheer(s, bestaand) {
  const k = { ...(bestaand || {}) };
  const deel = (soort, titel, rijen) => {
    const vak = h('textarea', { rows: rijen, 'aria-label': titel, style: { width: '100%', borderRadius: '10px', border: '1.5px solid var(--rand)', padding: '10px', background: 'var(--card)', color: 'inherit', font: 'inherit', fontSize: '16px' } });
    vak.value = k[soort] || '';
    const stand = h('span', { class: 'klein' });
    const wis = h('button', { class: 'linkknop', type: 'button', onclick: async () => { try { await data.bewaarKaartje(s.id, { [`audio_${soort}`]: null }); k[`heeft_audio_${soort}`] = false; werkBij(); toast('Opname gewist'); } catch (e) { toast(e.message); } } }, 'Opname wissen');
    const hoor = h('div');
    const werkBij = () => { const er = k[`heeft_audio_${soort}`]; stand.textContent = er ? 'Er staat een opname bij.' : 'Nog geen opname.'; wis.hidden = !er; hoor.replaceChildren(...(er ? [luisterKnop(s.id, soort)] : [])); };
    const bestand = h('input', { type: 'file', accept: 'audio/*,.m4a,.mp3,.aac', 'aria-label': `Opname bij: ${titel}`, onchange: async (e) => {
      const f = e.target.files[0]; if (!f) return;
      if (f.size > 4e6) { toast('Deze opname is te groot (meer dan 4 MB). Hou ze korter dan 2 minuten.'); e.target.value = ''; return; }
      stand.textContent = 'Opname wordt bewaard…';
      try {
        const url = await new Promise((ja, nee) => { const r = new FileReader(); r.onload = () => ja(r.result); r.onerror = nee; r.readAsDataURL(f); });
        await data.bewaarKaartje(s.id, { [`audio_${soort}`]: url }); k[`heeft_audio_${soort}`] = true; toast('Opname bewaard');
      } catch (err) { toast(err.message || 'Bewaren lukte niet.'); }
      e.target.value = ''; werkBij();
    } });
    werkBij();
    return [h('b', {}, titel), vak, h('button', { class: 'knop tweede klein-knop', type: 'button', onclick: async () => { try { await data.bewaarKaartje(s.id, { [soort]: vak.value.trim() || null }); toast('Tekst bewaard'); } catch (e) { toast(e.message); } } }, 'Tekst bewaren'), stand, bestand, hoor, wis];
  };
  return h('details', {}, h('summary', { style: { fontWeight: 700, padding: '6px 0' } }, `Persoonlijk kaartje${k.kaart ? ' ✓' : ''}`),
    h('div', { style: { display: 'flex', flexDirection: 'column', gap: '8px', paddingTop: '6px' } }, deel('kaart', 'Bij de start', 9), deel('kluis', 'Als de kluis opengaat', 5)));
}
