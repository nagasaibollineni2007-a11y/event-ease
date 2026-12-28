from flask import Blueprint, jsonify

docs_bp = Blueprint("docs", __name__, url_prefix="/api/docs")


@docs_bp.get("")
def api_docs():
    return jsonify(
        {
            "name": "EVENT EASE REST API",
            "version": "1.0.0",
            "description": "One Platform for Every Event Need — Marketplace, Rental & Buy, Event Planner, Booking & Admin APIs.",
            "auth": "Bearer JWT (Authorization: Bearer <access_token>)",
            "endpoints": {
                "auth": [
                    "POST /api/auth/register/customer",
                    "POST /api/auth/register/vendor",
                    "POST /api/auth/verify-otp",
                    "POST /api/auth/resend-otp",
                    "POST /api/auth/login",
                    "POST /api/auth/refresh",
                    "POST /api/auth/forgot-password",
                    "POST /api/auth/reset-password",
                    "POST /api/auth/change-password",
                    "GET  /api/auth/me",
                    "POST /api/auth/upload",
                ],
                "public": [
                    "GET  /api/public/landing",
                    "GET  /api/public/categories",
                    "GET  /api/public/services",
                    "GET  /api/public/services/<id>",
                    "GET  /api/public/products",
                    "GET  /api/public/products/<id>",
                    "POST /api/public/products/<id>/check-availability",
                    "GET  /api/public/compare?service_ids=1,2",
                    "GET  /api/public/vendors/<id>",
                ],
                "customer": [
                    "GET  /api/customer/overview",
                    "GET/PUT /api/customer/profile",
                    "GET/POST/DELETE /api/customer/addresses",
                    "GET/POST/PUT/DELETE /api/customer/events",
                    "GET/POST/PUT/DELETE /api/customer/cart",
                    "GET/POST/DELETE /api/customer/wishlist",
                    "GET/POST /api/customer/bookings",
                    "POST /api/customer/bookings/<id>/cancel",
                    "GET/POST /api/customer/payments/*",
                    "GET/POST /api/customer/reviews",
                    "GET/POST /api/customer/notifications/*",
                ],
                "vendor": [
                    "GET  /api/vendor/overview",
                    "GET/PUT /api/vendor/profile",
                    "GET/POST/PUT/DELETE /api/vendor/services",
                    "GET/POST/PUT/DELETE /api/vendor/products",
                    "PUT  /api/vendor/products/<id>/inventory",
                    "GET/POST /api/vendor/availability",
                    "GET  /api/vendor/bookings",
                    "POST /api/vendor/bookings/<id>/accept|reject|complete",
                    "GET/POST /api/vendor/reviews",
                    "GET  /api/vendor/revenue",
                ],
                "communication": [
                    "GET/POST /api/messages/conversations",
                    "GET/POST /api/messages/conversations/<id>",
                    "GET/POST /api/support/tickets",
                    "GET/POST /api/support/tickets/<id>",
                ],
                "admin": [
                    "GET  /api/admin/overview",
                    "GET  /api/admin/customers",
                    "GET  /api/admin/vendors",
                    "POST /api/admin/vendors/<id>/approve|reject|suspend|reactivate",
                    "GET/POST /api/admin/categories/services|rentals",
                    "GET/DELETE /api/admin/services|products",
                    "GET  /api/admin/bookings|transactions|reviews|tickets|logs",
                ],
            },
        }
    )
