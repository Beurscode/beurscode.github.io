"""Pushmelding om 17 uur (Belgische tijd) voor wie 3 dagen geen nieuw level afwerkte. Gestart door herinnering.yml.

GitHub plant in UTC: de job draait om 15 en om 16 uur UTC, en gaat enkel door als het in Brussel 17 uur is.
Zo valt de melding het hele jaar om 17 uur, ook na de overgang naar zomer- of wintertijd."""
import datetime, os, sys
from zoneinfo import ZoneInfo
import bonus_mail

if __name__ == '__main__':
    uur = datetime.datetime.now(ZoneInfo('Europe/Brussels')).hour
    if uur != 17 and os.environ.get('GITHUB_EVENT_NAME') == 'schedule':
        print(f'herinnering: het is {uur} uur in Brussel, niet 17 uur; overgeslagen'); sys.exit()
    if not bonus_mail.URL or not bonus_mail.SLEUTEL:
        print('herinnering: geen Supabase-sleutel, overgeslagen'); sys.exit()
    try:
        bonus_mail.herinneringen()
    except Exception as e:
        print(f'herinnering: overgeslagen ({type(e).__name__})')
