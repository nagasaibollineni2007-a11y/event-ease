from datetime import date, datetime
from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity

from app.extensions import db
from app.models import (
    Address,
    Booking,
    BookingStatus,
    Cart,
    CartItem,
    CustomerProfile,
    Event,
    EventExpense,
    EventGuest,
    EventTask,
    Notification,
    Payment,
    RentalProduct,
    Review,
    Service,
    ServicePackage,
    User,
    UserRole,
    Wishlist,
    WishlistItem,
)
from app.services.booking_service import (
    create_booking_transaction,
    expire_stale_bookings,
    transition_booking_status,
)
from app.services.notification_service import notify_user
from app.services.payment_service import (
    create_payment_order,
    get_payment_gateway_status,
    verify_razorpay_payment,
)
from app.utils.security import role_required

customer_bp = Blueprint("customer", __name__, url_prefix="/api/customer")


def _get_or_create_cart(user_id: int) -> Cart:
    cart = Cart.query.filter_by(customer_id=user_id).first()
    if not cart:
        cart = Cart(customer_id=user_id)
        db.session.add(cart)
        db.session.commit()
    return cart


def _get_or_create_wishlist(user_id: int) -> Wishlist:
    wl = Wishlist.query.filter_by(customer_id=user_id).first()
    if not wl:
        wl = Wishlist(customer_id=user_id)
        db.session.add(wl)
        db.session.commit()
    return wl


