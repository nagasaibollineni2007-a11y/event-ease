from app.extensions import db
from app.models.mixins import TimestampMixin


class BookingStatus:
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"
    CONFIRMED = "CONFIRMED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"

    ALL = {
        PENDING,
        ACCEPTED,
        REJECTED,
        EXPIRED,
        CONFIRMED,
        IN_PROGRESS,
        COMPLETED,
        CANCELLED,
    }

    VALID_TRANSITIONS = {
        PENDING: {ACCEPTED, REJECTED, EXPIRED, CANCELLED, CONFIRMED},
        ACCEPTED: {CONFIRMED, CANCELLED, EXPIRED},
        CONFIRMED: {IN_PROGRESS, COMPLETED, CANCELLED},
        IN_PROGRESS: {COMPLETED, CANCELLED},
        REJECTED: set(),
        EXPIRED: set(),
        COMPLETED: set(),
        CANCELLED: set(),
    }


class Booking(TimestampMixin, db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    booking_code = db.Column(db.String(40), unique=True, nullable=False, index=True)
    customer_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    vendor_id = db.Column(
        db.Integer, db.ForeignKey("vendor_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    event_id = db.Column(
        db.Integer, db.ForeignKey("events.id", ondelete="SET NULL"), nullable=True, index=True
    )
    booking_type = db.Column(db.String(20), nullable=False, default="SERVICE")
    event_type = db.Column(db.String(80), nullable=False)
    event_date = db.Column(db.Date, nullable=False, index=True)
    rental_start_date = db.Column(db.Date, nullable=True)
    rental_end_date = db.Column(db.Date, nullable=True)
    event_location = db.Column(db.String(400), nullable=False)
    guest_count = db.Column(db.Integer, default=50, nullable=False)
    special_instructions = db.Column(db.Text, nullable=True)
    booking_method = db.Column(db.String(20), nullable=False, default="REQUEST")
    status = db.Column(
        db.String(30), nullable=False, default=BookingStatus.PENDING, index=True
    )
    subtotal = db.Column(db.Float, default=0.0, nullable=False)
    delivery_charge = db.Column(db.Float, default=0.0, nullable=False)
    security_deposit = db.Column(db.Float, default=0.0, nullable=False)
    total_amount = db.Column(db.Float, default=0.0, nullable=False)
    paid_amount = db.Column(db.Float, default=0.0, nullable=False)
    expires_at = db.Column(db.DateTime(timezone=True), nullable=True)
    cancellation_reason = db.Column(db.Text, nullable=True)

    customer = db.relationship("User", foreign_keys=[customer_id])
    vendor = db.relationship("VendorProfile", foreign_keys=[vendor_id])
    event = db.relationship("Event", back_populates="bookings")
    items = db.relationship(
        "BookingItem", back_populates="booking", cascade="all, delete-orphan"
    )
    history = db.relationship(
        "BookingStatusHistory",
        back_populates="booking",
        cascade="all, delete-orphan",
        order_by="BookingStatusHistory.created_at.asc()",
    )
    payments = db.relationship("Payment", back_populates="booking")

    def to_dict(self, include_history=False):
        data = {
            "id": self.id,
            "booking_code": self.booking_code,
            "customer_id": self.customer_id,
            "customer_name": (
                self.customer.customer_profile.full_name
                if self.customer and self.customer.customer_profile
                else (self.customer.email if self.customer else None)
            ),
            "vendor_id": self.vendor_id,
            "vendor_name": self.vendor.business_name if self.vendor else None,
            "event_id": self.event_id,
            "booking_type": self.booking_type,
            "event_type": self.event_type,
            "event_date": self.event_date.isoformat() if self.event_date else None,
            "rental_start_date": (
                self.rental_start_date.isoformat() if self.rental_start_date else None
            ),
            "rental_end_date": (
                self.rental_end_date.isoformat() if self.rental_end_date else None
            ),
            "event_location": self.event_location,
            "guest_count": self.guest_count,
            "special_instructions": self.special_instructions,
            "booking_method": self.booking_method,
            "status": self.status,
            "subtotal": round(self.subtotal, 2),
            "delivery_charge": round(self.delivery_charge, 2),
            "security_deposit": round(self.security_deposit, 2),
            "total_amount": round(self.total_amount, 2),
            "paid_amount": round(self.paid_amount, 2),
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "cancellation_reason": self.cancellation_reason,
            "items": [item.to_dict() for item in self.items],
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_history:
            data["history"] = [h.to_dict() for h in self.history]
        return data


class BookingItem(TimestampMixin, db.Model):
    __tablename__ = "booking_items"

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(
        db.Integer, db.ForeignKey("bookings.id", ondelete="CASCADE"), nullable=False, index=True
    )
    item_type = db.Column(db.String(20), nullable=False)  # SERVICE, RENTAL, PURCHASE
    service_id = db.Column(
        db.Integer, db.ForeignKey("services.id", ondelete="SET NULL"), nullable=True
    )
    package_id = db.Column(
        db.Integer, db.ForeignKey("service_packages.id", ondelete="SET NULL"), nullable=True
    )
    product_id = db.Column(
        db.Integer, db.ForeignKey("rental_products.id", ondelete="SET NULL"), nullable=True
    )
    title = db.Column(db.String(255), nullable=False)
    quantity = db.Column(db.Integer, default=1, nullable=False)
    rental_days = db.Column(db.Integer, default=1, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    security_deposit = db.Column(db.Float, default=0.0, nullable=False)
    delivery_charge = db.Column(db.Float, default=0.0, nullable=False)
    total_price = db.Column(db.Float, nullable=False)

    booking = db.relationship("Booking", back_populates="items")

    def to_dict(self):
        return {
            "id": self.id,
            "item_type": self.item_type,
            "service_id": self.service_id,
            "package_id": self.package_id,
            "product_id": self.product_id,
            "title": self.title,
            "quantity": self.quantity,
            "rental_days": self.rental_days,
            "unit_price": round(self.unit_price, 2),
            "security_deposit": round(self.security_deposit, 2),
            "delivery_charge": round(self.delivery_charge, 2),
            "total_price": round(self.total_price, 2),
        }


class BookingStatusHistory(TimestampMixin, db.Model):
    __tablename__ = "booking_status_history"

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(
        db.Integer, db.ForeignKey("bookings.id", ondelete="CASCADE"), nullable=False, index=True
    )
    from_status = db.Column(db.String(30), nullable=True)
    to_status = db.Column(db.String(30), nullable=False)
    changed_by_user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    note = db.Column(db.Text, nullable=True)

    booking = db.relationship("Booking", back_populates="history")

    def to_dict(self):
        return {
            "id": self.id,
            "from_status": self.from_status,
            "to_status": self.to_status,
            "changed_by_user_id": self.changed_by_user_id,
            "note": self.note,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Cart(TimestampMixin, db.Model):
    __tablename__ = "carts"

    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )

    items = db.relationship(
        "CartItem", back_populates="cart", cascade="all, delete-orphan"
    )


class CartItem(TimestampMixin, db.Model):
    __tablename__ = "cart_items"

    id = db.Column(db.Integer, primary_key=True)
    cart_id = db.Column(
        db.Integer, db.ForeignKey("carts.id", ondelete="CASCADE"), nullable=False, index=True
    )
    item_type = db.Column(db.String(20), nullable=False)  # SERVICE, RENTAL, PURCHASE
    service_id = db.Column(
        db.Integer, db.ForeignKey("services.id", ondelete="CASCADE"), nullable=True
    )
    package_id = db.Column(
        db.Integer, db.ForeignKey("service_packages.id", ondelete="SET NULL"), nullable=True
    )
    product_id = db.Column(
        db.Integer, db.ForeignKey("rental_products.id", ondelete="CASCADE"), nullable=True
    )
    quantity = db.Column(db.Integer, default=1, nullable=False)
    rental_start_date = db.Column(db.Date, nullable=True)
    rental_end_date = db.Column(db.Date, nullable=True)

    cart = db.relationship("Cart", back_populates="items")
    service = db.relationship("Service")
    package = db.relationship("ServicePackage")
    product = db.relationship("RentalProduct")


class Wishlist(TimestampMixin, db.Model):
    __tablename__ = "wishlists"

    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )

    items = db.relationship(
        "WishlistItem", back_populates="wishlist", cascade="all, delete-orphan"
    )


class WishlistItem(TimestampMixin, db.Model):
    __tablename__ = "wishlist_items"

    id = db.Column(db.Integer, primary_key=True)
    wishlist_id = db.Column(
        db.Integer, db.ForeignKey("wishlists.id", ondelete="CASCADE"), nullable=False, index=True
    )
    item_type = db.Column(db.String(20), nullable=False)  # SERVICE, PRODUCT
    service_id = db.Column(
        db.Integer, db.ForeignKey("services.id", ondelete="CASCADE"), nullable=True
    )
    product_id = db.Column(
        db.Integer, db.ForeignKey("rental_products.id", ondelete="CASCADE"), nullable=True
    )

    wishlist = db.relationship("Wishlist", back_populates="items")
    service = db.relationship("Service")
    product = db.relationship("RentalProduct")
