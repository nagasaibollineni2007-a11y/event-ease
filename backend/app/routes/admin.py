from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity

from app.extensions import db
from app.models import (
    AdminActivityLog,
    Booking,
    BookingStatus,
    Payment,
    PaymentStatus,
    RentalCategory,
    RentalProduct,
    Review,
    Service,
    ServiceCategory,
    SupportReply,
    SupportTicket,
    TicketStatus,
    User,
    UserRole,
    VendorProfile,
    VendorStatus,
)
from app.services.notification_service import notify_user
from app.utils.security import role_required

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


def _log_admin(action: str, target_type: str, target_id=None, details=None):
    admin_id = int(get_jwt_identity())
    db.session.add(
        AdminActivityLog(
            admin_id=admin_id,
            action=action,
            target_type=target_type,
            target_id=target_id,
            details_json=details,
            ip_address=request.remote_addr,
        )
    )


@admin_bp.get("/overview")
@role_required(UserRole.ADMIN)
def overview():
    total_customers = User.query.filter_by(role=UserRole.CUSTOMER).count()
    total_vendors = VendorProfile.query.count()
    pending_vendors = VendorProfile.query.filter_by(status=VendorStatus.PENDING_APPROVAL).count()
    approved_vendors = VendorProfile.query.filter_by(status=VendorStatus.APPROVED).count()
    total_services = Service.query.count()
    total_products = RentalProduct.query.count()
    total_bookings = Booking.query.count()
    completed_bookings = Booking.query.filter_by(status=BookingStatus.COMPLETED).all()
    platform_gmv = sum(b.total_amount for b in completed_bookings)
    open_tickets = SupportTicket.query.filter(
        SupportTicket.status.in_([TicketStatus.OPEN, TicketStatus.IN_PROGRESS])
    ).count()

    recent_logs = (
        AdminActivityLog.query.order_by(AdminActivityLog.created_at.desc()).limit(10).all()
    )
    return jsonify(
        {
            "stats": {
                "total_customers": total_customers,
                "total_vendors": total_vendors,
                "pending_vendors": pending_vendors,
                "approved_vendors": approved_vendors,
                "total_services": total_services,
                "total_products": total_products,
                "total_bookings": total_bookings,
                "completed_bookings": len(completed_bookings),
                "platform_gmv": round(platform_gmv, 2),
                "open_tickets": open_tickets,
            },
            "recent_logs": [l.to_dict() for l in recent_logs],
        }
    )


@admin_bp.get("/customers")
@role_required(UserRole.ADMIN)
def list_customers():
    rows = User.query.filter_by(role=UserRole.CUSTOMER).order_by(User.created_at.desc()).all()
    out = []
    for u in rows:
        d = u.to_dict()
        d["profile"] = u.customer_profile.to_dict() if u.customer_profile else None
        out.append(d)
    return jsonify({"customers": out})


@admin_bp.post("/customers/<int:user_id>/toggle-status")
@role_required(UserRole.ADMIN)
def toggle_customer_status(user_id):
    u = User.query.filter_by(id=user_id, role=UserRole.CUSTOMER).first_or_404()
    u.is_suspended = not u.is_suspended
    _log_admin(
        "SUSPEND_CUSTOMER" if u.is_suspended else "REACTIVATE_CUSTOMER",
        "USER",
        u.id,
        {"email": u.email},
    )
    db.session.commit()
    return jsonify({"customer": u.to_dict()})


@admin_bp.get("/vendors")
@role_required(UserRole.ADMIN)
def list_vendors():
    status = request.args.get("status")
    q = VendorProfile.query
    if status:
        q = q.filter_by(status=status.upper())
    rows = q.order_by(VendorProfile.created_at.desc()).all()
    out = []
    for v in rows:
        d = v.to_dict(include_private=True)
        d["email"] = v.user.email if v.user else None
        d["mobile"] = v.user.mobile if v.user else None
        out.append(d)
    return jsonify({"vendors": out})


