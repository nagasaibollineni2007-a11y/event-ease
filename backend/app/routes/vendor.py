from datetime import datetime
from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity

from app.extensions import db
from app.models import (
    Availability,
    Booking,
    BookingStatus,
    Inventory,
    Notification,
    ProductImage,
    RentalProduct,
    Review,
    Service,
    ServiceImage,
    ServicePackage,
    User,
    UserRole,
    VendorProfile,
    VendorStatus,
)
from app.services.booking_service import expire_stale_bookings, transition_booking_status
from app.services.notification_service import notify_user
from app.utils.security import role_required

vendor_bp = Blueprint("vendor", __name__, url_prefix="/api/vendor")


def _get_vendor_profile() -> VendorProfile:
    user_id = int(get_jwt_identity())
    return VendorProfile.query.filter_by(user_id=user_id).first_or_404()


def _require_approved_vendor(vp: VendorProfile):
    if vp.status != VendorStatus.APPROVED:
        return (
            jsonify(
                {
                    "error": f"Your vendor account status is {vp.status}. Only approved vendors can publish listings.",
                    "code": "VENDOR_NOT_APPROVED",
                    "vendor_status": vp.status,
                }
            ),
            403,
        )
    return None


@vendor_bp.get("/overview")
@role_required(UserRole.VENDOR)
def overview():
    vp = _get_vendor_profile()
    expire_stale_bookings()

    total_services = Service.query.filter_by(vendor_id=vp.id).count()
    total_products = RentalProduct.query.filter_by(vendor_id=vp.id).count()
    bookings = Booking.query.filter_by(vendor_id=vp.id).order_by(Booking.created_at.desc()).all()

    pending_count = sum(1 for b in bookings if b.status == BookingStatus.PENDING)
    confirmed_count = sum(1 for b in bookings if b.status in (BookingStatus.CONFIRMED, BookingStatus.IN_PROGRESS, BookingStatus.ACCEPTED))
    completed_count = sum(1 for b in bookings if b.status == BookingStatus.COMPLETED)
    total_revenue = sum(b.total_amount for b in bookings if b.status == BookingStatus.COMPLETED)

    notifs = (
        Notification.query.filter_by(user_id=vp.user_id)
        .order_by(Notification.created_at.desc())
        .limit(5)
        .all()
    )

    return jsonify(
        {
            "vendor": vp.to_dict(include_private=True),
            "stats": {
                "total_services": total_services,
                "total_products": total_products,
                "pending_requests": pending_count,
                "confirmed_bookings": confirmed_count,
                "completed_bookings": completed_count,
                "total_revenue": round(total_revenue, 2),
            },
            "recent_bookings": [b.to_dict() for b in bookings[:6]],
            "recent_notifications": [n.to_dict() for n in notifs],
        }
    )


@vendor_bp.route("/profile", methods=["GET", "PUT"])
@role_required(UserRole.VENDOR)
def profile():
    vp = _get_vendor_profile()
    user = User.query.get(vp.user_id)
    if request.method == "GET":
        return jsonify({"user": user.to_dict(), "vendor": vp.to_dict(include_private=True)})

    data = request.get_json(silent=True) or {}
    for field in (
        "business_name",
        "owner_name",
        "business_category",
        "business_description",
        "business_address",
        "city",
        "state",
        "pincode",
        "service_locations",
        "logo_url",
    ):
        if field in data and data[field] is not None:
            setattr(vp, field, str(data[field]).strip())
    if "instant_booking_enabled" in data:
        vp.instant_booking_enabled = bool(data["instant_booking_enabled"])
    if "mobile" in data and data["mobile"]:
        user.mobile = str(data["mobile"]).strip()
    db.session.commit()
    return jsonify({"user": user.to_dict(), "vendor": vp.to_dict(include_private=True)})


