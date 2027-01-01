"""Verstuurt de uitnodigingsmails die de beheerder in de app in de wachtrij zette (supabase/uitnodigingsmail.sql).

Gestart door uitnodigingen.yml. Elke mail gaat eerst uit de wachtrij en wordt dan pas verstuurd: loopt er iets mis,
dan krijgt een ouder nooit twee keer dezelfde mail, en ziet de beheerder in de app dat hij moet nakijken.
Het logboek van GitHub is openbaar: hier komen enkel aantallen in, geen namen, adressen, links of tekst."""
import datetime, sys
from urllib.parse import quote
import bonus_mail

api = bonus_mail.api


def nu():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def main():
    if not bonus_mail.URL or not bonus_mail.SLEUTEL:
        print('uitnodigingen: geen Supabase-sleutel, overgeslagen'); return
    if not bonus_mail.mail_klaar():
        print('uitnodigingen: geen mailinstellingen, overgeslagen'); return
    try:
        rijen = api('/rest/v1/uitnodigingen?select=code,email,mail_onderwerp,mail_tekst&mail_gevraagd_op=not.is.null'
                    f'&geldig_tot=gt.{quote(nu())}&order=mail_gevraagd_op.asc&limit=20') or []
    except Exception as e:
        print(f'uitnodigingen: overgeslagen ({type(e).__name__}: uitnodigingsmail.sql nog niet uitgevoerd?)'); return
    gelukt = mislukt = 0
    for r in rijen:
        pad = f'/rest/v1/uitnodigingen?code=eq.{quote(r["code"], safe="")}'
        try:
            api(pad, 'PATCH', {'mail_gevraagd_op': None, 'mail_fout': 'onzeker'})
            if not r['mail_onderwerp'] or not r['mail_tekst']:
                raise ValueError('leeg')
            bonus_mail.stuur(r['email'], r['mail_onderwerp'], r['mail_tekst'])
            api(pad, 'PATCH', {'verstuurd_op': nu(), 'mail_fout': None, 'mail_onderwerp': None, 'mail_tekst': None})
            gelukt += 1
        except Exception as e:
            mislukt += 1
            print(f'uitnodigingen: één mail niet verstuurd of niet genoteerd ({type(e).__name__})')
    print(f'uitnodigingen: {gelukt} verstuurd, {mislukt} mislukt')
    if mislukt:
        sys.exit(1)


if __name__ == '__main__':
    main()
