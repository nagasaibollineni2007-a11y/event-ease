from app.extensions import db
from app.models.mixins import TimestampMixin


class PaymentStatus:
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    SUCCESSFUL = "SUCCESSFUL"
    FAILED = "FAILED"
    REFUNDED = "REFUNDED"
    PARTIALLY_REFUNDED = "PARTIALLY_REFUNDED"


class PaymentType:
    ADVANCE = "ADVANCE"
    BALANCE = "BALANCE"
    FULL = "FULL"
    DEPOSIT = "DEPOSIT"


class Payment(TimestampMixin, db.Model):
    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(
        db.Integer, db.ForeignKey("bookings.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    payment_type = db.Column(db.String(30), nullable=False, default=PaymentType.FULL)
    amount = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(10), nullable=False, default="INR")
    status = db.Column(
        db.String(30), nullable=False, default=PaymentStatus.PENDING, index=True
    )
    provider = db.Column(db.String(40), nullable=False, default="RAZORPAY")
    provider_order_id = db.Column(db.String(120), nullable=True, index=True)
    provider_payment_id = db.Column(db.String(120), nullable=True)
    transaction_id = db.Column(db.String(80), unique=True, nullable=False, index=True)

    booking = db.relationship("Booking", back_populates="payments")
    transactions = db.relationship(
        "Transaction", back_populates="payment", cascade="all, delete-orphan"
    )
    refunds = db.relationship(
        "Refund", back_populates="payment", cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "booking_id": self.booking_id,
            "booking_code": self.booking.booking_code if self.booking else None,
            "user_id": self.user_id,
            "payment_type": self.payment_type,
            "amount": round(self.amount, 2),
            "currency": self.currency,
            "status": self.status,
            "provider": self.provider,
            "provider_order_id": self.provider_order_id,
            "provider_payment_id": self.provider_payment_id,
            "transaction_id": self.transaction_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Transaction(TimestampMixin, db.Model):
    __tablename__ = "transactions"

    id = db.Column(db.Integer, primary_key=True)
    payment_id = db.Column(
        db.Integer, db.ForeignKey("payments.id", ondelete="CASCADE"), nullable=False, index=True
    )
    gateway_event = db.Column(db.String(80), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(30), nullable=False)
    raw_payload = db.Column(db.JSON, nullable=True)

    payment = db.relationship("Payment", back_populates="transactions")


class Refund(TimestampMixin, db.Model):
    __tablename__ = "refunds"

    id = db.Column(db.Integer, primary_key=True)
    payment_id = db.Column(
        db.Integer, db.ForeignKey("payments.id", ondelete="CASCADE"), nullable=False, index=True
    )
    amount = db.Column(db.Float, nullable=False)
    reason = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(30), nullable=False, default="PENDING")
    provider_refund_id = db.Column(db.String(120), nullable=True)

    payment = db.relationship("Payment", back_populates="refunds")

    def to_dict(self):
        return {
            "id": self.id,
            "payment_id": self.payment_id,
            "amount": round(self.amount, 2),
            "reason": self.reason,
            "status": self.status,
            "provider_refund_id": self.provider_refund_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