# --- Services CRUD ---
@vendor_bp.route("/services", methods=["GET", "POST"])
@role_required(UserRole.VENDOR)
def services():
    vp = _get_vendor_profile()
    if request.method == "GET":
        rows = Service.query.filter_by(vendor_id=vp.id).order_by(Service.created_at.desc()).all()
        return jsonify({"services": [s.to_dict(include_details=True) for s in rows]})

    err_resp = _require_approved_vendor(vp)
    if err_resp:
        return err_resp

    data = request.get_json(silent=True) or {}
    required = ["name", "description", "category_id", "starting_price", "city", "state", "pincode", "coverage_area"]
    if not all(data.get(f) not in (None, "") for f in required):
        return jsonify({"error": "All required service fields must be provided."}), 400

    svc = Service(
        vendor_id=vp.id,
        category_id=int(data["category_id"]),
        name=data["name"].strip(),
        description=data["description"].strip(),
        starting_price=float(data["starting_price"]),
        pricing_type=(data.get("pricing_type") or "per_event").strip(),
        city=data["city"].strip(),
        state=data["state"].strip(),
        pincode=data["pincode"].strip(),
        coverage_area=data["coverage_area"].strip(),
        event_types_json=data.get("event_types") or [],
        terms_and_conditions=data.get("terms_and_conditions"),
        instant_booking=bool(data.get("instant_booking", False)),
        is_available=bool(data.get("is_available", True)),
    )
    db.session.add(svc)
    db.session.flush()

    for idx, url in enumerate(data.get("image_urls") or []):
        if url:
            db.session.add(ServiceImage(service_id=svc.id, image_url=url, is_primary=(idx == 0)))

    for pkg in data.get("packages") or []:
        if pkg.get("name") and pkg.get("price") is not None:
            db.session.add(
                ServicePackage(
                    service_id=svc.id,
                    name=pkg["name"].strip(),
                    description=pkg.get("description"),
                    price=float(pkg["price"]),
                    features_json=pkg.get("features") or [],
                )
            )

    db.session.commit()
    return jsonify({"service": svc.to_dict(include_details=True)}), 201


@vendor_bp.route("/services/<int:service_id>", methods=["PUT", "DELETE"])
@role_required(UserRole.VENDOR)
def service_item(service_id):
    vp = _get_vendor_profile()
    svc = Service.query.filter_by(id=service_id, vendor_id=vp.id).first_or_404()
    if request.method == "DELETE":
        db.session.delete(svc)
        db.session.commit()
        return jsonify({"message": "Service deleted."})

    data = request.get_json(silent=True) or {}
    for field in ("name", "description", "pricing_type", "city", "state", "pincode", "coverage_area", "terms_and_conditions"):
        if field in data and data[field] is not None:
            setattr(svc, field, str(data[field]).strip())
    if "starting_price" in data:
        svc.starting_price = float(data["starting_price"])
    if "category_id" in data:
        svc.category_id = int(data["category_id"])
    if "event_types" in data:
        svc.event_types_json = data["event_types"] or []
    if "instant_booking" in data:
        svc.instant_booking = bool(data["instant_booking"])
    if "is_available" in data:
        svc.is_available = bool(data["is_available"])
    if "is_active" in data:
        svc.is_active = bool(data["is_active"])
    if "image_urls" in data and isinstance(data["image_urls"], list):
        ServiceImage.query.filter_by(service_id=svc.id).delete()
        for idx, url in enumerate(data["image_urls"]):
            if url:
                db.session.add(ServiceImage(service_id=svc.id, image_url=url, is_primary=(idx == 0)))
    db.session.commit()
    return jsonify({"service": svc.to_dict(include_details=True)})


@vendor_bp.post("/services/<int:service_id>/packages")
@role_required(UserRole.VENDOR)
def add_service_package(service_id):
    vp = _get_vendor_profile()
    svc = Service.query.filter_by(id=service_id, vendor_id=vp.id).first_or_404()
    data = request.get_json(silent=True) or {}
    if not data.get("name") or data.get("price") is None:
        return jsonify({"error": "Package name and price are required."}), 400
    pkg = ServicePackage(
        service_id=svc.id,
        name=data["name"].strip(),
        description=data.get("description"),
        price=float(data["price"]),
        features_json=data.get("features") or [],
    )
    db.session.add(pkg)
    db.session.commit()
    return jsonify({"package": pkg.to_dict()}), 201


@vendor_bp.route("/services/<int:service_id>/packages/<int:package_id>", methods=["PUT", "DELETE"])
@role_required(UserRole.VENDOR)
def manage_service_package(service_id, package_id):
    vp = _get_vendor_profile()
    svc = Service.query.filter_by(id=service_id, vendor_id=vp.id).first_or_404()
    pkg = ServicePackage.query.filter_by(id=package_id, service_id=svc.id).first_or_404()
    if request.method == "DELETE":
        db.session.delete(pkg)
        db.session.commit()
        return jsonify({"message": "Package deleted."})

    data = request.get_json(silent=True) or {}
    if "name" in data and data["name"]:
        pkg.name = str(data["name"]).strip()
    if "description" in data:
        pkg.description = data["description"]
    if "price" in data and data["price"] is not None:
        pkg.price = float(data["price"])
    if "features" in data:
        pkg.features_json = data["features"] or []
    db.session.commit()
    return jsonify({"package": pkg.to_dict()})


