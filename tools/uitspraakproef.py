"""Spreekt enkele uitspraken van dezelfde zin in, zodat de beheerder de beste kan kiezen. Draait in de workflow 'Uitspraak proberen'.
Leest tools/uitspraakproef.json: {"naam": "zin met <sub>, <phoneme> of gewone tekst"} en schrijft proef/naam.mp3."""
import json, os, sys, urllib.error, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_audio as m
key = os.environ['AZURE_SPEECH_KEY'].strip(); regio = os.environ['AZURE_SPEECH_REGION'].strip().lower().replace(' ', '')
stem = m.STEMMEN['vrouw'] if isinstance(getattr(m, 'STEMMEN', None), dict) else 'nl-BE-DenaNeural'
os.makedirs('proef', exist_ok=True)
for naam, zin in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uitspraakproef.json'), encoding='utf-8')).items():
    ssml = f"<speak version='1.0' xml:lang='nl-BE'><voice name='{stem}'><prosody rate='-4%'>{zin}</prosody></voice></speak>".encode('utf-8')
    req = urllib.request.Request(f'https://{regio}.tts.speech.microsoft.com/cognitiveservices/v1', data=ssml, method='POST', headers={
        'Ocp-Apim-Subscription-Key': key, 'Content-Type': 'application/ssml+xml', 'X-Microsoft-OutputFormat': 'audio-24khz-48kbitrate-mono-mp3', 'User-Agent': 'beurscode'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: open(f'proef/{naam}.mp3', 'wb').write(r.read()); print(naam, 'ok')
    except urllib.error.HTTPError as e: print(naam, 'geweigerd', e.code)
