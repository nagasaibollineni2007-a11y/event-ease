from datetime import datetime, timedelta, timezone
import uuid
from flask import current_app

from app.extensions import db
from app.models import (
    Availability,
    Booking,
    BookingItem,
    BookingStatus,
    BookingStatusHistory,
    Inventory,
    RentalProduct,
    Service,
    ServicePackage,
    VendorProfile,
    VendorStatus,
)
from app.services.notification_service import notify_user


def generate_booking_code() -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    suffix = uuid.uuid4().hex[:6].upper()
    return f"EE-{stamp}-{suffix}"


def expire_stale_bookings():
    """Marks PENDING or ACCEPTED bookings past expires_at as EXPIRED and releases reserved inventory."""
    now = datetime.now(timezone.utc)
    stale = Booking.query.filter(
        Booking.status.in_([BookingStatus.PENDING, BookingStatus.ACCEPTED]),
        Booking.expires_at.isnot(None),
        Booking.expires_at < now,
    ).all()

    count = 0
    for booking in stale:
        old_status = booking.status
        booking.status = BookingStatus.EXPIRED
        _release_booking_inventory(booking)
        db.session.add(
            BookingStatusHistory(
                booking_id=booking.id,
                from_status=old_status,
                to_status=BookingStatus.EXPIRED,
                note="Booking request expired automatically.",
            )
        )
        notify_user(
            booking.customer_id,
            "Booking Expired",
            f"Your booking request {booking.booking_code} expired without confirmation.",
            "BOOKING",
            f"/customer/bookings/{booking.id}",
        )
        count += 1
    if count:
        db.session.commit()
    return count


def _release_booking_inventory(booking: Booking):
    for item in booking.items:
        if item.product_id and item.item_type in ("RENTAL", "PURCHASE"):
            inv = Inventory.query.filter_by(product_id=item.product_id).first()
            if inv:
                release_qty = min(item.quantity, inv.reserved_quantity)
                inv.reserved_quantity -= release_qty
                inv.available_quantity += release_qty


def _check_vendor_date_available(vendor_id: int, event_date) -> tuple[bool, str | None]:
    blocked = Availability.query.filter_by(
        vendor_id=vendor_id, date=event_date, is_available=False
    ).first()
    if blocked:
        return False, blocked.reason or "Vendor is unavailable on the selected date."

    # Prevent double booking for confirmed/in-progress service bookings on same date
    existing = Booking.query.filter(
        Booking.vendor_id == vendor_id,
        Booking.event_date == event_date,
        Booking.booking_type.in_(["SERVICE", "MIXED"]),
        Booking.status.in_([BookingStatus.CONFIRMED, BookingStatus.IN_PROGRESS]),
    ).first()
    if existing:
        return False, "Vendor already has a confirmed booking on this date."

    return True, None


