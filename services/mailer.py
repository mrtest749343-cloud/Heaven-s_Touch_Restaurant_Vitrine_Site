"""
services/mailer.py — Envoi des emails de confirmation/annulation de
réservation via SMTP Gmail (smtplib). Les identifiants (SMTP_USER,
SMTP_PASSWORD) sont lus depuis les variables d'environnement, jamais
codés en dur.

L'envoi est fait de façon synchrone et volontairement simple/rapide : sur
Vercel, chaque requête est une fonction serverless avec un timeout strict
(10 s plan gratuit / 60 s plan Pro), donc pas de file d'attente ni de
tâche de fond ici.
"""

import smtplib
import ssl
from email.message import EmailMessage

import config


def _send_email(to_address, subject, body):
    if not config.SMTP_USER or not config.SMTP_PASSWORD:
        # En local sans identifiants configurés, on évite de planter le
        # flux de réservation : on log simplement au lieu d'envoyer.
        print(f"[mailer] SMTP non configuré — email non envoyé à {to_address}: {subject}")
        return False

    message = EmailMessage()
    message["From"] = config.SMTP_USER
    message["To"] = to_address
    message["Subject"] = subject
    message.set_content(body)

    context = ssl.create_default_context()
    try:
        with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=10) as server:
            server.starttls(context=context)
            server.login(config.SMTP_USER, config.SMTP_PASSWORD)
            server.send_message(message)
        return True
    except Exception as exc:
        print(f"[mailer] Échec de l'envoi de l'email à {to_address}: {exc}")
        return False


def send_booking_confirmation(booking):
    subject = "Heaven's Touch — Confirmation de votre réservation"
    body = (
        f"Bonjour {booking['full_name']},\n\n"
        f"Votre réservation chez Heaven's Touch est confirmée :\n\n"
        f"  Date : {booking['date']}\n"
        f"  Heure : {booking['time_slot']}\n"
        f"  Nombre de convives : {booking['nb_guests']}\n"
        f"  Table : {booking['table_ref']}\n\n"
        f"Nous avons hâte de vous accueillir !\n\n"
        f"— L'équipe Heaven's Touch"
    )
    return _send_email(booking["email"], subject, body)


def send_cancellation_confirmation(booking):
    subject = "Heaven's Touch — Annulation de votre réservation"
    body = (
        f"Bonjour {booking['full_name']},\n\n"
        f"Votre réservation du {booking['date']} à {booking['time_slot']} "
        f"a bien été annulée.\n\n"
        f"Au plaisir de vous accueillir une prochaine fois.\n\n"
        f"— L'équipe Heaven's Touch"
    )
    return _send_email(booking["email"], subject, body)