# --- Rental Products & Inventory ---
@vendor_bp.route("/products", methods=["GET", "POST"])
@role_required(UserRole.VENDOR)
def products():
    vp = _get_vendor_profile()
    if request.method == "GET":
        rows = RentalProduct.query.filter_by(vendor_id=vp.id).order_by(RentalProduct.created_at.desc()).all()
        return jsonify({"products": [p.to_dict() for p in rows]})

    err_resp = _require_approved_vendor(vp)
    if err_resp:
        return err_resp

    data = request.get_json(silent=True) or {}
    required = ["name", "description", "category_id", "rental_price", "city", "state", "pincode"]
    if not all(data.get(f) not in (None, "") for f in required):
        return jsonify({"error": "All required rental product fields must be provided."}), 400

    total_qty = max(0, int(data.get("total_quantity") or 1))
    prod = RentalProduct(
        vendor_id=vp.id,
        category_id=int(data["category_id"]),
        name=data["name"].strip(),
        description=data["description"].strip(),
        rental_price=float(data["rental_price"]),
        purchase_price=float(data["purchase_price"]) if data.get("purchase_price") not in (None, "") else None,
        security_deposit=float(data.get("security_deposit") or 0),
        min_rental_days=int(data.get("min_rental_days") or 1),
        max_rental_days=int(data.get("max_rental_days") or 30),
        delivery_charge=float(data.get("delivery_charge") or 0),
        pickup_available=bool(data.get("pickup_available", True)),
        damage_policy=data.get("damage_policy"),
        city=data["city"].strip(),
        state=data["state"].strip(),
        pincode=data["pincode"].strip(),
        instant_booking=bool(data.get("instant_booking", True)),
    )
    db.session.add(prod)
    db.session.flush()

    db.session.add(
        Inventory(
            product_id=prod.id,
            total_quantity=total_qty,
            available_quantity=total_qty,
            reserved_quantity=0,
        )
    )
    for idx, url in enumerate(data.get("image_urls") or []):
        if url:
            db.session.add(ProductImage(product_id=prod.id, image_url=url, is_primary=(idx == 0)))

    db.session.commit()
    return jsonify({"product": prod.to_dict()}), 201


@vendor_bp.route("/products/<int:product_id>", methods=["PUT", "DELETE"])
@role_required(UserRole.VENDOR)
def product_item(product_id):
    vp = _get_vendor_profile()
    prod = RentalProduct.query.filter_by(id=product_id, vendor_id=vp.id).first_or_404()
    if request.method == "DELETE":
        db.session.delete(prod)
        db.session.commit()
        return jsonify({"message": "Product deleted."})

    data = request.get_json(silent=True) or {}
    for field in ("name", "description", "damage_policy", "city", "state", "pincode"):
        if field in data and data[field] is not None:
            setattr(prod, field, str(data[field]).strip())
    for num_field in ("rental_price", "security_deposit", "delivery_charge"):
        if num_field in data and data[num_field] not in (None, ""):
            setattr(prod, num_field, float(data[num_field]))
    for int_field in ("category_id", "min_rental_days", "max_rental_days"):
        if int_field in data and data[int_field] not in (None, ""):
            setattr(prod, int_field, int(data[int_field]))
    for bool_field in ("pickup_available", "instant_booking", "is_active"):
        if bool_field in data:
            setattr(prod, bool_field, bool(data[bool_field]))
    if "purchase_price" in data:
        prod.purchase_price = float(data["purchase_price"]) if data["purchase_price"] not in (None, "") else None
    if "total_quantity" in data and data["total_quantity"] not in (None, ""):
        new_total = int(data["total_quantity"])
        inv = prod.inventory
        if inv:
            if new_total < inv.reserved_quantity:
                return jsonify({"error": f"Total quantity cannot be less than reserved ({inv.reserved_quantity})."}), 400
            inv.total_quantity = new_total
            inv.available_quantity = new_total - inv.reserved_quantity
    if "image_urls" in data and isinstance(data["image_urls"], list):
        ProductImage.query.filter_by(product_id=prod.id).delete()
        for idx, url in enumerate(data["image_urls"]):
            if url:
                db.session.add(ProductImage(product_id=prod.id, image_url=url, is_primary=(idx == 0)))
    db.session.commit()
    return jsonify({"product": prod.to_dict()})