@customer_bp.get("/overview")
@role_required(UserRole.CUSTOMER)
def overview():
    user_id = int(get_jwt_identity())
    expire_stale_bookings()

    upcoming_events = (
        Event.query.filter(Event.customer_id == user_id, Event.event_date >= date.today())
        .order_by(Event.event_date.asc())
        .limit(5)
        .all()
    )
    bookings = Booking.query.filter_by(customer_id=user_id).order_by(Booking.created_at.desc()).all()
    active_count = sum(1 for b in bookings if b.status in (BookingStatus.CONFIRMED, BookingStatus.IN_PROGRESS, BookingStatus.ACCEPTED))
    pending_count = sum(1 for b in bookings if b.status == BookingStatus.PENDING)
    completed_count = sum(1 for b in bookings if b.status == BookingStatus.COMPLETED)

    wl = _get_or_create_wishlist(user_id)
    unread_notifs = Notification.query.filter_by(user_id=user_id, is_read=False).count()
    recent_notifs = (
        Notification.query.filter_by(user_id=user_id)
        .order_by(Notification.created_at.desc())
        .limit(5)
        .all()
    )

    completed_spend = sum(b.total_amount for b in bookings if b.status == BookingStatus.COMPLETED)

    return jsonify(
        {
            "upcoming_events": [e.to_dict() for e in upcoming_events],
            "stats": {
                "active_bookings": active_count,
                "pending_requests": pending_count,
                "completed_bookings": completed_count,
                "wishlist_count": len(wl.items),
                "unread_notifications": unread_notifs,
                "loyalty_points": int(completed_spend // 100),
                "referral_code": f"EE-REF-{user_id:04d}",
            },
            "recent_bookings": [b.to_dict() for b in bookings[:5]],
            "recent_notifications": [n.to_dict() for n in recent_notifs],
        }
    )


@customer_bp.route("/profile", methods=["GET", "PUT"])
@role_required(UserRole.CUSTOMER)
def profile():
    user = User.query.get(int(get_jwt_identity()))
    cp = user.customer_profile
    if request.method == "GET":
        return jsonify({"user": user.to_dict(), "profile": cp.to_dict() if cp else None})

    data = request.get_json(silent=True) or {}
    if data.get("mobile"):
        user.mobile = data["mobile"].strip()
    if cp:
        for field in ("full_name", "state", "city", "pincode", "avatar_url"):
            if field in data and data[field] is not None:
                setattr(cp, field, str(data[field]).strip())
    db.session.commit()
    return jsonify({"user": user.to_dict(), "profile": cp.to_dict() if cp else None})


@customer_bp.route("/addresses", methods=["GET", "POST"])
@role_required(UserRole.CUSTOMER)
def addresses():
    user_id = int(get_jwt_identity())
    if request.method == "GET":
        rows = Address.query.filter_by(user_id=user_id).order_by(Address.is_default.desc()).all()
        return jsonify({"addresses": [a.to_dict() for a in rows]})

    data = request.get_json(silent=True) or {}
    required = ["recipient_name", "mobile", "address_line", "city", "state", "pincode"]
    if not all((data.get(f) or "").strip() for f in required):
        return jsonify({"error": "All address fields are required."}), 400

    is_default = bool(data.get("is_default", False))
    if is_default:
        Address.query.filter_by(user_id=user_id).update({"is_default": False})

    addr = Address(
        user_id=user_id,
        label=(data.get("label") or "Home").strip(),
        recipient_name=data["recipient_name"].strip(),
        mobile=data["mobile"].strip(),
        address_line=data["address_line"].strip(),
        city=data["city"].strip(),
        state=data["state"].strip(),
        pincode=data["pincode"].strip(),
        is_default=is_default,
    )
    db.session.add(addr)
    db.session.commit()
    return jsonify({"address": addr.to_dict()}), 201


@customer_bp.delete("/addresses/<int:addr_id>")
@role_required(UserRole.CUSTOMER)
def delete_address(addr_id):
    user_id = int(get_jwt_identity())
    addr = Address.query.filter_by(id=addr_id, user_id=user_id).first_or_404()
    db.session.delete(addr)
    db.session.commit()
    return jsonify({"message": "Address deleted."})


# --- Events & Event Planner ---
@customer_bp.route("/events", methods=["GET", "POST"])
@role_required(UserRole.CUSTOMER)
def events():
    user_id = int(get_jwt_identity())
    if request.method == "GET":
        rows = Event.query.filter_by(customer_id=user_id).order_by(Event.event_date.asc()).all()
        return jsonify({"events": [e.to_dict() for e in rows]})

    data = request.get_json(silent=True) or {}
    try:
        ev_date = datetime.strptime(data["event_date"], "%Y-%m-%d").date()
    except (KeyError, ValueError, TypeError):
        return jsonify({"error": "Valid event_date (YYYY-MM-DD) is required."}), 400

    if not (data.get("name") or "").strip() or not (data.get("event_type") or "").strip() or not (data.get("location") or "").strip():
        return jsonify({"error": "Name, event_type, and location are required."}), 400

    ev = Event(
        customer_id=user_id,
        name=data["name"].strip(),
        event_type=data["event_type"].strip(),
        event_date=ev_date,
        location=data["location"].strip(),
        city=(data.get("city") or "").strip() or None,
        guest_count=int(data.get("guest_count") or 50),
        total_budget=float(data.get("total_budget") or 0.0),
        notes=data.get("notes"),
    )
    db.session.add(ev)
    db.session.commit()
    return jsonify({"event": ev.to_dict()}), 201


@customer_bp.route("/events/<int:event_id>", methods=["GET", "PUT", "DELETE"])
@role_required(UserRole.CUSTOMER)
def event_detail(event_id):
    user_id = int(get_jwt_identity())
    ev = Event.query.filter_by(id=event_id, customer_id=user_id).first_or_404()
    if request.method == "GET":
        return jsonify({"event": ev.to_dict()})
    if request.method == "DELETE":
        db.session.delete(ev)
        db.session.commit()
        return jsonify({"message": "Event deleted."})

    data = request.get_json(silent=True) or {}
    if "name" in data:
        ev.name = data["name"].strip()
    if "event_type" in data:
        ev.event_type = data["event_type"].strip()
    if "location" in data:
        ev.location = data["location"].strip()
    if "guest_count" in data:
        ev.guest_count = int(data["guest_count"])
    if "total_budget" in data:
        ev.total_budget = float(data["total_budget"])
    if "notes" in data:
        ev.notes = data["notes"]
    db.session.commit()
    return jsonify({"event": ev.to_dict()})


@customer_bp.post("/events/<int:event_id>/tasks")
@role_required(UserRole.CUSTOMER)
def add_event_task(event_id):
    user_id = int(get_jwt_identity())
    ev = Event.query.filter_by(id=event_id, customer_id=user_id).first_or_404()
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify({"error": "Task title is required."}), 400
    task = EventTask(event_id=ev.id, title=title)
    db.session.add(task)
    db.session.commit()
    return jsonify({"task": task.to_dict()}), 201


@customer_bp.post("/events/<int:event_id>/tasks/<int:task_id>/toggle")
@role_required(UserRole.CUSTOMER)
def toggle_event_task(event_id, task_id):
    user_id = int(get_jwt_identity())
    ev = Event.query.filter_by(id=event_id, customer_id=user_id).first_or_404()
    task = EventTask.query.filter_by(id=task_id, event_id=ev.id).first_or_404()
    task.is_completed = not task.is_completed
    db.session.commit()
    return jsonify({"task": task.to_dict()})


@customer_bp.delete("/events/<int:event_id>/tasks/<int:task_id>")
@role_required(UserRole.CUSTOMER)
def delete_event_task(event_id, task_id):
    user_id = int(get_jwt_identity())
    ev = Event.query.filter_by(id=event_id, customer_id=user_id).first_or_404()
    task = EventTask.query.filter_by(id=task_id, event_id=ev.id).first_or_404()
    db.session.delete(task)
    db.session.commit()
    return jsonify({"message": "Task removed."})


@customer_bp.post("/events/<int:event_id>/expenses")
@role_required(UserRole.CUSTOMER)
def add_event_expense(event_id):
    user_id = int(get_jwt_identity())
    ev = Event.query.filter_by(id=event_id, customer_id=user_id).first_or_404()
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    amount = float(data.get("amount") or 0)
    if not title or amount <= 0:
        return jsonify({"error": "Title and positive amount are required."}), 400
    exp = EventExpense(
        event_id=ev.id,
        title=title,
        category=(data.get("category") or "General").strip(),
        amount=amount,
        booking_id=data.get("booking_id"),
    )
    db.session.add(exp)
    db.session.commit()
    return jsonify({"expense": exp.to_dict()}), 201


@customer_bp.post("/events/<int:event_id>/smart-plan")
@role_required(UserRole.CUSTOMER)
def generate_smart_plan(event_id):
    user_id = int(get_jwt_identity())
    ev = Event.query.filter_by(id=event_id, customer_id=user_id).first_or_404()

    templates = {
        "Marriage": [
            "Book Marriage Hall & Mandap",
            "Finalize Catering Menu & Tasting",
            "Book Floral & Stage Decoration",
            "Hire Candid Photographer & Videographer",
            "Book Bridal Makeup & Hairstyling",
            "Send Digital Invitations & Track RSVPs",
            "Confirm Chairs, Tables & Generator Rentals",
        ],
        "Birthday": [
            "Book Party Venue / Lawn",
            "Order Custom Cake & Snacks Catering",
            "Arrange Balloon & Theme Decoration",
            "Book DJ / Sound System",
            "Prepare Return Gifts for Guests",
        ],
        "Corporate Events": [
            "Reserve Conference Hall & Seating",
            "Confirm Projector, Screen & Microphones",
            "Arrange Tea/Lunch Catering",
            "Coordinate Event Management Desk & Badges",
        ],
    }
    tasks_to_add = templates.get(
        ev.event_type,
        [
            f"Shortlist Venue for {ev.event_type}",
            "Book Catering & Refreshments",
            "Confirm Decoration & Lighting",
            "Arrange Photography & Sound Equipment",
            "Send Invitations & Finalize Guest Count",
        ],
    )
    existing_titles = {t.title for t in ev.tasks}
    for title in tasks_to_add:
        if title not in existing_titles:
            db.session.add(EventTask(event_id=ev.id, title=title))
    db.session.commit()

    budget = ev.total_budget or 0
    budget_split = [
        {"category": "Venue & Rentals", "percent": 30, "recommended": round(budget * 0.30, 2)},
        {"category": "Catering & Food", "percent": 35, "recommended": round(budget * 0.35, 2)},
        {"category": "Decoration & Lighting", "percent": 15, "recommended": round(budget * 0.15, 2)},
        {"category": "Photo, Video & Music", "percent": 12, "recommended": round(budget * 0.12, 2)},
        {"category": "Contingency Buffer", "percent": 8, "recommended": round(budget * 0.08, 2)},
    ]
    return jsonify({"event": ev.to_dict(), "budget_recommendations": budget_split})


@customer_bp.post("/events/<int:event_id>/guests")
@role_required(UserRole.CUSTOMER)
def add_event_guest(event_id):
    user_id = int(get_jwt_identity())
    ev = Event.query.filter_by(id=event_id, customer_id=user_id).first_or_404()
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "Guest name is required."}), 400
    status = (data.get("rsvp_status") or "INVITED").upper()
    if status not in ("INVITED", "CONFIRMED", "DECLINED"):
        status = "INVITED"
    guest = EventGuest(
        event_id=ev.id,
        name=name,
        contact=(data.get("contact") or "").strip() or None,
        rsvp_status=status,
    )
    db.session.add(guest)
    db.session.commit()
    return jsonify({"guest": guest.to_dict()}), 201


