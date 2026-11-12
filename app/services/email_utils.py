import smtplib
from email.message import EmailMessage

from ..core.config import Settings


def _send_email(message: EmailMessage, settings: Settings) -> None:
    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
        if settings.SMTP_STARTTLS:
            server.starttls()

        if settings.SMTP_USER or settings.SMTP_PASSWORD:
            if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
                raise ValueError("SMTP_USER and SMTP_PASSWORD must both be set for SMTP authentication.")
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)

        server.send_message(message)


def send_reset_email_task(email: str, reset_link: str, settings: Settings) -> None:
    """Background task to send a password reset link."""
    msg = EmailMessage()
    msg["Subject"] = "Password Reset Request"
    msg["From"] = settings.EMAIL_FROM
    msg["To"] = email
    msg.set_content(f"Click the following link to reset your password: {reset_link}")
    _send_email(msg, settings)


def send_verification_email_task(email: str, verification_link: str, settings: Settings) -> None:
    """Background task to send an account verification link."""
    msg = EmailMessage()
    msg["Subject"] = "Verify Your Account"
    msg["From"] = settings.EMAIL_FROM
    msg["To"] = email
    msg.set_content(
        f"Thank you for registering! Please click the link below to verify your account:\n\n"
        f"{verification_link}\n\n"
        f"This link will expire in 24 hours."
    )
    _send_email(msg, settings)
