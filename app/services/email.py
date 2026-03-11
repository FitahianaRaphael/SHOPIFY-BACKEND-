import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.config import settings
import logging

logger = logging.getLogger(__name__)


def send_email(to: str, subject: str, html_body: str) -> bool:
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = f"{settings.EMAILS_FROM_NAME} <{settings.EMAILS_FROM_EMAIL}>"
        msg["To"] = to
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.ehlo()
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(settings.EMAILS_FROM_EMAIL, to, msg.as_string())
        return True
    except Exception as e:
        logger.error(f"Failed to send email to {to}: {e}")
        return False


def send_order_confirmation(to: str, order_number: str, total: float):
    html = f"""
    <h2>Merci pour votre commande !</h2>
    <p>Votre commande <strong>{order_number}</strong> a bien été reçue.</p>
    <p>Total : <strong>{total:.2f} €</strong></p>
    <p>Vous recevrez un email dès que votre commande sera expédiée.</p>
    """
    send_email(to, f"Confirmation de commande {order_number}", html)


def send_password_reset(to: str, reset_link: str):
    html = f"""
    <h2>Réinitialisation de mot de passe</h2>
    <p>Cliquez sur le lien ci-dessous pour réinitialiser votre mot de passe :</p>
    <a href="{reset_link}">Réinitialiser mon mot de passe</a>
    <p>Ce lien expire dans 1 heure.</p>
    """
    send_email(to, "Réinitialisation de mot de passe", html)