@customer_bp.patch("/events/<int:event_id>/guests/<int:guest_id>")
@role_required(UserRole.CUSTOMER)
def update_event_guest(event_id, guest_id):
    user_id = int(get_jwt_identity())
    ev = Event.query.filter_by(id=event_id, customer_id=user_id).first_or_404()
    guest = EventGuest.query.filter_by(id=guest_id, event_id=ev.id).first_or_404()
    data = request.get_json(silent=True) or {}
    status = (data.get("rsvp_status") or "").upper()
    if status in ("INVITED", "CONFIRMED", "DECLINED"):
        guest.rsvp_status = status
    db.session.commit()
    return jsonify({"guest": guest.to_dict()})


@customer_bp.delete("/events/<int:event_id>/guests/<int:guest_id>")
@role_required(UserRole.CUSTOMER)
def delete_event_guest(event_id, guest_id):
    user_id = int(get_jwt_identity())
    ev = Event.query.filter_by(id=event_id, customer_id=user_id).first_or_404()
    guest = EventGuest.query.filter_by(id=guest_id, event_id=ev.id).first_or_404()
    db.session.delete(guest)
    db.session.commit()
    return jsonify({"message": "Guest removed."})


# --- Cart & Wishlist ---
def _serialize_cart(cart: Cart):
    items_out = []
    subtotal = 0.0
    delivery = 0.0
    deposit = 0.0

    for ci in cart.items:
        if ci.item_type == "SERVICE" and ci.service:
            unit = ci.package.price if ci.package else ci.service.starting_price
            line_sub = round(unit * ci.quantity, 2)
            subtotal += line_sub
            items_out.append(
                {
                    "id": ci.id,
                    "item_type": "SERVICE",
                    "service_id": ci.service_id,
                    "package_id": ci.package_id,
                    "vendor_id": ci.service.vendor_id,
                    "vendor_name": ci.service.vendor.business_name if ci.service.vendor else None,
                    "title": f"{ci.service.name}" + (f" ({ci.package.name})" if ci.package else ""),
                    "unit_price": unit,
                    "quantity": ci.quantity,
                    "days": 1,
                    "delivery_charge": 0.0,
                    "security_deposit": 0.0,
                    "line_total": line_sub,
                    "image_url": ci.service.images[0].image_url if ci.service.images else None,
                }
            )
        elif ci.item_type in ("RENTAL", "PURCHASE") and ci.product:
            days = 1
            if ci.item_type == "RENTAL" and ci.rental_start_date and ci.rental_end_date:
                days = max(1, (ci.rental_end_date - ci.rental_start_date).days + 1)
            unit = (
                ci.product.purchase_price
                if (ci.item_type == "PURCHASE" and ci.product.purchase_price is not None)
                else ci.product.rental_price
            )
            line_sub = round(unit * ci.quantity * days, 2)
            line_dep = round(ci.product.security_deposit * ci.quantity, 2) if ci.item_type == "RENTAL" else 0.0
            line_del = round(ci.product.delivery_charge, 2)
            subtotal += line_sub
            deposit += line_dep
            delivery += line_del
            items_out.append(
                {
                    "id": ci.id,
                    "item_type": ci.item_type,
                    "product_id": ci.product_id,
                    "vendor_id": ci.product.vendor_id,
                    "vendor_name": ci.product.vendor.business_name if ci.product.vendor else None,
                    "title": ci.product.name,
                    "unit_price": unit,
                    "quantity": ci.quantity,
                    "days": days,
                    "rental_start_date": ci.rental_start_date.isoformat() if ci.rental_start_date else None,
                    "rental_end_date": ci.rental_end_date.isoformat() if ci.rental_end_date else None,
                    "delivery_charge": line_del,
                    "security_deposit": line_dep,
                    "line_total": round(line_sub + line_dep + line_del, 2),
                    "image_url": ci.product.images[0].image_url if ci.product.images else None,
                }
            )

    return {
        "items": items_out,
        "summary": {
            "subtotal": round(subtotal, 2),
            "delivery_charge": round(delivery, 2),
            "security_deposit": round(deposit, 2),
            "estimated_total": round(subtotal + delivery + deposit, 2),
        },
    }


