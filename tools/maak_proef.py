"""Maakt een proefpagina: enkel de blokjes die de beheerder moet nakijken, met de echte app-code en stemmen, zonder inloggen of databank.
Gebruik: python3 tools/maak_proef.py lijst.json uitmap audiomap      (audiomap = app/audio van gh-pages)
lijst.json: {"titel": "...", "stukjes": [{"level": 16, "blok": 1, "kijk": "waar je op let"}, {"zin": "l15-einde-1", "level": 15, "kijk": "..."}]}
Een 'zin' krijgt enkel een luisterknop met de tekst; een 'blok' opent de les op dat blokje."""
import json, os, re, shutil, sys
HIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app')
L = json.load(open(sys.argv[1], encoding='utf-8')); UIT = sys.argv[2]; AUDIO = sys.argv[3]
shutil.rmtree(UIT, ignore_errors=True)
for d in ('js', 'css', 'fonts', 'img', 'content', 'audio/vrouw'): os.makedirs(os.path.join(UIT, d))
def kop(a, b=None): shutil.copy(os.path.join(HIER, a), os.path.join(UIT, b or a))
def zoek(o, zid):
    if isinstance(o, dict):
        if o.get('id') == zid and 'tekst' in o: return o['tekst']
        o = list(o.values())
    if isinstance(o, list):
        for v in o:
            r = zoek(v, zid)
            if r: return r
for f in ('level ui audio feedback meting visuals bouwstenen simulaties wiel rondleiding tevreden koersen wereldkaart').split(): kop(f'js/{f}.js')
kop('css/app.css')
for f in os.listdir(os.path.join(HIER, 'fonts')):
    if f.endswith('.woff2'): kop(f'fonts/{f}')
for f in os.listdir(os.path.join(HIER, 'img')):
    if f.startswith('vrouw-') or f.endswith('.svg'): kop(f'img/{f}')
stukjes = []; zinnen = set()
for s in L['stukjes']:
    d = json.load(open(os.path.join(HIER, f"content/level{s['level']}.json"), encoding='utf-8'))
    s = {**s, 'titel': d['titel']}
    if 'blok' in s:
        b = d['blokjes'][s['blok'] - 1]; s['naam'] = b['titel']; s['waar'] = f"{s['blok'] + 2}/{len(d['blokjes']) + 6}"
        zinnen |= {c['id'] for k in b['kaarten'] for c in k['coach']}; kop(f"content/level{s['level']}.json")
    elif 'opname' in s: shutil.copy(s.pop('opname'), os.path.join(UIT, 'audio/vrouw', f"{s['zin']}.mp3"))  # een proefopname (tools/uitspraakproef.py), met eigen naam en tekst
    else: s['tekst'] = zoek(d, s['zin']); zinnen.add(s['zin'])
    stukjes.append(s)
