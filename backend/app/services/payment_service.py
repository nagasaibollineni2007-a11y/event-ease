import base64
import hashlib
import hmac
import json
import uuid
import urllib.request
import urllib.error
from flask import current_app

from app.extensions import db
from app.models import Booking, BookingStatus, Payment, PaymentStatus, Transaction
from app.services.notification_service import notify_user


def is_razorpay_configured() -> bool:
    cfg = current_app.config
    return bool(cfg.get("RAZORPAY_KEY_ID") and cfg.get("RAZORPAY_KEY_SECRET"))


def get_payment_gateway_status():
    if is_razorpay_configured():
        return {
            "configured": True,
            "provider": "RAZORPAY",
            "mode": "SANDBOX_OR_LIVE",
            "key_id": current_app.config["RAZORPAY_KEY_ID"],
        }
    return {
        "configured": False,
        "provider": "RAZORPAY",
        "mode": "UNCONFIGURED",
        "message": "Razorpay credentials (RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET) are not configured. Online payments are disabled.",
    }


def create_payment_order(booking: Booking, user_id: int, amount: float, payment_type: str):
    if amount <= 0:
        return {"ok": False, "error": "Payment amount must be greater than zero."}, 400

    if not is_razorpay_configured():
        return {
            "ok": False,
            "code": "PAYMENT_GATEWAY_UNCONFIGURED",
            "error": "Payment gateway credentials are not configured on the server. Configure RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET to process payments.",
        }, 503

    key_id = current_app.config["RAZORPAY_KEY_ID"]
    key_secret = current_app.config["RAZORPAY_KEY_SECRET"]
    txn_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"
    amount_paise = int(round(amount * 100))

    payload = json.dumps(
        {
            "amount": amount_paise,
            "currency": "INR",
            "receipt": txn_id,
            "notes": {
                "booking_code": booking.booking_code,
                "payment_type": payment_type,
            },
        }
    ).encode("utf-8")

    auth_token = base64.b64encode(f"{key_id}:{key_secret}".encode("utf-8")).decode("utf-8")
    req = urllib.request.Request(
        "https://api.razorpay.com/v1/orders",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Basic {auth_token}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            order_data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        return {"ok": False, "error": f"Razorpay order creation failed ({err.code})."}, 502
    except Exception as exc:
        return {"ok": False, "error": f"Payment gateway unreachable: {str(exc)}"}, 502

    payment = Payment(
        booking_id=booking.id,
        user_id=user_id,
        payment_type=payment_type,
        amount=amount,
        currency="INR",
        status=PaymentStatus.PENDING,
        provider="RAZORPAY",
        provider_order_id=order_data.get("id"),
        transaction_id=txn_id,
    )
    db.session.add(payment)
    db.session.flush()

    db.session.add(
        Transaction(
            payment_id=payment.id,
            gateway_event="ORDER_CREATED",
            amount=amount,
            status=PaymentStatus.PENDING,
            raw_payload=order_data,
        )
    )
    db.session.commit()

    return {
        "ok": True,
        "payment": payment.to_dict(),
        "razorpay_order_id": order_data.get("id"),
        "razorpay_key_id": key_id,
        "amount_paise": amount_paise,
    }, 201


def verify_razorpay_payment(
    payment: Payment, razorpay_order_id: str, razorpay_payment_id: str, razorpay_signature: str
):
    if not is_razorpay_configured():
        return {"ok": False, "error": "Payment gateway is not configured."}, 503

    if payment.provider_order_id != razorpay_order_id:
        return {"ok": False, "error": "Order ID mismatch."}, 400

    secret = current_app.config["RAZORPAY_KEY_SECRET"].encode("utf-8")
    message = f"{razorpay_order_id}|{razorpay_payment_id}".encode("utf-8")
    expected_sig = hmac.new(secret, message, hashlib.sha256).hexdigest()

    if not hmac.compare_digest(expected_sig, razorpay_signature):
        payment.status = PaymentStatus.FAILED
        db.session.add(
            Transaction(
                payment_id=payment.id,
                gateway_event="SIGNATURE_FAILED",
                amount=payment.amount,
                status=PaymentStatus.FAILED,
                raw_payload={"razorpay_payment_id": razorpay_payment_id},
            )
        )
        db.session.commit()
        return {"ok": False, "error": "Payment signature verification failed."}, 400

    payment.status = PaymentStatus.SUCCESSFUL
    payment.provider_payment_id = razorpay_payment_id
    db.session.add(
        Transaction(
            payment_id=payment.id,
            gateway_event="PAYMENT_VERIFIED",
            amount=payment.amount,
            status=PaymentStatus.SUCCESSFUL,
            raw_payload={"razorpay_payment_id": razorpay_payment_id},
        )
    )

    booking = payment.booking
    booking.paid_amount = round(booking.paid_amount + payment.amount, 2)
    if booking.status == BookingStatus.ACCEPTED and booking.paid_amount > 0:
        booking.status = BookingStatus.CONFIRMED

    notify_user(
        booking.customer_id,
        "Payment Received",
        f"Payment of INR {payment.amount:.2f} for booking {booking.booking_code} was verified.",
        "PAYMENT",
        f"/customer/bookings/{booking.id}",
    )
    db.session.commit()

    return {"ok": True, "payment": payment.to_dict(), "booking": booking.to_dict()}, 200
