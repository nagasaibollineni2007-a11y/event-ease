from datetime import datetime, timedelta, timezone
from flask import Blueprint, jsonify, request
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    get_jwt_identity,
    jwt_required,
)

from app.extensions import db
from app.models import (
    CustomerProfile,
    PasswordResetToken,
    User,
    UserRole,
    VendorProfile,
    VendorStatus,
)
from app.services.email_service import is_smtp_configured, send_email
from app.services.notification_service import notify_user
from app.services.otp_service import create_and_send_otp, verify_otp_code
from app.utils.security import (
    generate_reset_token,
    hash_password,
    hash_secret_token,
    rate_limit,
    validate_email_format,
    validate_mobile_format,
    validate_password_strength,
    verify_password,
)
from app.utils.uploads import save_uploaded_file

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register/customer")
@rate_limit(10, 600, "reg_customer")
def register_customer():
    data = request.get_json(silent=True) or {}
    full_name = (data.get("full_name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    mobile = (data.get("mobile") or "").strip()
    password = data.get("password") or ""
    confirm_password = data.get("confirm_password") or ""
    state = (data.get("state") or "").strip()
    city = (data.get("city") or "").strip()
    pincode = (data.get("pincode") or "").strip()
    accepted_terms = bool(data.get("accepted_terms"))

    if not all([full_name, email, mobile, password, state, city, pincode]):
        return jsonify({"error": "All required fields must be filled."}), 400
    if not accepted_terms:
        return jsonify({"error": "You must accept the Terms and Conditions."}), 400
    if not validate_email_format(email):
        return jsonify({"error": "Invalid email address format."}), 400
    if not validate_mobile_format(mobile):
        return jsonify({"error": "Invalid mobile number."}), 400
    if password != confirm_password:
        return jsonify({"error": "Passwords do not match."}), 400
    pwd_err = validate_password_strength(password)
    if pwd_err:
        return jsonify({"error": pwd_err}), 400

    existing = User.query.filter_by(email=email).first()
    if existing:
        if existing.is_email_verified:
            return jsonify({"error": "An account with this email already exists."}), 409
        # Allow re-triggering OTP for unverified account
        existing.password_hash = hash_password(password)
        existing.mobile = mobile
        if existing.customer_profile:
            existing.customer_profile.full_name = full_name
            existing.customer_profile.state = state
            existing.customer_profile.city = city
            existing.customer_profile.pincode = pincode
        db.session.commit()
    else:
        user = User(
            email=email,
            mobile=mobile,
            password_hash=hash_password(password),
            role=UserRole.CUSTOMER,
            is_email_verified=False,
            is_active=False,
        )
        db.session.add(user)
        db.session.flush()
        db.session.add(
            CustomerProfile(
                user_id=user.id,
                full_name=full_name,
                state=state,
                city=city,
                pincode=pincode,
            )
        )
        db.session.commit()

    otp_res = create_and_send_otp(email, purpose="REGISTER")
    if not otp_res["ok"]:
        status = 429 if otp_res.get("code") in ("OTP_COOLDOWN", "OTP_ABUSE_LIMIT") else 503
        return jsonify(otp_res), status

    return (
        jsonify(
            {
                "message": "Registration initiated. Please verify your email with the OTP.",
                "email": email,
                "otp_info": otp_res,
            }
        ),
        201,
    )


@auth_bp.post("/register/vendor")
@rate_limit(10, 600, "reg_vendor")
def register_vendor():
    data = request.get_json(silent=True) or {}
    business_name = (data.get("business_name") or "").strip()
    owner_name = (data.get("owner_name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    mobile = (data.get("mobile") or "").strip()
    password = data.get("password") or ""
    confirm_password = data.get("confirm_password") or ""
    business_category = (data.get("business_category") or "").strip()
    business_description = (data.get("business_description") or "").strip()
    business_address = (data.get("business_address") or "").strip()
    city = (data.get("city") or "").strip()
    state = (data.get("state") or "").strip()
    pincode = (data.get("pincode") or "").strip()
    service_locations = (data.get("service_locations") or "").strip()
    documents = data.get("documents") or []

    required = [
        business_name,
        owner_name,
        email,
        mobile,
        password,
        business_category,
        business_description,
        business_address,
        city,
        state,
        pincode,
        service_locations,
    ]
    if not all(required):
        return jsonify({"error": "All required vendor fields must be filled."}), 400
    if not validate_email_format(email):
        return jsonify({"error": "Invalid email address format."}), 400
    if not validate_mobile_format(mobile):
        return jsonify({"error": "Invalid mobile number."}), 400
    if password != confirm_password:
        return jsonify({"error": "Passwords do not match."}), 400
    pwd_err = validate_password_strength(password)
    if pwd_err:
        return jsonify({"error": pwd_err}), 400

    existing = User.query.filter_by(email=email).first()
    if existing:
        if existing.is_email_verified:
            return jsonify({"error": "An account with this email already exists."}), 409
        existing.password_hash = hash_password(password)
        existing.mobile = mobile
        if existing.vendor_profile:
            vp = existing.vendor_profile
            vp.business_name = business_name
            vp.owner_name = owner_name
            vp.business_category = business_category
            vp.business_description = business_description
            vp.business_address = business_address
            vp.city = city
            vp.state = state
            vp.pincode = pincode
            vp.service_locations = service_locations
            vp.documents_json = documents
        db.session.commit()
    else:
        user = User(
            email=email,
            mobile=mobile,
            password_hash=hash_password(password),
            role=UserRole.VENDOR,
            is_email_verified=False,
            is_active=False,
        )
        db.session.add(user)
        db.session.flush()
        db.session.add(
            VendorProfile(
                user_id=user.id,
                business_name=business_name,
                owner_name=owner_name,
                business_category=business_category,
                business_description=business_description,
                business_address=business_address,
                city=city,
                state=state,
                pincode=pincode,
                service_locations=service_locations,
                documents_json=documents,
                status=VendorStatus.EMAIL_VERIFICATION_PENDING,
            )
        )
        db.session.commit()

    otp_res = create_and_send_otp(email, purpose="REGISTER")
    if not otp_res["ok"]:
        status = 429 if otp_res.get("code") in ("OTP_COOLDOWN", "OTP_ABUSE_LIMIT") else 503
        return jsonify(otp_res), status

    return (
        jsonify(
            {
                "message": "Vendor registration initiated. Verify your email OTP to submit for admin approval.",
                "email": email,
                "otp_info": otp_res,
            }
        ),
        201,
    )


@auth_bp.post("/verify-otp")
@rate_limit(15, 300, "verify_otp")
def verify_otp():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    otp = (data.get("otp") or "").strip()
    purpose = (data.get("purpose") or "REGISTER").upper()

    if not email or not otp:
        return jsonify({"error": "Email and OTP are required."}), 400

    ok, err = verify_otp_code(email, otp, purpose=purpose)
    if not ok:
        return jsonify({"error": err}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"error": "Account not found."}), 404

    if purpose == "REGISTER":
        user.is_email_verified = True
        user.is_active = True
        if user.role == UserRole.VENDOR and user.vendor_profile:
            if user.vendor_profile.status == VendorStatus.EMAIL_VERIFICATION_PENDING:
                user.vendor_profile.status = VendorStatus.PENDING_APPROVAL
        notify_user(
            user.id,
            "Welcome to Event Ease!",
            "Your email has been verified successfully."
            + (
                " Your vendor application is now pending admin approval."
                if user.role == UserRole.VENDOR
                else ""
            ),
            "ACCOUNT",
            send_email_copy=True,
        )
        db.session.commit()

    return jsonify(
        {
            "message": "Email verified successfully.",
            "role": user.role,
            "vendor_status": user.vendor_profile.status if user.vendor_profile else None,
        }
    ), 200


@auth_bp.post("/resend-otp")
@rate_limit(10, 600, "resend_otp")
def resend_otp():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    purpose = (data.get("purpose") or "REGISTER").upper()
    if not email:
        return jsonify({"error": "Email is required."}), 400
    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"error": "No account found with this email."}), 404
    if purpose == "REGISTER" and user.is_email_verified:
        return jsonify({"error": "Email is already verified."}), 400

    res = create_and_send_otp(email, purpose=purpose)
    if not res["ok"]:
        status = 429 if res.get("code") in ("OTP_COOLDOWN", "OTP_ABUSE_LIMIT") else 503
        return jsonify(res), status
    return jsonify(res), 200


@auth_bp.post("/login")
@rate_limit(15, 300, "login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    remember_me = bool(data.get("remember_me", False))

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not verify_password(user.password_hash, password):
        return jsonify({"error": "Invalid email or password."}), 401

    if not user.is_email_verified:
        return (
            jsonify(
                {
                    "error": "Email is not verified. Please verify your email with the OTP.",
                    "code": "EMAIL_NOT_VERIFIED",
                    "email": user.email,
                }
            ),
            403,
        )
    if user.is_suspended or not user.is_active:
        return (
            jsonify(
                {
                    "error": "Your account is suspended or inactive. Contact support.",
                    "code": "ACCOUNT_SUSPENDED",
                }
            ),
            403,
        )

    user.last_login_at = datetime.now(timezone.utc)
    db.session.commit()

    access_expires = timedelta(days=7) if remember_me else timedelta(hours=2)
    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role},
        expires_delta=access_expires,
    )
    refresh_token = create_refresh_token(
        identity=str(user.id),
        additional_claims={"role": user.role},
    )

    profile = None
    if user.role == UserRole.CUSTOMER and user.customer_profile:
        profile = user.customer_profile.to_dict()
    elif user.role == UserRole.VENDOR and user.vendor_profile:
        profile = user.vendor_profile.to_dict(include_private=True)

    return jsonify(
        {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user": user.to_dict(),
            "profile": profile,
        }
    ), 200