@vendor_bp.put("/products/<int:product_id>/inventory")
@role_required(UserRole.VENDOR)
def update_inventory(product_id):
    vp = _get_vendor_profile()
    prod = RentalProduct.query.filter_by(id=product_id, vendor_id=vp.id).first_or_404()
    data = request.get_json(silent=True) or {}
    new_total = int(data.get("total_quantity") or 0)
    inv = prod.inventory
    if not inv:
        inv = Inventory(product_id=prod.id, total_quantity=new_total, available_quantity=new_total, reserved_quantity=0)
        db.session.add(inv)
    else:
        if new_total < inv.reserved_quantity:
            return jsonify({"error": f"Total quantity cannot be less than currently reserved quantity ({inv.reserved_quantity})."}), 400
        inv.total_quantity = new_total
        inv.available_quantity = new_total - inv.reserved_quantity
    db.session.commit()
    return jsonify({"inventory": inv.to_dict(), "product": prod.to_dict()})


# --- Availability Calendar ---
@vendor_bp.route("/availability", methods=["GET", "POST"])
@role_required(UserRole.VENDOR)
def availability():
    vp = _get_vendor_profile()
    if request.method == "GET":
        rows = Availability.query.filter_by(vendor_id=vp.id).order_by(Availability.date.asc()).all()
        return jsonify({"availabilities": [a.to_dict() for a in rows]})

    data = request.get_json(silent=True) or {}
    try:
        target_date = datetime.strptime(data["date"], "%Y-%m-%d").date()
    except (KeyError, ValueError, TypeError):
        return jsonify({"error": "Valid date (YYYY-MM-DD) is required."}), 400

    is_avail = bool(data.get("is_available", False))
    reason = data.get("reason")
    row = Availability.query.filter_by(vendor_id=vp.id, date=target_date).first()
    if row:
        row.is_available = is_avail
        row.reason = reason
    else:
        row = Availability(vendor_id=vp.id, date=target_date, is_available=is_avail, reason=reason)
        db.session.add(row)
    db.session.commit()
    return jsonify({"availability": row.to_dict()})


# --- Vendor Bookings ---
@vendor_bp.get("/bookings")
@role_required(UserRole.VENDOR)
def vendor_bookings():
    vp = _get_vendor_profile()
    expire_stale_bookings()
    status = request.args.get("status")
    q = Booking.query.filter_by(vendor_id=vp.id)
    if status:
        q = q.filter_by(status=status.upper())
    rows = q.order_by(Booking.created_at.desc()).all()
    return jsonify({"bookings": [b.to_dict(include_history=True) for b in rows]})


@vendor_bp.route("/bookings/<int:booking_id>", methods=["GET", "PUT"])
@role_required(UserRole.VENDOR)
def vendor_booking_detail(booking_id):
    vp = _get_vendor_profile()
    b = Booking.query.filter_by(id=booking_id, vendor_id=vp.id).first_or_404()
    if request.method == "GET":
        return jsonify({"booking": b.to_dict(include_history=True)})

    data = request.get_json(silent=True) or {}
    if "special_instructions" in data:
        b.special_instructions = data["special_instructions"]
    if "event_location" in data and data["event_location"]:
        b.event_location = str(data["event_location"]).strip()
    if "guest_count" in data and data["guest_count"] is not None:
        b.guest_count = max(1, int(data["guest_count"]))
    if "delivery_charge" in data and data["delivery_charge"] is not None:
        b.delivery_charge = max(0.0, float(data["delivery_charge"]))
    if "subtotal" in data and data["subtotal"] is not None:
        b.subtotal = max(0.0, float(data["subtotal"]))

    b.total_amount = round(b.subtotal + b.delivery_charge + b.security_deposit, 2)
    db.session.commit()
    return jsonify({"booking": b.to_dict(include_history=True), "message": "Booking details saved."})


@vendor_bp.post("/bookings/<int:booking_id>/accept")
@role_required(UserRole.VENDOR)
def accept_booking(booking_id):
    vp = _get_vendor_profile()
    b = Booking.query.filter_by(id=booking_id, vendor_id=vp.id).first_or_404()
    ok, err = transition_booking_status(b, BookingStatus.CONFIRMED, vp.user_id, note="Accepted and confirmed by vendor.")
    if not ok:
        return jsonify({"error": err}), 400
    notify_user(
        b.customer_id,
        "Booking Confirmed",
        f"Your booking {b.booking_code} has been accepted and confirmed by {vp.business_name}.",
        "BOOKING",
        f"/customer/bookings/{b.id}",
        send_email_copy=True,
    )
    db.session.commit()
    return jsonify({"booking": b.to_dict(include_history=True)})


