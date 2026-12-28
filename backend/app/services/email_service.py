import logging
import smtplib
from email.message import EmailMessage
from flask import current_app

logger = logging.getLogger(__name__)


def is_smtp_configured() -> bool:
    cfg = current_app.config
    return bool(cfg.get("MAIL_SERVER") and cfg.get("MAIL_USERNAME") and cfg.get("MAIL_PASSWORD"))


def send_email(to_email: str, subject: str, body_text: str):
    """
    Sends an email via configured SMTP.
    Returns (sent: bool, mode: str, error_message: str | None).
    Never pretends an email was sent when SMTP is unconfigured.
    """
    if not is_smtp_configured():
        return (
            False,
            "UNCONFIGURED",
            "Email service is not configured. Set MAIL_SERVER, MAIL_USERNAME, and MAIL_PASSWORD in environment variables.",
        )

    cfg = current_app.config
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = cfg.get("MAIL_DEFAULT_SENDER") or cfg.get("MAIL_USERNAME")
    msg["To"] = to_email
    msg.set_content(body_text)

    try:
        with smtplib.SMTP(cfg["MAIL_SERVER"], cfg["MAIL_PORT"], timeout=15) as server:
            if cfg.get("MAIL_USE_TLS", True):
                server.starttls()
            server.login(cfg["MAIL_USERNAME"], cfg["MAIL_PASSWORD"])
            server.send_message(msg)
        return True, "SMTP", None
    except Exception as exc:
        logger.exception("SMTP email send failed")
        return False, "SMTP_ERROR", f"Failed to send email: {str(exc)}"