@customer_bp.route("/cart", methods=["GET", "POST"])
@role_required(UserRole.CUSTOMER)
def cart():
    user_id = int(get_jwt_identity())
    cart_obj = _get_or_create_cart(user_id)
    if request.method == "GET":
        return jsonify(_serialize_cart(cart_obj))

    data = request.get_json(silent=True) or {}
    item_type = (data.get("item_type") or "").upper()
    qty = max(1, int(data.get("quantity") or 1))

    if item_type == "SERVICE":
        svc = Service.query.get_or_404(data.get("service_id"))
        ci = CartItem(
            cart_id=cart_obj.id,
            item_type="SERVICE",
            service_id=svc.id,
            package_id=data.get("package_id"),
            quantity=qty,
        )
    elif item_type in ("RENTAL", "PURCHASE"):
        prod = RentalProduct.query.get_or_404(data.get("product_id"))
        avail = prod.inventory.available_quantity if prod.inventory else 0
        if qty > avail:
            return jsonify({"error": f"Only {avail} units currently available."}), 400
        start_d = None
        end_d = None
        if item_type == "RENTAL" and data.get("rental_start_date") and data.get("rental_end_date"):
            start_d = datetime.strptime(data["rental_start_date"], "%Y-%m-%d").date()
            end_d = datetime.strptime(data["rental_end_date"], "%Y-%m-%d").date()
        ci = CartItem(
            cart_id=cart_obj.id,
            item_type=item_type,
            product_id=prod.id,
            quantity=qty,
            rental_start_date=start_d,
            rental_end_date=end_d,
        )
    else:
        return jsonify({"error": "Invalid item_type."}), 400

    db.session.add(ci)
    db.session.commit()
    return jsonify(_serialize_cart(cart_obj)), 201


