import smtplib
from email.message import EmailMessage
from ..core.config import Settings

def send_reset_email_task(email: str, reset_link: str, settings: Settings):
    """Background task to send a password reset link."""
    try:
        msg = EmailMessage()
        msg["Subject"] = "Password Reset Request"
        msg["From"] = settings.EMAIL_FROM
        msg["To"] = email
        msg.set_content(f"Click the following link to reset your password: {reset_link}")

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            if settings.SMTP_STARTTLS:
                server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
    except Exception as e:
        print(f"Background email reset task failed for {email}: {e}")


def send_verification_email_task(email: str, verification_link: str, settings: Settings):
    """Background task to send an account verification link."""
    try:
        msg = EmailMessage()
        msg["Subject"] = "Verify Your Account"
        msg["From"] = settings.EMAIL_FROM
        msg["To"] = email
        msg.set_content(
            f"Thank you for registering! Please click the link below to verify your account:\n\n"
            f"{verification_link}\n\n"
            f"This link will expire in 24 hours."
        )

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            if settings.SMTP_STARTTLS:
                server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
    except Exception as e:
        print(f"Background verification email task failed for {email}: {e}")
