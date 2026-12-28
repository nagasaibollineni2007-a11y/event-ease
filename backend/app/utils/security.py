import hashlib
import hmac
import re
import secrets
import time
from collections import defaultdict, deque
from functools import wraps

from flask import current_app, jsonify, request
from flask_jwt_extended import get_jwt, get_jwt_identity, verify_jwt_in_request
from werkzeug.security import check_password_hash, generate_password_hash

from app.models import User


_RATE_LIMIT_STORE = defaultdict(deque)


def hash_password(password: str) -> str:
    return generate_password_hash(password, method="pbkdf2:sha256:600000")


def verify_password(password_hash: str, password: str) -> bool:
    return check_password_hash(password_hash, password)


def hash_secret_token(raw_value: str) -> str:
    secret = current_app.config.get("SECRET_KEY", "fallback").encode("utf-8")
    return hmac.new(secret, raw_value.encode("utf-8"), hashlib.sha256).hexdigest()


def generate_otp_code() -> str:
    return f"{secrets.randbelow(1000000):06d}"


def generate_reset_token() -> str:
    return secrets.token_urlsafe(32)


def validate_password_strength(password: str):
    if not password or len(password) < 8:
        return "Password must be at least 8 characters long."
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        return "Password must contain both letters and numbers."
    return None


def validate_email_format(email: str) -> bool:
    return bool(email and re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()))


def validate_mobile_format(mobile: str) -> bool:
    cleaned = re.sub(r"[\s\-+]", "", mobile or "")
    return bool(re.match(r"^\d{10,15}$", cleaned))


def check_rate_limit(key: str, limit: int, window_seconds: int) -> bool:
    """Sliding-window rate limiter. Returns True if allowed, False if exceeded."""
    if current_app.config.get("TESTING"):
        return True
    now = time.time()
    bucket = _RATE_LIMIT_STORE[key]
    while bucket and bucket[0] <= now - window_seconds:
        bucket.popleft()
    if len(bucket) >= limit:
        return False
    bucket.append(now)
    return True


def rate_limit(limit: int, window_seconds: int, key_prefix: str):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            ip = request.remote_addr or "unknown"
            key = f"{key_prefix}:{ip}"
            if not check_rate_limit(key, limit, window_seconds):
                return (
                    jsonify(
                        {
                            "error": "Too many requests. Please wait before trying again.",
                            "code": "RATE_LIMITED",
                        }
                    ),
                    429,
                )
            return fn(*args, **kwargs)

        return wrapper

    return decorator


def role_required(*allowed_roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            user_id = get_jwt_identity()
            user = User.query.get(int(user_id)) if user_id else None
            if not user or not user.is_active or user.is_suspended:
                return (
                    jsonify(
                        {
                            "error": "Account is inactive or suspended.",
                            "code": "ACCOUNT_DISABLED",
                        }
                    ),
                    403,
                )
            if claims.get("role") not in allowed_roles or user.role not in allowed_roles:
                return (
                    jsonify(
                        {
                            "error": "You do not have permission to access this resource.",
                            "code": "FORBIDDEN",
                        }
                    ),
                    403,
                )
            return fn(*args, **kwargs)

        return wrapper

    return decorator
