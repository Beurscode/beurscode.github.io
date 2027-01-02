"""Spreekt alle zinnen van de begeleider in met Azure (één keer), voor de vrouwelijke en de mannelijke stem.

Leest de zinnen uit app/content/level*.json, app/content/eindtest.json en de vaste zinnen hieronder.
Een bestand wordt enkel (opnieuw) gemaakt als het nog niet bestaat of als de tekst veranderde.
Drukt nooit een sleutel af.
"""
import glob, hashlib, json, os, re, sys, time, urllib.request, urllib.error
from xml.sax.saxutils import escape

STEMMEN = {"vrouw": "nl-BE-DenaNeural", "man": "nl-BE-ArnaudNeural"}
VAST = {
    "alg-stem-1": "Hoi! Ik help je om je startkapitaal vrij te spelen. Samen leren we stap voor stap hoe beleggen werkt.",
    "alg-kennis-1": "Ik help je stap voor stap om te leren beleggen.",
    "alg-kennis-2": "Elk level dat je afwerkt, geeft je een getal van de code.",
    # Dagritme (zelfde tekst als VAST_ZIN in app/js/level.js)
    "alg-pauze-1": "Goed bezig, je bent alweer twee levels verder. Een pauze helpt om te onthouden wat je leerde. Wil je toch verder, dan kan dat.",
    "alg-genoeg-1": "Genoeg levels voor vandaag. Wat je leerde, blijft beter hangen als je er een nacht over slaapt. Morgen gaat het volgende level open.",
}
for n in range(0, 100):
    VAST[f"getal-{n:02d}"] = f"{n}."

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UIT = os.path.join(ROOT, "app", "audio")
LIJST = os.path.join(UIT, "teksten.json")  # welke tekst bij welk bestand hoort


def zinnen():
    alles = dict(VAST)

    def zoek(x):
        if isinstance(x, dict):
            if isinstance(x.get("id"), str) and isinstance(x.get("tekst"), str):
                alles[x["id"]] = x["tekst"]
            for v in x.values():
                zoek(v)
        elif isinstance(x, list):
            for v in x:
                zoek(v)

    for pad in sorted(glob.glob(os.path.join(ROOT, "app", "content", "level*.json"))) + [os.path.join(ROOT, "app", "content", "eindtest.json")]:
        with open(pad, encoding="utf-8") as f:
            inhoud = json.load(f)
        # Levels met "stem": false krijgen (nog) geen opnames: die maken we pas als het level helemaal af is.
        if inhoud.get("stem") is False:
            continue
        zoek(inhoud)
    return alles


# Jaartallen als jaartal laten uitspreken ('tweeduizend eenentwintig'), ook als er een ander getal op volgt
# ('begin 2021 30 euro' werd anders cijfer per cijfer gelezen). Bedragen (€, punt of komma erbij) blijven gewone getallen.
JAAR = re.compile(r"(?<![\d.,€])((?:1[6-9]|20)\d\d)(?![\d.,]\d)")


# Woorden die de stem anders verkeerd uitspreekt: hoe ze moeten klinken. Het hele woord wordt vervangen, ook in samenstellingen
# (obligatiehouders, staatsobligatie). Een nieuwe uitspraak geeft vanzelf een nieuwe opname.
UITSPRAAK = [
    (re.compile(r"\b(\w*)([Oo])bligati(\w*)"), lambda m: f"{m[1]}{m[2]}bligaatsi{m[3]}"),  # lange a: obli-gaa-tsie
    (re.compile(r"\b([Pp])ast\b"), lambda m: f"{m[1]}asst"),  # korte a: 'wat bij jou past' klonk als 'paast'
    (re.compile(r"\bETC(?:’s|'s|s)\b"), lambda m: "ee tee sees"),  # letter per letter: klonk als 'etcetera'
    (re.compile(r"\bEID\b(?=\.)"), lambda m: "ee ie dee"),  # Nederlandse letters: klonk Engels (level 16, goedgekeurd)
    (re.compile(r"\b([Mm])eebreng(\w*)"), lambda m: f"{m[1]}ee breng{m[2]}"),  # de b viel weg: 'meerengt'
]