@auth_bp.post("/refresh")
@jwt_required(refresh=True)
def refresh():
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if not user or not user.is_active or user.is_suspended:
        return jsonify({"error": "Account disabled."}), 403
    access_token = create_access_token(
        identity=str(user.id), additional_claims={"role": user.role}
    )
    return jsonify({"access_token": access_token}), 200


@auth_bp.get("/me")
@jwt_required()
def me():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found."}), 404
    profile = None
    if user.role == UserRole.CUSTOMER and user.customer_profile:
        profile = user.customer_profile.to_dict()
    elif user.role == UserRole.VENDOR and user.vendor_profile:
        profile = user.vendor_profile.to_dict(include_private=True)
    return jsonify({"user": user.to_dict(), "profile": profile}), 200


@auth_bp.patch("/language")
@jwt_required()
def update_language():
    user = User.query.get(int(get_jwt_identity()))
    data = request.get_json(silent=True) or {}
    lang = (data.get("language") or "en").lower()
    if lang not in ("en", "te", "ta", "hi"):
        return jsonify({"error": "Unsupported language."}), 400
    user.preferred_language = lang
    db.session.commit()
    return jsonify({"preferred_language": lang}), 200


@auth_bp.post("/change-password")
@jwt_required()
def change_password():
    user = User.query.get(int(get_jwt_identity()))
    data = request.get_json(silent=True) or {}
    current_password = data.get("current_password") or ""
    new_password = data.get("new_password") or ""
    confirm_password = data.get("confirm_password") or ""

    if not verify_password(user.password_hash, current_password):
        return jsonify({"error": "Current password is incorrect."}), 400
    if new_password != confirm_password:
        return jsonify({"error": "New passwords do not match."}), 400
    err = validate_password_strength(new_password)
    if err:
        return jsonify({"error": err}), 400

    user.password_hash = hash_password(new_password)
    db.session.commit()
    return jsonify({"message": "Password updated successfully."}), 200