@admin_bp.post("/vendors/<int:vendor_id>/approve")
@role_required(UserRole.ADMIN)
def approve_vendor(vendor_id):
    v = VendorProfile.query.get_or_404(vendor_id)
    v.status = VendorStatus.APPROVED
    v.rejection_reason = None
    if v.user:
        v.user.is_suspended = False
        v.user.is_active = True
    _log_admin("APPROVE_VENDOR", "VENDOR", v.id, {"business_name": v.business_name})
    notify_user(
        v.user_id,
        "Vendor Application Approved",
        f"Congratulations! '{v.business_name}' is now approved on Event Ease. You can publish services and rental products.",
        "ACCOUNT",
        "/vendor",
        send_email_copy=True,
    )
    db.session.commit()
    return jsonify({"vendor": v.to_dict(include_private=True)})


@admin_bp.post("/vendors/<int:vendor_id>/reject")
@role_required(UserRole.ADMIN)
def reject_vendor(vendor_id):
    v = VendorProfile.query.get_or_404(vendor_id)
    data = request.get_json(silent=True) or {}
    reason = (data.get("reason") or "Application did not meet verification requirements.").strip()
    v.status = VendorStatus.REJECTED
    v.rejection_reason = reason
    _log_admin("REJECT_VENDOR", "VENDOR", v.id, {"reason": reason})
    notify_user(
        v.user_id,
        "Vendor Application Rejected",
        f"Your vendor application for '{v.business_name}' was rejected. Reason: {reason}",
        "ACCOUNT",
        "/vendor",
        send_email_copy=True,
    )
    db.session.commit()
    return jsonify({"vendor": v.to_dict(include_private=True)})


@admin_bp.post("/vendors/<int:vendor_id>/suspend")
@role_required(UserRole.ADMIN)
def suspend_vendor(vendor_id):
    v = VendorProfile.query.get_or_404(vendor_id)
    data = request.get_json(silent=True) or {}
    reason = (data.get("reason") or "Suspended by platform admin.").strip()
    v.status = VendorStatus.SUSPENDED
    v.rejection_reason = reason
    if v.user:
        v.user.is_suspended = True
    _log_admin("SUSPEND_VENDOR", "VENDOR", v.id, {"reason": reason})
    notify_user(
        v.user_id,
        "Vendor Account Suspended",
        f"Your vendor account '{v.business_name}' has been suspended. Reason: {reason}",
        "ACCOUNT",
        send_email_copy=True,
    )
    db.session.commit()
    return jsonify({"vendor": v.to_dict(include_private=True)})


@admin_bp.post("/vendors/<int:vendor_id>/reactivate")
@role_required(UserRole.ADMIN)
def reactivate_vendor(vendor_id):
    v = VendorProfile.query.get_or_404(vendor_id)
    v.status = VendorStatus.APPROVED
    v.rejection_reason = None
    if v.user:
        v.user.is_suspended = False
        v.user.is_active = True
    _log_admin("REACTIVATE_VENDOR", "VENDOR", v.id, {"business_name": v.business_name})
    db.session.commit()
    return jsonify({"vendor": v.to_dict(include_private=True)})


# --- Categories Management ---
@admin_bp.route("/categories/services", methods=["GET", "POST"])
@role_required(UserRole.ADMIN)
def manage_service_categories():
    if request.method == "GET":
        rows = ServiceCategory.query.order_by(ServiceCategory.name).all()
        return jsonify({"categories": [c.to_dict() for c in rows]})
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "Category name is required."}), 400
    slug = name.lower().replace("&", "and").replace(" ", "-")
    cat = ServiceCategory(name=name, slug=slug, description=data.get("description"), icon=data.get("icon"))
    db.session.add(cat)
    _log_admin("CREATE_SERVICE_CATEGORY", "CATEGORY", details={"name": name})
    db.session.commit()
    return jsonify({"category": cat.to_dict()}), 201


@admin_bp.route("/categories/rentals", methods=["GET", "POST"])
@role_required(UserRole.ADMIN)
def manage_rental_categories():
    if request.method == "GET":
        rows = RentalCategory.query.order_by(RentalCategory.name).all()
        return jsonify({"categories": [c.to_dict() for c in rows]})
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "Category name is required."}), 400
    slug = name.lower().replace("&", "and").replace(" ", "-")
    cat = RentalCategory(name=name, slug=slug, description=data.get("description"), icon=data.get("icon"))
    db.session.add(cat)
    _log_admin("CREATE_RENTAL_CATEGORY", "CATEGORY", details={"name": name})
    db.session.commit()
    return jsonify({"category": cat.to_dict()}), 201


