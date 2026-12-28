from datetime import datetime
from flask import Blueprint, jsonify, request
from sqlalchemy import or_

from app.models import (
    EVENT_TYPES,
    RentalCategory,
    RentalProduct,
    Review,
    Service,
    ServiceCategory,
    VendorProfile,
    VendorStatus,
)

public_bp = Blueprint("public", __name__, url_prefix="/api/public")


@public_bp.get("/categories")
def get_categories():
    service_cats = ServiceCategory.query.filter_by(is_active=True).order_by(ServiceCategory.name).all()
    rental_cats = RentalCategory.query.filter_by(is_active=True).order_by(RentalCategory.name).all()
    return jsonify(
        {
            "event_types": EVENT_TYPES,
            "service_categories": [c.to_dict() for c in service_cats],
            "rental_categories": [c.to_dict() for c in rental_cats],
        }
    )


@public_bp.get("/landing")
def landing_data():
    service_cats = ServiceCategory.query.filter_by(is_active=True).limit(12).all()
    rental_cats = RentalCategory.query.filter_by(is_active=True).limit(10).all()
    featured_vendors = (
        VendorProfile.query.filter_by(status=VendorStatus.APPROVED)
        .order_by(VendorProfile.avg_rating.desc(), VendorProfile.total_reviews.desc())
        .limit(6)
        .all()
    )
    popular_services = (
        Service.query.join(VendorProfile)
        .filter(VendorProfile.status == VendorStatus.APPROVED, Service.is_active.is_(True))
        .order_by(Service.booking_count.desc(), Service.avg_rating.desc())
        .limit(6)
        .all()
    )
    popular_products = (
        RentalProduct.query.join(VendorProfile)
        .filter(VendorProfile.status == VendorStatus.APPROVED, RentalProduct.is_active.is_(True))
        .order_by(RentalProduct.booking_count.desc(), RentalProduct.avg_rating.desc())
        .limit(6)
        .all()
    )
    return jsonify(
        {
            "event_types": EVENT_TYPES,
            "service_categories": [c.to_dict() for c in service_cats],
            "rental_categories": [c.to_dict() for c in rental_cats],
            "featured_vendors": [v.to_dict() for v in featured_vendors],
            "popular_services": [s.to_dict(include_details=False) for s in popular_services],
            "popular_products": [p.to_dict() for p in popular_products],
        }
    )


@public_bp.get("/services")
def search_services():
    q = (request.args.get("q") or "").strip()
    event_type = (request.args.get("event_type") or "").strip()
    category_id = request.args.get("category_id", type=int)
    city = (request.args.get("city") or "").strip()
    pincode = (request.args.get("pincode") or "").strip()
    min_price = request.args.get("min_price", type=float)
    max_price = request.args.get("max_price", type=float)
    min_rating = request.args.get("min_rating", type=float)
    verified_only = request.args.get("verified_only", "false").lower() == "true"
    available_only = request.args.get("available_only", "false").lower() == "true"
    sort = (request.args.get("sort") or "popular").lower()

    query = Service.query.join(VendorProfile).filter(
        VendorProfile.status == VendorStatus.APPROVED,
        Service.is_active.is_(True),
    )

    if q:
        like_q = f"%{q}%"
        query = query.filter(
            or_(
                Service.name.ilike(like_q),
                Service.description.ilike(like_q),
                VendorProfile.business_name.ilike(like_q),
                Service.city.ilike(like_q),
            )
        )
    if category_id:
        query = query.filter(Service.category_id == category_id)
    if city:
        query = query.filter(Service.city.ilike(f"%{city}%"))
    if pincode:
        query = query.filter(Service.pincode == pincode)
    if min_price is not None:
        query = query.filter(Service.starting_price >= min_price)
    if max_price is not None:
        query = query.filter(Service.starting_price <= max_price)
    if min_rating is not None:
        query = query.filter(Service.avg_rating >= min_rating)
    if verified_only:
        query = query.filter(VendorProfile.status == VendorStatus.APPROVED)
    if available_only:
        query = query.filter(Service.is_available.is_(True))

    if sort == "price_asc":
        query = query.order_by(Service.starting_price.asc())
    elif sort == "price_desc":
        query = query.order_by(Service.starting_price.desc())
    elif sort == "rating":
        query = query.order_by(Service.avg_rating.desc())
    elif sort == "newest":
        query = query.order_by(Service.created_at.desc())
    else:
        query = query.order_by(Service.booking_count.desc(), Service.avg_rating.desc())

    items = query.all()
    if event_type:
        items = [s for s in items if not s.event_types_json or event_type in s.event_types_json]

    return jsonify({"services": [s.to_dict(include_details=False) for s in items], "total": len(items)})


@public_bp.get("/services/<int:service_id>")
def service_detail(service_id):
    service = Service.query.get_or_404(service_id)
    if not service.is_active or service.vendor.status != VendorStatus.APPROVED:
        return jsonify({"error": "Service not found."}), 404
    reviews = (
        Review.query.filter_by(service_id=service.id, is_hidden=False)
        .order_by(Review.created_at.desc())
        .all()
    )
    return jsonify(
        {
            "service": service.to_dict(include_details=True),
            "vendor": service.vendor.to_dict(),
            "reviews": [r.to_dict() for r in reviews],
        }
    )