@customer_bp.route("/cart/<int:item_id>", methods=["PUT", "DELETE"])
@role_required(UserRole.CUSTOMER)
def cart_item_update(item_id):
    user_id = int(get_jwt_identity())
    cart_obj = _get_or_create_cart(user_id)
    ci = CartItem.query.filter_by(id=item_id, cart_id=cart_obj.id).first_or_404()
    if request.method == "DELETE":
        db.session.delete(ci)
        db.session.commit()
        return jsonify(_serialize_cart(cart_obj))

    data = request.get_json(silent=True) or {}
    qty = int(data.get("quantity") or 1)
    if qty < 1:
        return jsonify({"error": "Quantity must be at least 1."}), 400
    if ci.product and ci.product.inventory and qty > ci.product.inventory.available_quantity:
        return jsonify({"error": f"Only {ci.product.inventory.available_quantity} units available."}), 400
    ci.quantity = qty
    db.session.commit()
    return jsonify(_serialize_cart(cart_obj))


@customer_bp.route("/wishlist", methods=["GET", "POST"])
@role_required(UserRole.CUSTOMER)
def wishlist():
    user_id = int(get_jwt_identity())
    wl = _get_or_create_wishlist(user_id)
    if request.method == "GET":
        items = []
        for wi in wl.items:
            if wi.item_type == "SERVICE" and wi.service:
                items.append({"id": wi.id, "item_type": "SERVICE", "service": wi.service.to_dict(include_details=False)})
            elif wi.item_type == "PRODUCT" and wi.product:
                items.append({"id": wi.id, "item_type": "PRODUCT", "product": wi.product.to_dict()})
        return jsonify({"items": items})

    data = request.get_json(silent=True) or {}
    item_type = (data.get("item_type") or "").upper()
    if item_type == "SERVICE":
        sid = data.get("service_id")
        Service.query.get_or_404(sid)
        exists = WishlistItem.query.filter_by(wishlist_id=wl.id, item_type="SERVICE", service_id=sid).first()
        if not exists:
            db.session.add(WishlistItem(wishlist_id=wl.id, item_type="SERVICE", service_id=sid))
    elif item_type == "PRODUCT":
        pid = data.get("product_id")
        RentalProduct.query.get_or_404(pid)
        exists = WishlistItem.query.filter_by(wishlist_id=wl.id, item_type="PRODUCT", product_id=pid).first()
        if not exists:
            db.session.add(WishlistItem(wishlist_id=wl.id, item_type="PRODUCT", product_id=pid))
    else:
        return jsonify({"error": "Invalid item_type."}), 400
    db.session.commit()
    return jsonify({"message": "Saved to wishlist."}), 201


