import smtplib
from email.mime.text import MIMEText
import logging

# safe settings import — don't fail the module import if settings has an issue
try:
    import config.settings as settings
    SENDER_EMAIL = getattr(settings, "SENDER_EMAIL", None)
    SENDER_PASSWORD = getattr(settings, "SENDER_PASSWORD", None)
    MANAGER_EMAIL = getattr(settings, "MANAGER_EMAIL", None)
except Exception:
    SENDER_EMAIL = SENDER_PASSWORD = MANAGER_EMAIL = None

log = logging.getLogger(__name__)

class MailerTool:
    """Simple mailer — credentials checked when sending to avoid import-time failures."""
    def send_mail(self, subject: str, body: str, to_email: str = None) -> str:
        to = to_email or MANAGER_EMAIL
        if not SENDER_EMAIL or not SENDER_PASSWORD or not to:
            raise RuntimeError(
                "Missing email configuration (SENDER_EMAIL, SENDER_PASSWORD, MANAGER_EMAIL). "
                "Set env vars or check config/settings.py"
            )

        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = SENDER_EMAIL
        msg["To"] = to

        try:
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
                smtp.login(SENDER_EMAIL, SENDER_PASSWORD)
                smtp.send_message(msg)
        except Exception as e:
            log.exception("Failed to send mail")
            raise

        return f"Email sent to {to}"