import uuid
from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from sqlalchemy import or_

from app.extensions import db
from app.models import (
    Conversation,
    Message,
    SupportReply,
    SupportTicket,
    TicketStatus,
    User,
    UserRole,
    VendorProfile,
)
from app.services.notification_service import notify_user

comm_bp = Blueprint("communication", __name__, url_prefix="/api")


# --- Messaging (Customer <-> Vendor) ---
@comm_bp.route("/messages/conversations", methods=["GET", "POST"])
@jwt_required()
def conversations():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)

    if request.method == "GET":
        rows = (
            Conversation.query.filter(
                or_(
                    Conversation.customer_id == user_id,
                    Conversation.vendor_user_id == user_id,
                )
            )
            .order_by(Conversation.updated_at.desc())
            .all()
        )
        return jsonify({"conversations": [c.to_dict() for c in rows]})

    data = request.get_json(silent=True) or {}
    if user.role != UserRole.CUSTOMER:
        return jsonify({"error": "Only customers can initiate a new vendor inquiry."}), 403

    vendor_id = data.get("vendor_id")
    vendor = VendorProfile.query.get_or_404(vendor_id)
    booking_id = data.get("booking_id")
    subject = (data.get("subject") or "Booking Inquiry").strip()

    conv = Conversation.query.filter_by(
        customer_id=user_id, vendor_user_id=vendor.user_id, booking_id=booking_id
    ).first()
    if not conv:
        conv = Conversation(
            customer_id=user_id,
            vendor_user_id=vendor.user_id,
            booking_id=booking_id,
            subject=subject,
        )
        db.session.add(conv)
        db.session.flush()

    initial_msg = (data.get("message") or "").strip()
    if initial_msg:
        db.session.add(
            Message(conversation_id=conv.id, sender_id=user_id, content=initial_msg)
        )
        notify_user(
            vendor.user_id,
            "New Customer Message",
            f"New message regarding: {subject}",
            "MESSAGE",
            "/vendor/messages",
        )
    db.session.commit()
    return jsonify({"conversation": conv.to_dict()}), 201


@comm_bp.route("/messages/conversations/<int:conv_id>", methods=["GET", "POST"])
@jwt_required()
def conversation_messages(conv_id):
    user_id = int(get_jwt_identity())
    conv = Conversation.query.get_or_404(conv_id)
    if user_id not in (conv.customer_id, conv.vendor_user_id):
        return jsonify({"error": "Access denied to this conversation."}), 403

    if request.method == "GET":
        # Mark incoming messages as read
        for m in conv.messages:
            if m.sender_id != user_id and not m.is_read:
                m.is_read = True
        db.session.commit()
        return jsonify(
            {
                "conversation": conv.to_dict(),
                "messages": [m.to_dict() for m in conv.messages],
            }
        )

    data = request.get_json(silent=True) or {}
    content = (data.get("content") or "").strip()
    if not content:
        return jsonify({"error": "Message content cannot be empty."}), 400

    msg = Message(conversation_id=conv.id, sender_id=user_id, content=content)
    db.session.add(msg)

    recipient_id = conv.vendor_user_id if user_id == conv.customer_id else conv.customer_id
    recipient = User.query.get(recipient_id)
    link = "/vendor/messages" if recipient and recipient.role == UserRole.VENDOR else "/customer/messages"
    notify_user(recipient_id, "New Message", content[:120], "MESSAGE", link)
    db.session.commit()
    return jsonify({"message": msg.to_dict()}), 201


# --- Support Tickets ---
@comm_bp.route("/support/tickets", methods=["GET", "POST"])
@jwt_required()
def support_tickets():
    user_id = int(get_jwt_identity())
    if request.method == "GET":
        rows = (
            SupportTicket.query.filter_by(user_id=user_id)
            .order_by(SupportTicket.created_at.desc())
            .all()
        )
        return jsonify({"tickets": [t.to_dict() for t in rows]})

    data = request.get_json(silent=True) or {}
    category = (data.get("category") or "General").strip()
    subject = (data.get("subject") or "").strip()
    description = (data.get("description") or "").strip()
    if not subject or not description:
        return jsonify({"error": "Subject and description are required."}), 400

    ticket = SupportTicket(
        ticket_code=f"TKT-{uuid.uuid4().hex[:8].upper()}",
        user_id=user_id,
        category=category,
        subject=subject,
        description=description,
        attachment_url=data.get("attachment_url"),
        status=TicketStatus.OPEN,
    )
    db.session.add(ticket)
    db.session.commit()
    return jsonify({"ticket": ticket.to_dict()}), 201


@comm_bp.route("/support/tickets/<int:ticket_id>", methods=["GET", "POST"])
@jwt_required()
def support_ticket_detail(ticket_id):
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    ticket = SupportTicket.query.get_or_404(ticket_id)
    if ticket.user_id != user_id and user.role != UserRole.ADMIN:
        return jsonify({"error": "Access denied to this support ticket."}), 403

    if request.method == "GET":
        return jsonify({"ticket": ticket.to_dict()})

    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"error": "Reply message is required."}), 400

    reply = SupportReply(ticket_id=ticket.id, user_id=user_id, message=message)
    db.session.add(reply)
    if user.role == UserRole.ADMIN and ticket.status == TicketStatus.OPEN:
        ticket.status = TicketStatus.IN_PROGRESS
    db.session.commit()
    return jsonify({"reply": reply.to_dict(), "ticket": ticket.to_dict()}), 201