@customer_bp.delete("/wishlist/<int:item_id>")
@role_required(UserRole.CUSTOMER)
def remove_wishlist_item(item_id):
    user_id = int(get_jwt_identity())
    wl = _get_or_create_wishlist(user_id)
    wi = WishlistItem.query.filter_by(id=item_id, wishlist_id=wl.id).first_or_404()
    db.session.delete(wi)
    db.session.commit()
    return jsonify({"message": "Removed from wishlist."})


@customer_bp.post("/wishlist/<int:item_id>/move-to-cart")
@role_required(UserRole.CUSTOMER)
def move_wishlist_to_cart(item_id):
    user_id = int(get_jwt_identity())
    wl = _get_or_create_wishlist(user_id)
    wi = WishlistItem.query.filter_by(id=item_id, wishlist_id=wl.id).first_or_404()
    cart_obj = _get_or_create_cart(user_id)
    if wi.item_type == "SERVICE" and wi.service_id:
        db.session.add(CartItem(cart_id=cart_obj.id, item_type="SERVICE", service_id=wi.service_id, quantity=1))
    elif wi.item_type == "PRODUCT" and wi.product_id:
        db.session.add(CartItem(cart_id=cart_obj.id, item_type="RENTAL", product_id=wi.product_id, quantity=1))
    db.session.delete(wi)
    db.session.commit()
    return jsonify({"message": "Moved to cart."})