def create_booking_transaction(customer_id: int, payload: dict):
    """
    Creates a booking inside an atomic transaction with availability and inventory checks.
    Supports both INSTANT and REQUEST booking methods.
    """
    vendor_id = payload.get("vendor_id")
    vendor = VendorProfile.query.get(vendor_id)
    if not vendor or vendor.status != VendorStatus.APPROVED:
        return {"ok": False, "error": "Selected vendor is not approved or unavailable."}, 400

    event_type = (payload.get("event_type") or "").strip()
    event_location = (payload.get("event_location") or "").strip()
    if not event_type or not event_location:
        return {"ok": False, "error": "Event type and event location are required."}, 400

    try:
        event_date = datetime.strptime(payload["event_date"], "%Y-%m-%d").date()
    except (KeyError, ValueError, TypeError):
        return {"ok": False, "error": "Valid event_date (YYYY-MM-DD) is required."}, 400

    rental_start = None
    rental_end = None
    rental_days = 1
    if payload.get("rental_start_date") and payload.get("rental_end_date"):
        try:
            rental_start = datetime.strptime(payload["rental_start_date"], "%Y-%m-%d").date()
            rental_end = datetime.strptime(payload["rental_end_date"], "%Y-%m-%d").date()
        except ValueError:
            return {"ok": False, "error": "Invalid rental start or end date."}, 400
        if rental_end < rental_start:
            return {"ok": False, "error": "Rental end date cannot be before start date."}, 400
        rental_days = max(1, (rental_end - rental_start).days + 1)

    items_input = payload.get("items") or []
    if not items_input:
        return {"ok": False, "error": "At least one service or product item is required."}, 400

    guest_count = int(payload.get("guest_count") or 50)
    if guest_count < 1:
        return {"ok": False, "error": "Guest count must be at least 1."}, 400

    # Check vendor date availability
    date_ok, date_err = _check_vendor_date_available(vendor.id, event_date)
    if not date_ok:
        return {"ok": False, "error": date_err}, 409

    subtotal = 0.0
    delivery_total = 0.0
    deposit_total = 0.0
    booking_items = []
    has_service = False
    has_rental = False
    instant_eligible = vendor.instant_booking_enabled

    try:
        for entry in items_input:
            item_type = (entry.get("item_type") or "").upper()
            qty = int(entry.get("quantity") or 1)
            if qty < 1:
                return {"ok": False, "error": "Item quantity must be at least 1."}, 400

            if item_type == "SERVICE":
                has_service = True
                service = Service.query.get(entry.get("service_id"))
                if not service or service.vendor_id != vendor.id or not service.is_active or not service.is_available:
                    return {"ok": False, "error": "Selected service is unavailable."}, 400
                if not service.instant_booking:
                    instant_eligible = False

                unit_price = service.starting_price
                title = service.name
                pkg_id = entry.get("package_id")
                if pkg_id:
                    pkg = ServicePackage.query.get(pkg_id)
                    if not pkg or pkg.service_id != service.id:
                        return {"ok": False, "error": "Invalid service package selected."}, 400
                    unit_price = pkg.price
                    title = f"{service.name} ({pkg.name})"

                line_total = round(unit_price * qty, 2)
                subtotal += line_total
                booking_items.append(
                    BookingItem(
                        item_type="SERVICE",
                        service_id=service.id,
                        package_id=pkg_id,
                        title=title,
                        quantity=qty,
                        rental_days=1,
                        unit_price=unit_price,
                        security_deposit=0.0,
                        delivery_charge=0.0,
                        total_price=line_total,
                    )
                )

            elif item_type in ("RENTAL", "PURCHASE"):
                has_rental = True
                product = RentalProduct.query.get(entry.get("product_id"))
                if not product or product.vendor_id != vendor.id or not product.is_active:
                    return {"ok": False, "error": "Selected product is unavailable."}, 400
                if not product.instant_booking:
                    instant_eligible = False

                # Lock inventory row when supported by backend DB
                inv_query = Inventory.query.filter_by(product_id=product.id)
                if db.engine.dialect.name != "sqlite":
                    inv_query = inv_query.with_for_update()
                inv = inv_query.first()

                if not inv or inv.available_quantity < qty:
                    db.session.rollback()
                    avail = inv.available_quantity if inv else 0
                    return {
                        "ok": False,
                        "error": f"Insufficient inventory for '{product.name}'. Available: {avail}.",
                    }, 409

                if item_type == "PURCHASE":
                    if product.purchase_price is None:
                        db.session.rollback()
                        return {
                            "ok": False,
                            "error": f"'{product.name}' is available for rent only.",
                        }, 400
                    unit_price = product.purchase_price
                    days = 1
                    deposit = 0.0
                else:
                    if rental_days < product.min_rental_days or rental_days > product.max_rental_days:
                        db.session.rollback()
                        return {
                            "ok": False,
                            "error": f"'{product.name}' rental duration must be between {product.min_rental_days} and {product.max_rental_days} days.",
                        }, 400
                    unit_price = product.rental_price
                    days = rental_days
                    deposit = round(product.security_deposit * qty, 2)

                delivery = round(product.delivery_charge, 2)
                line_sub = round(unit_price * qty * days, 2)
                line_total = round(line_sub + deposit + delivery, 2)

                # Atomically reserve inventory
                inv.available_quantity -= qty
                inv.reserved_quantity += qty

                subtotal += line_sub
                deposit_total += deposit
                delivery_total += delivery

                booking_items.append(
                    BookingItem(
                        item_type=item_type,
                        product_id=product.id,
                        title=product.name,
                        quantity=qty,
                        rental_days=days,
                        unit_price=unit_price,
                        security_deposit=deposit,
                        delivery_charge=delivery,
                        total_price=line_total,
                    )
                )
            else:
                db.session.rollback()
                return {"ok": False, "error": "Invalid booking item_type."}, 400

        booking_type = "MIXED" if (has_service and has_rental) else ("SERVICE" if has_service else "RENTAL")
        requested_method = (payload.get("booking_method") or "REQUEST").upper()
        use_instant = requested_method == "INSTANT" and instant_eligible
        initial_status = BookingStatus.CONFIRMED if use_instant else BookingStatus.PENDING
        expiry_hours = current_app.config.get("BOOKING_REQUEST_EXPIRY_HOURS", 48)

        booking = Booking(
            booking_code=generate_booking_code(),
            customer_id=customer_id,
            vendor_id=vendor.id,
            event_id=payload.get("event_id"),
            booking_type=booking_type,
            event_type=event_type,
            event_date=event_date,
            rental_start_date=rental_start,
            rental_end_date=rental_end,
            event_location=event_location,
            guest_count=guest_count,
            special_instructions=payload.get("special_instructions"),
            booking_method="INSTANT" if use_instant else "REQUEST",
            status=initial_status,
            subtotal=round(subtotal, 2),
            delivery_charge=round(delivery_total, 2),
            security_deposit=round(deposit_total, 2),
            total_amount=round(subtotal + delivery_total + deposit_total, 2),
            paid_amount=0.0,
            expires_at=None if use_instant else datetime.now(timezone.utc) + timedelta(hours=expiry_hours),
        )
        db.session.add(booking)
        db.session.flush()

        for bi in booking_items:
            bi.booking_id = booking.id
            db.session.add(bi)

        db.session.add(
            BookingStatusHistory(
                booking_id=booking.id,
                from_status=None,
                to_status=initial_status,
                changed_by_user_id=customer_id,
                note="Instant booking confirmed." if use_instant else "Booking request submitted.",
            )
        )

        # Increment booking counts
        for bi in booking_items:
            if bi.service_id:
                svc = Service.query.get(bi.service_id)
                if svc:
                    svc.booking_count += 1
            if bi.product_id:
                prod = RentalProduct.query.get(bi.product_id)
                if prod:
                    prod.booking_count += 1

        notify_user(
            vendor.user_id,
            "New Booking Received" if use_instant else "New Booking Request",
            f"Booking {booking.booking_code} for {event_type} on {event_date.isoformat()}.",
            "BOOKING",
            f"/vendor/bookings",
            send_email_copy=True,
        )
        notify_user(
            customer_id,
            "Booking Confirmed" if use_instant else "Booking Request Submitted",
            f"Your booking {booking.booking_code} is {initial_status}.",
            "BOOKING",
            f"/customer/bookings/{booking.id}",
        )

        db.session.commit()
        return {"ok": True, "booking": booking.to_dict(include_history=True)}, 201
    except Exception as exc:
        db.session.rollback()
        return {"ok": False, "error": f"Booking failed: {str(exc)}"}, 500


def transition_booking_status(
    booking: Booking, new_status: str, actor_user_id: int, note: str | None = None
):
    allowed = BookingStatus.VALID_TRANSITIONS.get(booking.status, set())
    if new_status not in allowed:
        return (
            False,
            f"Invalid status transition from {booking.status} to {new_status}.",
        )

    old_status = booking.status
    booking.status = new_status
    if new_status in (BookingStatus.REJECTED, BookingStatus.CANCELLED):
        _release_booking_inventory(booking)
        if new_status == BookingStatus.CANCELLED and note:
            booking.cancellation_reason = note

    db.session.add(
        BookingStatusHistory(
            booking_id=booking.id,
            from_status=old_status,
            to_status=new_status,
            changed_by_user_id=actor_user_id,
            note=note,
        )
    )
    return True, None
