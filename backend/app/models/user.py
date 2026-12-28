from app.extensions import db
from app.models.mixins import TimestampMixin, utc_now


class UserRole:
    CUSTOMER = "CUSTOMER"
    VENDOR = "VENDOR"
    ADMIN = "ADMIN"
    ALL = {CUSTOMER, VENDOR, ADMIN}


class VendorStatus:
    EMAIL_VERIFICATION_PENDING = "EMAIL_VERIFICATION_PENDING"
    PENDING_APPROVAL = "PENDING_APPROVAL"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    SUSPENDED = "SUSPENDED"
    ALL = {
        EMAIL_VERIFICATION_PENDING,
        PENDING_APPROVAL,
        APPROVED,
        REJECTED,
        SUSPENDED,
    }


class User(TimestampMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    mobile = db.Column(db.String(20), nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, index=True)
    is_email_verified = db.Column(db.Boolean, default=False, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_suspended = db.Column(db.Boolean, default=False, nullable=False)
    preferred_language = db.Column(db.String(10), default="en", nullable=False)
    last_login_at = db.Column(db.DateTime(timezone=True), nullable=True)

    customer_profile = db.relationship(
        "CustomerProfile", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    vendor_profile = db.relationship(
        "VendorProfile", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    addresses = db.relationship(
        "Address", back_populates="user", cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "mobile": self.mobile,
            "role": self.role,
            "is_email_verified": self.is_email_verified,
            "is_active": self.is_active,
            "is_suspended": self.is_suspended,
            "preferred_language": self.preferred_language,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class CustomerProfile(TimestampMixin, db.Model):
    __tablename__ = "customer_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    full_name = db.Column(db.String(150), nullable=False)
    state = db.Column(db.String(100), nullable=False)
    city = db.Column(db.String(100), nullable=False, index=True)
    pincode = db.Column(db.String(12), nullable=False, index=True)
    avatar_url = db.Column(db.String(500), nullable=True)

    user = db.relationship("User", back_populates="customer_profile")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "full_name": self.full_name,
            "state": self.state,
            "city": self.city,
            "pincode": self.pincode,
            "avatar_url": self.avatar_url,
        }


class VendorProfile(TimestampMixin, db.Model):
    __tablename__ = "vendor_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    business_name = db.Column(db.String(200), nullable=False, index=True)
    owner_name = db.Column(db.String(150), nullable=False)
    business_category = db.Column(db.String(120), nullable=False, index=True)
    business_description = db.Column(db.Text, nullable=False)
    business_address = db.Column(db.String(500), nullable=False)
    city = db.Column(db.String(100), nullable=False, index=True)
    state = db.Column(db.String(100), nullable=False)
    pincode = db.Column(db.String(12), nullable=False, index=True)
    service_locations = db.Column(db.Text, nullable=False)
    documents_json = db.Column(db.JSON, default=list, nullable=False)
    status = db.Column(
        db.String(40), default=VendorStatus.EMAIL_VERIFICATION_PENDING, nullable=False, index=True
    )
    rejection_reason = db.Column(db.Text, nullable=True)
    instant_booking_enabled = db.Column(db.Boolean, default=False, nullable=False)
    avg_rating = db.Column(db.Float, default=0.0, nullable=False)
    total_reviews = db.Column(db.Integer, default=0, nullable=False)
    logo_url = db.Column(db.String(500), nullable=True)

    user = db.relationship("User", back_populates="vendor_profile")
    services = db.relationship(
        "Service", back_populates="vendor", cascade="all, delete-orphan"
    )
    rental_products = db.relationship(
        "RentalProduct", back_populates="vendor", cascade="all, delete-orphan"
    )
    availabilities = db.relationship(
        "Availability", back_populates="vendor", cascade="all, delete-orphan"
    )

    @property
    def is_verified(self):
        return self.status == VendorStatus.APPROVED

    def to_dict(self, include_private=False):
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "business_name": self.business_name,
            "owner_name": self.owner_name,
            "business_category": self.business_category,
            "business_description": self.business_description,
            "city": self.city,
            "state": self.state,
            "pincode": self.pincode,
            "service_locations": self.service_locations,
            "status": self.status,
            "is_verified": self.is_verified,
            "instant_booking_enabled": self.instant_booking_enabled,
            "avg_rating": round(self.avg_rating, 2),
            "total_reviews": self.total_reviews,
            "logo_url": self.logo_url,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_private:
            data["business_address"] = self.business_address
            data["documents"] = self.documents_json or []
            data["rejection_reason"] = self.rejection_reason
        return data


class Address(TimestampMixin, db.Model):
    __tablename__ = "addresses"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    label = db.Column(db.String(60), nullable=False, default="Home")
    recipient_name = db.Column(db.String(150), nullable=False)
    mobile = db.Column(db.String(20), nullable=False)
    address_line = db.Column(db.String(500), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    state = db.Column(db.String(100), nullable=False)
    pincode = db.Column(db.String(12), nullable=False)
    is_default = db.Column(db.Boolean, default=False, nullable=False)

    user = db.relationship("User", back_populates="addresses")

    def to_dict(self):
        return {
            "id": self.id,
            "label": self.label,
            "recipient_name": self.recipient_name,
            "mobile": self.mobile,
            "address_line": self.address_line,
            "city": self.city,
            "state": self.state,
            "pincode": self.pincode,
            "is_default": self.is_default,
        }


class OTPRecord(TimestampMixin, db.Model):
    __tablename__ = "otp_records"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), nullable=False, index=True)
    purpose = db.Column(db.String(40), nullable=False, default="REGISTER")
    otp_hash = db.Column(db.String(128), nullable=False)
    expires_at = db.Column(db.DateTime(timezone=True), nullable=False)
    attempts = db.Column(db.Integer, default=0, nullable=False)
    max_attempts = db.Column(db.Integer, default=5, nullable=False)
    resend_count = db.Column(db.Integer, default=0, nullable=False)
    last_sent_at = db.Column(db.DateTime(timezone=True), default=utc_now, nullable=False)
    is_used = db.Column(db.Boolean, default=False, nullable=False)


class PasswordResetToken(TimestampMixin, db.Model):
    __tablename__ = "password_reset_tokens"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    token_hash = db.Column(db.String(128), nullable=False, unique=True)
    expires_at = db.Column(db.DateTime(timezone=True), nullable=False)
    is_used = db.Column(db.Boolean, default=False, nullable=False)
