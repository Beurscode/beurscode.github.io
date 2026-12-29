"""Stuurt één testmail naar het afzendadres zelf, om de mailinstellingen te controleren.
Toont nooit adressen of sleutels: de repo is openbaar."""
import os
import smtplib
import sys

from bonus_mail import mail_klaar, stuur

if not mail_klaar():
    sys.exit('Mailinstellingen ontbreken: zet MAIL_SMTP_HOST, MAIL_SMTP_USER en MAIL_SMTP_PASS in GitHub Secrets.')
try:
    stuur(os.environ['MAIL_SMTP_USER'], 'Testmail van Beurscode',
          'Dit is een testmail. Komt hij aan, dan werken de rapportmails voor de ouders.\n\nBeurscode')
except smtplib.SMTPAuthenticationError as e:
    sys.exit(f'Aanmelden mislukt (code {e.smtp_code}): controleer MAIL_SMTP_USER en het app-wachtwoord in MAIL_SMTP_PASS.')
except Exception as e:
    sys.exit(f'Versturen mislukt: {type(e).__name__}')
print('Testmail verstuurd naar het afzendadres zelf.')
