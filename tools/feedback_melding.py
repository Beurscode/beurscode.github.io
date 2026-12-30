"""Seintje aan de beheerder als er nieuwe meldingen via de feedbackknop zijn. Gestart door feedback.yml (elk half uur).

Eerst een pushmelding naar de toestellen waarop de beheerder meldingen aanzette; lukt dat niet, dan een korte mail naar
het adres van Beurscode zelf (MAIL_VAN). Daarna staan de meldingen op 'gemeld', zodat er niets dubbel komt.
Het logboek van GitHub is openbaar: hier komen enkel aantallen in, geen namen of tekst."""
import os, sys
from urllib.parse import quote
import bonus_mail, push

api = bonus_mail.api


def main():
    if not bonus_mail.URL or not bonus_mail.SLEUTEL:
        print('feedback: geen Supabase-sleutel, overgeslagen'); return
    try:
        nieuw = api('/rest/v1/feedback?select=id,soort&gemeld=eq.false&order=tijd.asc&limit=200') or []
    except Exception as e:
        print(f'feedback: overgeslagen ({type(e).__name__}: feedback.sql nog niet uitgevoerd?)'); return
    if not nieuw:
        print('feedback: niets nieuws'); return
    n = len(nieuw)
    titel = f'{n} nieuwe melding{"" if n == 1 else "en"}'
    tekst = 'Bekijk ze in Ik › Beheer › Feedback.'
    beheerders = [p['id'] for p in api('/rest/v1/profielen?select=id&rol=eq.beheerder') or []]
    geheim, toestellen = push.laad(api)
    gelukt = bool(geheim) and any(push.stuur_push(api, geheim, toestellen.get(b, []), titel, tekst) for b in beheerders)
    if not gelukt and os.environ.get('MAIL_VAN'):
        gelukt = bonus_mail.stuur(os.environ['MAIL_VAN'], f'Beurscode: {titel}', f'{titel} via de feedbackknop.\n\n{tekst}\n{bonus_mail.APP}\n')
    if not gelukt:
        print(f'feedback: {n} nieuw, maar geen seintje kunnen sturen (geen toestel met meldingen en geen mail)'); return
    ids = ','.join(r['id'] for r in nieuw)
    api(f'/rest/v1/feedback?id=in.({quote(ids, safe=",-")})', 'PATCH', {'gemeld': True})
    print(f'feedback: seintje gestuurd voor {n} melding(en)')


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f'feedback: overgeslagen ({type(e).__name__})'); sys.exit(0)