for z in zinnen: shutil.copy(os.path.join(AUDIO, 'vrouw', f'{z}.mp3'), os.path.join(UIT, 'audio/vrouw', f'{z}.mp3'))
w = lambda p, t: open(os.path.join(UIT, p), 'w', encoding='utf-8').write(t)
w('js/config.js', "export const NAAM = 'Beurscode', BASELINE = '', SUPABASE_URL = '', SUPABASE_PUBLISHABLE_KEY = '', METING_UITGEBREID = false, BOUW = 'proef', MAX_PER_DAG = 0;\n")
w('js/data.js', """// Proefpagina: niets wordt bewaard of verstuurd.
const niets = async () => {}; const leeg = async () => [];
export { niets as bewaarAntwoord, niets as bewaarVoortgang, niets as markeerGekraakt, niets as bewaarFeedback, leeg as laadAntwoorden, leeg as laadVoortgang, leeg as laadCode };
export const meld = () => {}, sessieNu = () => null, bewaarBonusAf = () => {}, vandaagAf = () => 0, dagVol = () => false, opDag = () => false;
""")
w('js/bezig.js', """// Proefpagina: elke les opent meteen op het gekozen blokje, en keert daarna terug naar de lijst.
let punt = null; let klaar = null;
export const zet = (vorm, blok, doe) => { klaar = doe; punt = { vorm, pogingen: {}, punt: { f: 'blok', lijst: [blok], i: 0 }, st: { foutBlokjes: [], basisJuist: 0, basisTotaal: 0, reeks: 0, herhaling: false, herhalingen: 0 } }; };
export const lees = () => punt; export const wis = () => {}; export const vraagVerder = async () => 'verder';
export const bewaar = (_, __, stand) => { if (stand.punt.f === 'sim') { klaar(); throw new Error('klaar'); } }; // niet verder naar de simulatie
""")
w('js/proef.js', """import { h } from './ui.js';
import { speler } from './audio.js';
import { speelLevel } from './level.js';
import { zet } from './bezig.js';
const app = document.getElementById('app'); const gezien = new Set();
const { titel, stukjes } = await (await fetch('lijst.json')).json();
function lijst() {
  speler.stop();
  app.replaceChildren(h('main', { class: 'scherm proef' }, h('div', {}, h('h1', {}, titel), h('p', { class: 'zacht', style: { margin: '4px 0 0' } }, 'Tik op een stukje. Je komt er meteen, en nadien terug hier.')),
    stukjes.map((s, k) => {
      const kaart = h('div', { class: `kaart${gezien.has(k) ? ' gezien' : ''}`, style: { display: 'flex', flexDirection: 'column', gap: '8px' } },
        h('span', { class: 'label' }, `Level ${s.level}${s.waar ? ` · ${s.waar}` : ''}${gezien.has(k) ? ' · bekeken' : ''}`), h('b', {}, s.naam || s.titel), h('span', {}, s.kijk));
      if (s.zin) { const a = h('audio', { controls: true, preload: 'none', src: `audio/vrouw/${s.zin}.mp3`, style: { width: '100%' } }); kaart.append(h('span', { class: 'klein' }, s.tekst), a); } else kaart.append(h('button', { class: 'knop', onclick: () => open(k) }, 'Bekijk dit stukje'));
      return kaart;
    })));
  scrollTo(0, 0);
}
async function open(k) {
  const s = stukjes[k]; gezien.add(k);
  const inhoud = await (await fetch(`content/level${s.level}.json`)).json();
  zet(JSON.stringify(inhoud.blokjes.map((b) => [b.vragen, b.extra || []])), s.blok - 1, lijst);
  const levels = Array.from({ length: 16 }, (_, i) => ({ level: i + 1, afgewerkt: true }));
  speelLevel({ inhoud, profiel: { rol: 'beheerder', begeleider: 'vrouw', begeleider_naam: 'Noor' }, gebruiker: { id: 'proef' }, levels, naarHuis: lijst, naarLevel: lijst, naarEindtest: lijst });
}
lijst();
""")
w('lijst.json', json.dumps({'titel': L['titel'], 'stukjes': stukjes}, ensure_ascii=False, indent=1))
w('index.html', f"""<!DOCTYPE html>
<html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Beurscode nakijken</title>
<meta name="claude:search" content="Proefpagina van de leer-app Beurscode: een lijst met aangepaste lesstukjes. Een tik opent meteen dat stukje van de les, met de stem en de animaties, en keert daarna terug naar de lijst.">
<link rel="stylesheet" href="css/app.css">
<style>.proef{{gap:14px;padding-bottom:32px}}.feedbackknop{{display:none!important}}.gezien{{opacity:.65}}</style></head>
<body><div id="app"><p style="padding:24px">Even laden…</p></div>
<script>try{{localStorage.setItem('kdk-rondleiding-level','1');localStorage.getItem('x')}}catch(e){{const m={{}};Object.defineProperty(window,'localStorage',{{value:{{getItem:k=>m[k]??null,setItem:(k,v)=>{{m[k]=String(v)}},removeItem:k=>{{delete m[k]}}}}}})}}document.documentElement.dataset.thema='goud';</script>
<script type="module" src="js/proef.js"></script></body></html>
""")
n = sum(len(f) for _, _, f in os.walk(UIT)); print(f'{len(stukjes)} stukjes, {len(zinnen)} opnames, {n} bestanden')
