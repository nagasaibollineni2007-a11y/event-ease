from datetime import datetime, timedelta, timezone
from flask import current_app

from app.extensions import db
from app.models import OTPRecord
from app.services.email_service import is_smtp_configured, send_email
from app.utils.security import generate_otp_code, hash_secret_token


OTP_EXPIRY_MINUTES = 5
RESEND_COOLDOWN_SECONDS = 60
MAX_RESENDS_PER_WINDOW = 5


def _ensure_utc(dt):
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def create_and_send_otp(email: str, purpose: str = "REGISTER"):
    email_norm = email.strip().lower()
    now = datetime.now(timezone.utc)

    # Check if SMTP is configured or DEV_OTP_MODE is explicitly enabled
    smtp_ready = is_smtp_configured()
    dev_mode = current_app.config.get("DEV_OTP_MODE", False)
    if not smtp_ready and not dev_mode:
        return {
            "ok": False,
            "error": "Email OTP delivery is unavailable because SMTP credentials are not configured.",
            "code": "EMAIL_NOT_CONFIGURED",
        }

    # Check cooldown on most recent unused OTP
    latest = (
        OTPRecord.query.filter_by(email=email_norm, purpose=purpose, is_used=False)
        .order_by(OTPRecord.created_at.desc())
        .first()
    )
    resend_count = 0
    if latest:
        last_sent = _ensure_utc(latest.last_sent_at)
        elapsed = (now - last_sent).total_seconds()
        if elapsed < RESEND_COOLDOWN_SECONDS:
            wait_sec = int(RESEND_COOLDOWN_SECONDS - elapsed) + 1
            return {
                "ok": False,
                "error": f"Please wait {wait_sec} seconds before requesting another OTP.",
                "code": "OTP_COOLDOWN",
                "retry_after": wait_sec,
            }
        if latest.resend_count >= MAX_RESENDS_PER_WINDOW and elapsed < 3600:
            return {
                "ok": False,
                "error": "Maximum OTP resend limit reached. Please try again later.",
                "code": "OTP_ABUSE_LIMIT",
            }
        resend_count = latest.resend_count + 1
        latest.is_used = True  # Invalidate previous unused OTP

    otp_code = generate_otp_code()
    record = OTPRecord(
        email=email_norm,
        purpose=purpose,
        otp_hash=hash_secret_token(otp_code),
        expires_at=now + timedelta(minutes=OTP_EXPIRY_MINUTES),
        attempts=0,
        max_attempts=5,
        resend_count=resend_count,
        last_sent_at=now,
        is_used=False,
    )
    db.session.add(record)
    db.session.commit()

    if smtp_ready:
        sent, _, err = send_email(
            email_norm,
            "Event Ease - Your Email Verification OTP",
            f"Your Event Ease verification code is: {otp_code}\n\nThis code expires in {OTP_EXPIRY_MINUTES} minutes. Do not share it with anyone.",
        )
        if not sent:
            return {"ok": False, "error": err, "code": "EMAIL_SEND_FAILED"}
        return {
            "ok": True,
            "delivery": "EMAIL",
            "message": "Verification OTP sent to your email address.",
            "expires_in_minutes": OTP_EXPIRY_MINUTES,
        }

    # Development-only OTP mode (never pretends an email was sent)
    return {
        "ok": True,
        "delivery": "DEV_OTP_MODE",
        "message": "SMTP is not configured. Running in Development-Only OTP Testing Mode (no email was sent).",
        "dev_otp": otp_code,
        "expires_in_minutes": OTP_EXPIRY_MINUTES,
    }


def verify_otp_code(email: str, otp_code: str, purpose: str = "REGISTER"):
    email_norm = email.strip().lower()
    now = datetime.now(timezone.utc)

    record = (
        OTPRecord.query.filter_by(email=email_norm, purpose=purpose, is_used=False)
        .order_by(OTPRecord.created_at.desc())
        .first()
    )
    if not record:
        return False, "No active OTP found. Please request a new verification code."

    expires_at = _ensure_utc(record.expires_at)
    if now > expires_at:
        record.is_used = True
        db.session.commit()
        return False, "OTP has expired. Please request a new verification code."

    if record.attempts >= record.max_attempts:
        record.is_used = True
        db.session.commit()
        return False, "Maximum verification attempts exceeded. Please request a new OTP."

    expected_hash = hash_secret_token(otp_code.strip())
    if expected_hash != record.otp_hash:
        record.attempts += 1
        if record.attempts >= record.max_attempts:
            record.is_used = True
        db.session.commit()
        remaining = max(0, record.max_attempts - record.attempts)
        return False, f"Invalid OTP. {remaining} attempts remaining."

    record.is_used = True
    db.session.commit()
    return True, None
