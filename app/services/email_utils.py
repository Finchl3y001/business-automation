import smtplib
from email.message import EmailMessage
from ..core.config import Settings

def send_reset_email_task(email: str, reset_link: str, settings: Settings):
    """This function runs in the background and sends the actual email."""
    try:
        msg = EmailMessage()
        msg["Subject"] = "Password Reset Request"
        msg["From"] = settings.EMAIL_FROM
        msg["To"] = email
        msg.set_content(f"Click the following link to reset your password: {reset_link}")

        # Connect to your SMTP server
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            if settings.SMTP_STARTTLS:
                server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
            
    except Exception as e:
        # Crucial for background tasks since they don't block the main API response
        print(f"Background email task failed for {email}: {e}")
