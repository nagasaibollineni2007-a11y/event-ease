from app.extensions import db
from app.models.mixins import TimestampMixin


class Review(TimestampMixin, db.Model):
    __tablename__ = "reviews"
    __table_args__ = (
        db.UniqueConstraint("booking_id", "customer_id", name="uq_review_booking_customer"),
    )

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(
        db.Integer, db.ForeignKey("bookings.id", ondelete="CASCADE"), nullable=False, index=True
    )
    customer_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    vendor_id = db.Column(
        db.Integer, db.ForeignKey("vendor_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    service_id = db.Column(
        db.Integer, db.ForeignKey("services.id", ondelete="SET NULL"), nullable=True, index=True
    )
    product_id = db.Column(
        db.Integer, db.ForeignKey("rental_products.id", ondelete="SET NULL"), nullable=True, index=True
    )
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text, nullable=False)
    vendor_reply = db.Column(db.Text, nullable=True)
    is_reported = db.Column(db.Boolean, default=False, nullable=False)
    report_reason = db.Column(db.Text, nullable=True)
    is_hidden = db.Column(db.Boolean, default=False, nullable=False)

    customer = db.relationship("User", foreign_keys=[customer_id])
    vendor = db.relationship("VendorProfile", foreign_keys=[vendor_id])

    def to_dict(self):
        return {
            "id": self.id,
            "booking_id": self.booking_id,
            "customer_id": self.customer_id,
            "customer_name": (
                self.customer.customer_profile.full_name
                if self.customer and self.customer.customer_profile
                else "Customer"
            ),
            "vendor_id": self.vendor_id,
            "vendor_name": self.vendor.business_name if self.vendor else None,
            "service_id": self.service_id,
            "product_id": self.product_id,
            "rating": self.rating,
            "comment": self.comment,
            "vendor_reply": self.vendor_reply,
            "is_reported": self.is_reported,
            "report_reason": self.report_reason,
            "is_hidden": self.is_hidden,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class TicketStatus:
    OPEN = "OPEN"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"
    ALL = {OPEN, IN_PROGRESS, RESOLVED, CLOSED}


class SupportTicket(TimestampMixin, db.Model):
    __tablename__ = "support_tickets"

    id = db.Column(db.Integer, primary_key=True)
    ticket_code = db.Column(db.String(40), unique=True, nullable=False, index=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    category = db.Column(db.String(80), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    attachment_url = db.Column(db.String(500), nullable=True)
    status = db.Column(
        db.String(30), default=TicketStatus.OPEN, nullable=False, index=True
    )
    assigned_admin_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    user = db.relationship("User", foreign_keys=[user_id])
    replies = db.relationship(
        "SupportReply",
        back_populates="ticket",
        cascade="all, delete-orphan",
        order_by="SupportReply.created_at.asc()",
    )

    def to_dict(self):
        return {
            "id": self.id,
            "ticket_code": self.ticket_code,
            "user_id": self.user_id,
            "user_email": self.user.email if self.user else None,
            "user_role": self.user.role if self.user else None,
            "category": self.category,
            "subject": self.subject,
            "description": self.description,
            "attachment_url": self.attachment_url,
            "status": self.status,
            "assigned_admin_id": self.assigned_admin_id,
            "replies": [r.to_dict() for r in self.replies],
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class SupportReply(TimestampMixin, db.Model):
    __tablename__ = "support_replies"

    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(
        db.Integer, db.ForeignKey("support_tickets.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    message = db.Column(db.Text, nullable=False)

    ticket = db.relationship("SupportTicket", back_populates="replies")
    user = db.relationship("User")

    def to_dict(self):
        return {
            "id": self.id,
            "ticket_id": self.ticket_id,
            "user_id": self.user_id,
            "user_role": self.user.role if self.user else None,
            "message": self.message,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class AdminActivityLog(TimestampMixin, db.Model):
    __tablename__ = "admin_activity_logs"

    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    action = db.Column(db.String(100), nullable=False, index=True)
    target_type = db.Column(db.String(60), nullable=False)
    target_id = db.Column(db.Integer, nullable=True)
    details_json = db.Column(db.JSON, nullable=True)
    ip_address = db.Column(db.String(60), nullable=True)

    admin = db.relationship("User", foreign_keys=[admin_id])

    def to_dict(self):
        return {
            "id": self.id,
            "admin_id": self.admin_id,
            "admin_email": self.admin.email if self.admin else None,
            "action": self.action,
            "target_type": self.target_type,
            "target_id": self.target_id,
            "details": self.details_json,
            "ip_address": self.ip_address,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