# --- Bookings ---
@customer_bp.route("/bookings", methods=["GET", "POST"])
@role_required(UserRole.CUSTOMER)
def bookings():
    user_id = int(get_jwt_identity())
    expire_stale_bookings()
    if request.method == "GET":
        status = request.args.get("status")
        q = Booking.query.filter_by(customer_id=user_id)
        if status:
            q = q.filter_by(status=status.upper())
        rows = q.order_by(Booking.created_at.desc()).all()
        return jsonify({"bookings": [b.to_dict() for b in rows]})

    data = request.get_json(silent=True) or {}
    res, code = create_booking_transaction(user_id, data)
    return jsonify(res), code


@customer_bp.get("/bookings/<int:booking_id>")
@role_required(UserRole.CUSTOMER)
def booking_detail(booking_id):
    user_id = int(get_jwt_identity())
    b = Booking.query.filter_by(id=booking_id, customer_id=user_id).first_or_404()
    return jsonify({"booking": b.to_dict(include_history=True)})


@customer_bp.post("/bookings/<int:booking_id>/cancel")
@role_required(UserRole.CUSTOMER)
def cancel_booking(booking_id):
    user_id = int(get_jwt_identity())
    b = Booking.query.filter_by(id=booking_id, customer_id=user_id).first_or_404()
    data = request.get_json(silent=True) or {}
    reason = (data.get("reason") or "Cancelled by customer").strip()

    ok, err = transition_booking_status(b, BookingStatus.CANCELLED, user_id, note=reason)
    if not ok:
        return jsonify({"error": err}), 400

    notify_user(
        b.vendor.user_id,
        "Booking Cancelled",
        f"Booking {b.booking_code} was cancelled by the customer.",
        "BOOKING",
        "/vendor/bookings",
    )
    db.session.commit()
    return jsonify({"booking": b.to_dict(include_history=True)})


# --- Payments ---
@customer_bp.get("/payments")
@role_required(UserRole.CUSTOMER)
def list_payments():
    user_id = int(get_jwt_identity())
    rows = Payment.query.filter_by(user_id=user_id).order_by(Payment.created_at.desc()).all()
    return jsonify(
        {
            "payments": [p.to_dict() for p in rows],
            "gateway": get_payment_gateway_status(),
        }
    )


@customer_bp.post("/payments/create-order")
@role_required(UserRole.CUSTOMER)
def payment_create_order():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    booking = Booking.query.filter_by(id=data.get("booking_id"), customer_id=user_id).first_or_404()
    amount = float(data.get("amount") or (booking.total_amount - booking.paid_amount))
    payment_type = (data.get("payment_type") or "FULL").upper()
    res, code = create_payment_order(booking, user_id, amount, payment_type)
    return jsonify(res), code


@customer_bp.post("/payments/verify")
@role_required(UserRole.CUSTOMER)
def payment_verify():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    payment = Payment.query.filter_by(id=data.get("payment_id"), user_id=user_id).first_or_404()
    res, code = verify_razorpay_payment(
        payment,
        data.get("razorpay_order_id", ""),
        data.get("razorpay_payment_id", ""),
        data.get("razorpay_signature", ""),
    )
    return jsonify(res), code