@public_bp.get("/products")
def search_products():
    q = (request.args.get("q") or "").strip()
    category_id = request.args.get("category_id", type=int)
    city = (request.args.get("city") or "").strip()
    pincode = (request.args.get("pincode") or "").strip()
    min_price = request.args.get("min_price", type=float)
    max_price = request.args.get("max_price", type=float)
    min_rating = request.args.get("min_rating", type=float)
    buyable_only = request.args.get("buyable_only", "false").lower() == "true"
    sort = (request.args.get("sort") or "popular").lower()

    query = RentalProduct.query.join(VendorProfile).filter(
        VendorProfile.status == VendorStatus.APPROVED,
        RentalProduct.is_active.is_(True),
    )

    if q:
        like_q = f"%{q}%"
        query = query.filter(
            or_(
                RentalProduct.name.ilike(like_q),
                RentalProduct.description.ilike(like_q),
                VendorProfile.business_name.ilike(like_q),
                RentalProduct.city.ilike(like_q),
            )
        )
    if category_id:
        query = query.filter(RentalProduct.category_id == category_id)
    if city:
        query = query.filter(RentalProduct.city.ilike(f"%{city}%"))
    if pincode:
        query = query.filter(RentalProduct.pincode == pincode)
    if min_price is not None:
        query = query.filter(RentalProduct.rental_price >= min_price)
    if max_price is not None:
        query = query.filter(RentalProduct.rental_price <= max_price)
    if min_rating is not None:
        query = query.filter(RentalProduct.avg_rating >= min_rating)
    if buyable_only:
        query = query.filter(RentalProduct.purchase_price.isnot(None))

    if sort == "price_asc":
        query = query.order_by(RentalProduct.rental_price.asc())
    elif sort == "price_desc":
        query = query.order_by(RentalProduct.rental_price.desc())
    elif sort == "rating":
        query = query.order_by(RentalProduct.avg_rating.desc())
    elif sort == "newest":
        query = query.order_by(RentalProduct.created_at.desc())
    else:
        query = query.order_by(RentalProduct.booking_count.desc(), RentalProduct.avg_rating.desc())

    products = query.all()
    return jsonify({"products": [p.to_dict() for p in products], "total": len(products)})


@public_bp.get("/products/<int:product_id>")
def product_detail(product_id):
    product = RentalProduct.query.get_or_404(product_id)
    if not product.is_active or product.vendor.status != VendorStatus.APPROVED:
        return jsonify({"error": "Product not found."}), 404
    reviews = (
        Review.query.filter_by(product_id=product.id, is_hidden=False)
        .order_by(Review.created_at.desc())
        .all()
    )
    return jsonify(
        {
            "product": product.to_dict(),
            "vendor": product.vendor.to_dict(),
            "reviews": [r.to_dict() for r in reviews],
        }
    )


@public_bp.post("/products/<int:product_id>/check-availability")
def check_product_availability(product_id):
    product = RentalProduct.query.get_or_404(product_id)
    data = request.get_json(silent=True) or {}
    mode = (data.get("mode") or "RENTAL").upper()
    qty = int(data.get("quantity") or 1)
    avail = product.inventory.available_quantity if product.inventory else 0

    if qty < 1:
        return jsonify({"available": False, "error": "Quantity must be at least 1."}), 400
    if qty > avail:
        return jsonify({"available": False, "available_quantity": avail, "error": f"Only {avail} units available."}), 200

    if mode == "PURCHASE":
        if product.purchase_price is None:
            return jsonify({"available": False, "error": "This item is only available for rent."}), 400
        subtotal = round(product.purchase_price * qty, 2)
        deposit = 0.0
        days = 1
    else:
        try:
            start = datetime.strptime(data["start_date"], "%Y-%m-%d").date()
            end = datetime.strptime(data["end_date"], "%Y-%m-%d").date()
        except (KeyError, ValueError, TypeError):
            return jsonify({"available": False, "error": "Valid start_date and end_date are required."}), 400
        if end < start:
            return jsonify({"available": False, "error": "End date cannot be before start date."}), 400
        days = (end - start).days + 1
        if days < product.min_rental_days or days > product.max_rental_days:
            return (
                jsonify(
                    {
                        "available": False,
                        "error": f"Rental duration must be between {product.min_rental_days} and {product.max_rental_days} days.",
                    }
                ),
                200,
            )
        subtotal = round(product.rental_price * qty * days, 2)
        deposit = round(product.security_deposit * qty, 2)

    delivery = round(product.delivery_charge, 2)
    return jsonify(
        {
            "available": True,
            "available_quantity": avail,
            "days": days,
            "subtotal": subtotal,
            "security_deposit": deposit,
            "delivery_charge": delivery,
            "estimated_total": round(subtotal + deposit + delivery, 2),
        }
    )


@public_bp.get("/compare")
def compare_services():
    ids_raw = request.args.get("service_ids", "")
    ids = [int(x) for x in ids_raw.split(",") if x.strip().isdigit()][:4]
    services = (
        Service.query.join(VendorProfile)
        .filter(Service.id.in_(ids), VendorProfile.status == VendorStatus.APPROVED, Service.is_active.is_(True))
        .all()
        if ids
        else []
    )
    return jsonify({"services": [s.to_dict(include_details=True) for s in services]})


@public_bp.get("/vendors/<int:vendor_id>")
def public_vendor_profile(vendor_id):
    vendor = VendorProfile.query.get_or_404(vendor_id)
    if vendor.status != VendorStatus.APPROVED:
        return jsonify({"error": "Vendor not found."}), 404
    services = Service.query.filter_by(vendor_id=vendor.id, is_active=True).all()
    products = RentalProduct.query.filter_by(vendor_id=vendor.id, is_active=True).all()
    reviews = (
        Review.query.filter_by(vendor_id=vendor.id, is_hidden=False)
        .order_by(Review.created_at.desc())
        .limit(20)
        .all()
    )
    return jsonify(
        {
            "vendor": vendor.to_dict(),
            "services": [s.to_dict(include_details=False) for s in services],
            "products": [p.to_dict() for p in products],
            "reviews": [r.to_dict() for r in reviews],
        }
    )