# Afkortingen die letter per letter gelezen worden (gekozen door de beheerder uit vier proefopnames, zie uitspraakproef.py).
LETTERS = re.compile(r"\bETC\b(?!’s|'s)|\bEID\b(?!\.)")


def uitspraak(tekst):
    tekst = LETTERS.sub(lambda m: f"<say-as interpret-as='characters'>{m[0]}</say-as>", tekst)
    for patroon, hoe in UITSPRAAK:
        tekst = patroon.sub(lambda m: f"<sub alias='{hoe(m)}'>{m[0]}</sub>", tekst)
    return tekst


def voorlezen(tekst):
    return uitspraak(JAAR.sub(r"<say-as interpret-as='date' format='y'>\1</say-as>", escape(tekst)))


def spreek(key, regio, stem, tekst, metJaar=True):
    inhoud = voorlezen(tekst) if metJaar else escape(tekst)
    ssml = (f"<speak version='1.0' xml:lang='nl-BE'><voice name='{stem}'>"
            f"<prosody rate='-4%'>{inhoud}</prosody></voice></speak>").encode("utf-8")
    req = urllib.request.Request(
        f"https://{regio}.tts.speech.microsoft.com/cognitiveservices/v1", data=ssml, method="POST",
        headers={"Ocp-Apim-Subscription-Key": key, "Content-Type": "application/ssml+xml",
                 "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3", "User-Agent": "kraakdekluis"})
    for poging in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 400 and metJaar and "<say-as" in inhoud:
                print("Let op: Azure weigerde een jaartal-aanduiding; zin ingesproken zonder.")
                return spreek(key, regio, stem, tekst, metJaar=False)
            if e.code in (429, 500, 503) and poging < 3:
                time.sleep(2 + poging * 3)
                continue
            raise RuntimeError(f"Azure gaf HTTP {e.code}") from None


def main():
    key = os.environ.get("AZURE_SPEECH_KEY", "").strip()
    regio = os.environ.get("AZURE_SPEECH_REGION", "").strip().lower().replace(" ", "")
    if not key or not regio:
        print("Geen Azure-sleutel of regio: stemmen worden overgeslagen.")
        return 0
    os.makedirs(UIT, exist_ok=True)
    oud = json.load(open(LIJST, encoding="utf-8")) if os.path.exists(LIJST) else {}
    alles = zinnen()
    nieuw, gemaakt = {}, 0
    for wie, stem in STEMMEN.items():
        os.makedirs(os.path.join(UIT, wie), exist_ok=True)
        for zid, tekst in alles.items():
            spraak = voorlezen(tekst)  # zinnen met een jaartal krijgen zo een nieuwe opname
            h = hashlib.sha1(f"{stem}|{tekst if spraak == escape(tekst) else spraak}".encode()).hexdigest()[:12]
            pad = os.path.join(UIT, wie, f"{zid}.mp3")
            nieuw[f"{wie}/{zid}"] = h
            if os.path.exists(pad) and oud.get(f"{wie}/{zid}") == h:
                continue
            with open(pad, "wb") as f:
                f.write(spreek(key, regio, stem, tekst))
            gemaakt += 1
    # Bestanden van zinnen die niet meer bestaan, opruimen
    for sleutel in set(oud) - set(nieuw):
        pad = os.path.join(UIT, sleutel + ".mp3")
        if os.path.exists(pad):
            os.remove(pad)
    with open(LIJST, "w", encoding="utf-8") as f:
        json.dump(nieuw, f, ensure_ascii=False, indent=0, sort_keys=True)
    print(f"Stemmen klaar: {gemaakt} nieuwe bestanden, {len(nieuw)} in totaal.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