# --- Listings Moderation ---
@admin_bp.get("/services")
@role_required(UserRole.ADMIN)
def admin_services():
    rows = Service.query.order_by(Service.created_at.desc()).all()
    return jsonify({"services": [s.to_dict(include_details=False) for s in rows]})


@admin_bp.delete("/services/<int:service_id>")
@role_required(UserRole.ADMIN)
def admin_remove_service(service_id):
    s = Service.query.get_or_404(service_id)
    _log_admin("REMOVE_SERVICE", "SERVICE", s.id, {"name": s.name})
    db.session.delete(s)
    db.session.commit()
    return jsonify({"message": "Service removed."})


@admin_bp.get("/products")
@role_required(UserRole.ADMIN)
def admin_products():
    rows = RentalProduct.query.order_by(RentalProduct.created_at.desc()).all()
    return jsonify({"products": [p.to_dict() for p in rows]})


@admin_bp.delete("/products/<int:product_id>")
@role_required(UserRole.ADMIN)
def admin_remove_product(product_id):
    p = RentalProduct.query.get_or_404(product_id)
    _log_admin("REMOVE_PRODUCT", "PRODUCT", p.id, {"name": p.name})
    db.session.delete(p)
    db.session.commit()
    return jsonify({"message": "Product removed."})


# --- Bookings, Transactions, Reviews, Tickets, Logs ---
@admin_bp.get("/bookings")
@role_required(UserRole.ADMIN)
def admin_bookings():
    rows = Booking.query.order_by(Booking.created_at.desc()).all()
    return jsonify({"bookings": [b.to_dict() for b in rows]})


@admin_bp.get("/transactions")
@role_required(UserRole.ADMIN)
def admin_transactions():
    rows = Payment.query.order_by(Payment.created_at.desc()).all()
    return jsonify({"payments": [p.to_dict() for p in rows]})


@admin_bp.get("/reviews")
@role_required(UserRole.ADMIN)
def admin_reviews():
    rows = Review.query.order_by(Review.created_at.desc()).all()
    return jsonify({"reviews": [r.to_dict() for r in rows]})


@admin_bp.post("/reviews/<int:review_id>/toggle-hide")
@role_required(UserRole.ADMIN)
def toggle_hide_review(review_id):
    r = Review.query.get_or_404(review_id)
    r.is_hidden = not r.is_hidden
    _log_admin("TOGGLE_REVIEW_VISIBILITY", "REVIEW", r.id, {"is_hidden": r.is_hidden})
    db.session.commit()
    return jsonify({"review": r.to_dict()})


@admin_bp.get("/tickets")
@role_required(UserRole.ADMIN)
def admin_tickets():
    rows = SupportTicket.query.order_by(SupportTicket.created_at.desc()).all()
    return jsonify({"tickets": [t.to_dict() for t in rows]})


@admin_bp.post("/tickets/<int:ticket_id>/update")
@role_required(UserRole.ADMIN)
def admin_update_ticket(ticket_id):
    admin_id = int(get_jwt_identity())
    t = SupportTicket.query.get_or_404(ticket_id)
    data = request.get_json(silent=True) or {}
    new_status = (data.get("status") or t.status).upper()
    if new_status not in TicketStatus.ALL:
        return jsonify({"error": "Invalid ticket status."}), 400
    t.status = new_status
    t.assigned_admin_id = admin_id
    if data.get("reply"):
        db.session.add(SupportReply(ticket_id=t.id, user_id=admin_id, message=data["reply"].strip()))
    _log_admin("UPDATE_SUPPORT_TICKET", "TICKET", t.id, {"status": new_status})
    notify_user(
        t.user_id,
        f"Support Ticket {t.ticket_code} Updated",
        f"Your support ticket status is now {new_status}.",
        "SUPPORT",
    )
    db.session.commit()
    return jsonify({"ticket": t.to_dict()})


@admin_bp.get("/logs")
@role_required(UserRole.ADMIN)
def admin_logs():
    rows = AdminActivityLog.query.order_by(AdminActivityLog.created_at.desc()).limit(100).all()
    return jsonify({"logs": [l.to_dict() for l in rows]})