# --- Reviews ---
@customer_bp.route("/reviews", methods=["GET", "POST"])
@role_required(UserRole.CUSTOMER)
def reviews():
    user_id = int(get_jwt_identity())
    if request.method == "GET":
        rows = Review.query.filter_by(customer_id=user_id).order_by(Review.created_at.desc()).all()
        return jsonify({"reviews": [r.to_dict() for r in rows]})

    data = request.get_json(silent=True) or {}
    booking = Booking.query.filter_by(id=data.get("booking_id"), customer_id=user_id).first_or_404()
    if booking.status != BookingStatus.COMPLETED:
        return jsonify({"error": "Only completed bookings can be reviewed."}), 400

    existing = Review.query.filter_by(booking_id=booking.id, customer_id=user_id).first()
    if existing:
        return jsonify({"error": "You have already reviewed this booking."}), 409

    rating = int(data.get("rating") or 0)
    comment = (data.get("comment") or "").strip()
    if rating < 1 or rating > 5 or not comment:
        return jsonify({"error": "Rating (1-5) and review comment are required."}), 400

    first_item = booking.items[0] if booking.items else None
    review = Review(
        booking_id=booking.id,
        customer_id=user_id,
        vendor_id=booking.vendor_id,
        service_id=first_item.service_id if first_item else None,
        product_id=first_item.product_id if first_item else None,
        rating=rating,
        comment=comment,
    )
    db.session.add(review)
    db.session.flush()

    # Recompute vendor, service, product ratings from actual DB reviews
    _recompute_ratings(booking.vendor_id, review.service_id, review.product_id)

    notify_user(
        booking.vendor.user_id,
        "New Customer Review",
        f"You received a {rating}-star review for booking {booking.booking_code}.",
        "REVIEW",
        "/vendor/reviews",
    )
    db.session.commit()
    return jsonify({"review": review.to_dict()}), 201


def _recompute_ratings(vendor_id, service_id, product_id):
    from app.models import VendorProfile

    v_reviews = Review.query.filter_by(vendor_id=vendor_id, is_hidden=False).all()
    vendor = VendorProfile.query.get(vendor_id)
    if vendor:
        vendor.total_reviews = len(v_reviews)
        vendor.avg_rating = sum(r.rating for r in v_reviews) / len(v_reviews) if v_reviews else 0.0

    if service_id:
        s_reviews = Review.query.filter_by(service_id=service_id, is_hidden=False).all()
        svc = Service.query.get(service_id)
        if svc:
            svc.total_reviews = len(s_reviews)
            svc.avg_rating = sum(r.rating for r in s_reviews) / len(s_reviews) if s_reviews else 0.0

    if product_id:
        p_reviews = Review.query.filter_by(product_id=product_id, is_hidden=False).all()
        prod = RentalProduct.query.get(product_id)
        if prod:
            prod.total_reviews = len(p_reviews)
            prod.avg_rating = sum(r.rating for r in p_reviews) / len(p_reviews) if p_reviews else 0.0


@customer_bp.post("/reviews/<int:review_id>/report")
@role_required(UserRole.CUSTOMER)
def report_review(review_id):
    review = Review.query.get_or_404(review_id)
    data = request.get_json(silent=True) or {}
    review.is_reported = True
    review.report_reason = (data.get("reason") or "Reported by user").strip()
    db.session.commit()
    return jsonify({"message": "Review reported for admin moderation."})


# --- Notifications ---
@customer_bp.get("/notifications")
@role_required(UserRole.CUSTOMER)
def notifications():
    user_id = int(get_jwt_identity())
    rows = Notification.query.filter_by(user_id=user_id).order_by(Notification.created_at.desc()).all()
    return jsonify({"notifications": [n.to_dict() for n in rows]})


@customer_bp.post("/notifications/<int:notif_id>/read")
@role_required(UserRole.CUSTOMER)
def mark_notification_read(notif_id):
    user_id = int(get_jwt_identity())
    n = Notification.query.filter_by(id=notif_id, user_id=user_id).first_or_404()
    n.is_read = True
    db.session.commit()
    return jsonify({"notification": n.to_dict()})


@customer_bp.post("/notifications/read-all")
@role_required(UserRole.CUSTOMER)
def mark_all_read():
    user_id = int(get_jwt_identity())
    Notification.query.filter_by(user_id=user_id, is_read=False).update({"is_read": True})
    db.session.commit()
    return jsonify({"message": "All notifications marked as read."})
