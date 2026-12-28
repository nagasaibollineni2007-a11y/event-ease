import json
import urllib.error
import urllib.request
from flask import Blueprint, current_app, jsonify, request
from sqlalchemy import or_

from app.models import (
    EVENT_TYPES,
    RentalCategory,
    RentalProduct,
    Service,
    ServiceCategory,
    VendorProfile,
    VendorStatus,
)

ai_bp = Blueprint("ai", __name__, url_prefix="/api/ai")


def _search_marketplace_context(query_text: str):
    tokens = [w.strip() for w in query_text.lower().split() if len(w.strip()) >= 3]
    services = []
    products = []

    if tokens:
        svc_filters = [
            or_(
                Service.name.ilike(f"%{t}%"),
                Service.description.ilike(f"%{t}%"),
                Service.city.ilike(f"%{t}%"),
            )
            for t in tokens[:4]
        ]
        services = (
            Service.query.join(VendorProfile)
            .filter(
                VendorProfile.status == VendorStatus.APPROVED,
                Service.is_active.is_(True),
                or_(*svc_filters),
            )
            .limit(4)
            .all()
        )

        prod_filters = [
            or_(
                RentalProduct.name.ilike(f"%{t}%"),
                RentalProduct.description.ilike(f"%{t}%"),
                RentalProduct.city.ilike(f"%{t}%"),
            )
            for t in tokens[:4]
        ]
        products = (
            RentalProduct.query.join(VendorProfile)
            .filter(
                VendorProfile.status == VendorStatus.APPROVED,
                RentalProduct.is_active.is_(True),
                or_(*prod_filters),
            )
            .limit(4)
            .all()
        )

    return services, products


@ai_bp.get("/status")
def ai_status():
    key = current_app.config.get("GEMINI_API_KEY", "")
    return jsonify(
        {
            "ai_configured": bool(key),
            "mode": "GEMINI_AI" if key else "RULE_BASED_FALLBACK",
            "model": current_app.config.get("GEMINI_MODEL", "gemini-2.0-flash") if key else None,
        }
    )


@ai_bp.post("/query")
def query_assistant():
    data = request.get_json(silent=True) or {}
    user_query = (data.get("query") or "").strip()
    if not user_query:
        return jsonify({"error": "Please enter a question or query."}), 400

    services, products = _search_marketplace_context(user_query)
    suggestions = {
        "services": [
            {
                "id": s.id,
                "name": s.name,
                "vendor_name": s.vendor.business_name if s.vendor else None,
                "price": s.starting_price,
                "city": s.city,
            }
            for s in services
        ],
        "products": [
            {
                "id": p.id,
                "name": p.name,
                "rental_price": p.rental_price,
                "available_quantity": p.inventory.available_quantity if p.inventory else 0,
                "city": p.city,
            }
            for p in products
        ],
    }

    api_key = current_app.config.get("GEMINI_API_KEY", "")
    model = current_app.config.get("GEMINI_MODEL", "gemini-2.0-flash")

    if api_key:
        svc_cats = [c.name for c in ServiceCategory.query.limit(20).all()]
        rent_cats = [c.name for c in RentalCategory.query.limit(15).all()]
        system_context = (
            "You are Event Ease Assistant, a helpful marketplace guide for EVENT EASE "
            "(an event services & equipment rental marketplace in India). "
            f"Supported event types: {', '.join(EVENT_TYPES)}. "
            f"Service categories: {', '.join(svc_cats)}. "
            f"Rental categories: {', '.join(rent_cats)}. "
            f"Matching services in DB: {json.dumps(suggestions['services'])}. "
            f"Matching rental products in DB: {json.dumps(suggestions['products'])}. "
            "Answer concisely and accurately using INR (₹) for pricing."
        )
        payload = json.dumps(
            {
                "contents": [
                    {
                        "parts": [
                            {"text": f"{system_context}\n\nUser Question: {user_query}"}
                        ]
                    }
                ]
            }
        ).encode("utf-8")

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                result = json.loads(resp.read().decode("utf-8"))
            answer = (
                result.get("candidates", [{}])[0]
                .get("content", {})
                .get("parts", [{}])[0]
                .get("text", "")
                .strip()
            )
            if answer:
                return jsonify(
                    {
                        "mode": "GEMINI_AI",
                        "answer": answer,
                        "suggestions": suggestions,
                    }
                )
        except Exception:
            pass  # Fall through cleanly to rule-based fallback if external API fails

    # Clearly labelled non-AI rule-based fallback
    q_lower = user_query.lower()
    parts = []
    if services or products:
        parts.append("Here are matching listings from the Event Ease marketplace:")
        for s in services:
            parts.append(f"• Service: {s.name} by {s.vendor.business_name if s.vendor else 'Vendor'} — ₹{s.starting_price:,.0f} ({s.city})")
        for p in products:
            avail = p.inventory.available_quantity if p.inventory else 0
            parts.append(f"• Rental: {p.name} — ₹{p.rental_price:,.0f}/day (In stock: {avail}, {p.city})")
    elif any(k in q_lower for k in ("vendor", "sell", "edit", "price", "cost", "inventory")):
        parts.append(
            "Vendor Guide: Approved vendors can edit service prices, packages, rental rates, security deposits, "
            "delivery charges, and stock quantities from the Vendor Dashboard -> My Services / My Rental Products. "
            "You can also open any booking in Booking Management to edit/save booking details."
        )
    elif any(k in q_lower for k in ("book", "cancel", "refund", "pay")):
        parts.append(
            "Booking & Payment Guide: Instant bookings confirm automatically when vendor availability is open. "
            "Request-based bookings are reviewed by the vendor within 48 hours. You can view or cancel active bookings in My Bookings."
        )
    else:
        parts.append(
            "I can help you find event services (Catering, Decoration, Photography, Halls, etc.), "
            "check Rent & Buy equipment (Chairs, Speakers, Generators), or answer booking and vendor questions. "
            "Try asking about a specific service, equipment, or city (e.g., 'catering in Hyderabad' or 'chairs')."
        )

    return jsonify(
        {
            "mode": "RULE_BASED_FALLBACK",
            "notice": "Live AI (GEMINI_API_KEY) is not configured on the server. Showing smart database-backed assistance.",
            "answer": "\n".join(parts),
            "suggestions": suggestions,
        }
    )
