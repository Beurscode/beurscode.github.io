"""Testmelding: stuurt één pushmelding naar de toestellen die in het laatste kwartier meldingen aanzetten.
Met de hand te starten in GitHub › Actions › 'Testmelding' › Run workflow. Er staat geen naam of e-mailadres in."""
import datetime, sys
import bonus_mail, push

if __name__ == '__main__':
    if not bonus_mail.URL or not bonus_mail.SLEUTEL:
        print('testmelding: geen Supabase-sleutel'); sys.exit()
    geheim, toestellen = push.laad(bonus_mail.api)
    grens = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=15)
    recent = {s: [t for t in lijst if datetime.datetime.fromisoformat(t['aangemaakt'].replace('Z', '+00:00')) >= grens] for s, lijst in toestellen.items()}
    recent = {s: l for s, l in recent.items() if l}
    print(f'testmelding: {sum(map(len, recent.values()))} toestel(len) die in het laatste kwartier meldingen aanzetten')
    for s, lijst in recent.items():
        push.stuur_push(bonus_mail.api, geheim, lijst, 'Beurscode', 'Testmelding: de seintjes werken.')