@auth_bp.post("/forgot-password")
@rate_limit(5, 600, "forgot_password")
def forgot_password():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    if not email:
        return jsonify({"error": "Email is required."}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        # Generic response to prevent email enumeration
        return jsonify({"message": "If an account exists for that email, a reset link or OTP has been prepared."}), 200

    raw_token = generate_reset_token()
    record = PasswordResetToken(
        user_id=user.id,
        token_hash=hash_secret_token(raw_token),
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=30),
    )
    db.session.add(record)
    db.session.commit()

    if is_smtp_configured():
        send_email(
            user.email,
            "Event Ease - Password Reset",
            f"Use this password reset token within 30 minutes:\n\n{raw_token}",
        )
        return jsonify({"message": "Password reset instructions sent to your email."}), 200

    from flask import current_app
    if current_app.config.get("DEV_OTP_MODE"):
        return jsonify(
            {
                "message": "SMTP is not configured. Development-Only Reset Token generated (no email was sent).",
                "dev_reset_token": raw_token,
                "delivery": "DEV_OTP_MODE",
            }
        ), 200

    return jsonify({"error": "Email service is not configured for password reset."}), 503


@auth_bp.post("/reset-password")
def reset_password():
    data = request.get_json(silent=True) or {}
    token = (data.get("token") or "").strip()
    new_password = data.get("new_password") or ""
    confirm_password = data.get("confirm_password") or ""

    if not token or not new_password:
        return jsonify({"error": "Reset token and new password are required."}), 400
    if new_password != confirm_password:
        return jsonify({"error": "Passwords do not match."}), 400
    err = validate_password_strength(new_password)
    if err:
        return jsonify({"error": err}), 400

    token_hash = hash_secret_token(token)
    record = PasswordResetToken.query.filter_by(token_hash=token_hash, is_used=False).first()
    if not record:
        return jsonify({"error": "Invalid or already used reset token."}), 400

    expires_at = record.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if datetime.now(timezone.utc) > expires_at:
        record.is_used = True
        db.session.commit()
        return jsonify({"error": "Reset token has expired."}), 400

    user = User.query.get(record.user_id)
    user.password_hash = hash_password(new_password)
    record.is_used = True
    db.session.commit()
    return jsonify({"message": "Password reset successful. You can now log in."}), 200


@auth_bp.post("/upload")
@jwt_required()
def upload_file():
    if "file" not in request.files:
        return jsonify({"error": "No file part in request."}), 400
    file = request.files["file"]
    subfolder = (request.form.get("folder") or "general").strip()
    if subfolder not in ("general", "services", "products", "documents", "tickets"):
        subfolder = "general"
    url, err = save_uploaded_file(file, subfolder=subfolder, allow_pdf=(subfolder == "documents"))
    if err:
        return jsonify({"error": err}), 400
    return jsonify({"url": url}), 201
