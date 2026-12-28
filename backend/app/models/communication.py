from app.extensions import db
from app.models.mixins import TimestampMixin


class Conversation(TimestampMixin, db.Model):
    __tablename__ = "conversations"

    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    vendor_user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    booking_id = db.Column(
        db.Integer, db.ForeignKey("bookings.id", ondelete="SET NULL"), nullable=True, index=True
    )
    subject = db.Column(db.String(200), nullable=False, default="Booking Inquiry")

    customer = db.relationship("User", foreign_keys=[customer_id])
    vendor_user = db.relationship("User", foreign_keys=[vendor_user_id])
    messages = db.relationship(
        "Message",
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="Message.created_at.asc()",
    )

    def to_dict(self):
        last_msg = self.messages[-1] if self.messages else None
        vendor_name = (
            self.vendor_user.vendor_profile.business_name
            if self.vendor_user and self.vendor_user.vendor_profile
            else (self.vendor_user.email if self.vendor_user else "Vendor")
        )
        customer_name = (
            self.customer.customer_profile.full_name
            if self.customer and self.customer.customer_profile
            else (self.customer.email if self.customer else "Customer")
        )
        return {
            "id": self.id,
            "customer_id": self.customer_id,
            "customer_name": customer_name,
            "vendor_user_id": self.vendor_user_id,
            "vendor_name": vendor_name,
            "booking_id": self.booking_id,
            "subject": self.subject,
            "last_message": last_msg.content if last_msg else None,
            "last_message_at": last_msg.created_at.isoformat() if last_msg else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Message(TimestampMixin, db.Model):
    __tablename__ = "messages"

    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(
        db.Integer, db.ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    sender_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    content = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False, nullable=False)

    conversation = db.relationship("Conversation", back_populates="messages")
    sender = db.relationship("User")

    def to_dict(self):
        return {
            "id": self.id,
            "conversation_id": self.conversation_id,
            "sender_id": self.sender_id,
            "sender_role": self.sender.role if self.sender else None,
            "content": self.content,
            "is_read": self.is_read,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Notification(TimestampMixin, db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    notification_type = db.Column(db.String(50), nullable=False, default="INFO")
    link = db.Column(db.String(300), nullable=True)
    is_read = db.Column(db.Boolean, default=False, nullable=False, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "message": self.message,
            "notification_type": self.notification_type,
            "link": self.link,
            "is_read": self.is_read,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