@vendor_bp.post("/bookings/<int:booking_id>/reject")
@role_required(UserRole.VENDOR)
def reject_booking(booking_id):
    vp = _get_vendor_profile()
    b = Booking.query.filter_by(id=booking_id, vendor_id=vp.id).first_or_404()
    data = request.get_json(silent=True) or {}
    reason = (data.get("reason") or "Rejected by vendor").strip()
    ok, err = transition_booking_status(b, BookingStatus.REJECTED, vp.user_id, note=reason)
    if not ok:
        return jsonify({"error": err}), 400
    notify_user(
        b.customer_id,
        "Booking Rejected",
        f"Your booking {b.booking_code} was declined by {vp.business_name}. Reason: {reason}",
        "BOOKING",
        f"/customer/bookings/{b.id}",
        send_email_copy=True,
    )
    db.session.commit()
    return jsonify({"booking": b.to_dict(include_history=True)})


@vendor_bp.post("/bookings/<int:booking_id>/complete")
@role_required(UserRole.VENDOR)
def complete_booking(booking_id):
    vp = _get_vendor_profile()
    b = Booking.query.filter_by(id=booking_id, vendor_id=vp.id).first_or_404()
    ok, err = transition_booking_status(b, BookingStatus.COMPLETED, vp.user_id, note="Marked completed by vendor.")
    if not ok:
        return jsonify({"error": err}), 400
    notify_user(
        b.customer_id,
        "Booking Completed",
        f"Your booking {b.booking_code} is marked completed. You can now leave a review!",
        "BOOKING",
        f"/customer/bookings/{b.id}",
    )
    db.session.commit()
    return jsonify({"booking": b.to_dict(include_history=True)})


# --- Vendor Reviews & Revenue ---
@vendor_bp.get("/reviews")
@role_required(UserRole.VENDOR)
def vendor_reviews():
    vp = _get_vendor_profile()
    rows = Review.query.filter_by(vendor_id=vp.id, is_hidden=False).order_by(Review.created_at.desc()).all()
    return jsonify({"reviews": [r.to_dict() for r in rows]})


@vendor_bp.post("/reviews/<int:review_id>/reply")
@role_required(UserRole.VENDOR)
def reply_review(review_id):
    vp = _get_vendor_profile()
    r = Review.query.filter_by(id=review_id, vendor_id=vp.id).first_or_404()
    data = request.get_json(silent=True) or {}
    reply = (data.get("reply") or "").strip()
    if not reply:
        return jsonify({"error": "Reply text is required."}), 400
    r.vendor_reply = reply
    db.session.commit()
    return jsonify({"review": r.to_dict()})


@vendor_bp.get("/revenue")
@role_required(UserRole.VENDOR)
def revenue():
    vp = _get_vendor_profile()
    completed = Booking.query.filter_by(vendor_id=vp.id, status=BookingStatus.COMPLETED).all()
    confirmed = Booking.query.filter(
        Booking.vendor_id == vp.id,
        Booking.status.in_([BookingStatus.CONFIRMED, BookingStatus.IN_PROGRESS]),
    ).all()
    return jsonify(
        {
            "completed_revenue": round(sum(b.total_amount for b in completed), 2),
            "upcoming_revenue": round(sum(b.total_amount for b in confirmed), 2),
            "completed_count": len(completed),
            "upcoming_count": len(confirmed),
            "recent_completed": [b.to_dict() for b in completed[:10]],
        }
    )


@vendor_bp.get("/notifications")
@role_required(UserRole.VENDOR)
def notifications():
    user_id = int(get_jwt_identity())
    rows = Notification.query.filter_by(user_id=user_id).order_by(Notification.created_at.desc()).all()
    return jsonify({"notifications": [n.to_dict() for n in rows]})


@vendor_bp.post("/notifications/read-all")
@role_required(UserRole.VENDOR)
def read_all_notifications():
    user_id = int(get_jwt_identity())
    Notification.query.filter_by(user_id=user_id, is_read=False).update({"is_read": True})
    db.session.commit()
    return jsonify({"message": "All notifications marked as read."})
