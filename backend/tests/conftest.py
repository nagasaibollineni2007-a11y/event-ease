import pytest

from app import create_app
from app.extensions import db
from app.models import (
    Inventory,
    RentalCategory,
    RentalProduct,
    Service,
    ServiceCategory,
    User,
    UserRole,
    VendorProfile,
    VendorStatus,
)
from app.utils.security import hash_password


@pytest.fixture()
def app():
    application = create_app("testing")
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def seed_core(app):
    sc = ServiceCategory(name="Catering", slug="catering")
    rc = RentalCategory(name="Chairs", slug="chairs")
    db.session.add_all([sc, rc])

    admin = User(
        email="admin@test.local",
        mobile="9000000000",
        password_hash=hash_password("AdminPass123"),
        role=UserRole.ADMIN,
        is_email_verified=True,
        is_active=True,
    )
    cust = User(
        email="customer@test.local",
        mobile="9000000001",
        password_hash=hash_password("CustPass123"),
        role=UserRole.CUSTOMER,
        is_email_verified=True,
        is_active=True,
    )
    vend_user = User(
        email="vendor@test.local",
        mobile="9000000002",
        password_hash=hash_password("VendPass123"),
        role=UserRole.VENDOR,
        is_email_verified=True,
        is_active=True,
    )
    db.session.add_all([admin, cust, vend_user])
    db.session.flush()

    vp = VendorProfile(
        user_id=vend_user.id,
        business_name="Test Events Co",
        owner_name="Test Owner",
        business_category="Catering",
        business_description="Test description",
        business_address="123 Main St",
        city="Hyderabad",
        state="Telangana",
        pincode="500001",
        service_locations="Hyderabad",
        status=VendorStatus.APPROVED,
        instant_booking_enabled=True,
    )
    db.session.add(vp)
    db.session.flush()

    svc = Service(
        vendor_id=vp.id,
        category_id=sc.id,
        name="Test Catering",
        description="Delicious food",
        starting_price=10000,
        city="Hyderabad",
        state="Telangana",
        pincode="500001",
        coverage_area="Hyderabad",
        instant_booking=True,
    )
    prod = RentalProduct(
        vendor_id=vp.id,
        category_id=rc.id,
        name="Test Chairs",
        description="Gold chairs",
        rental_price=50,
        purchase_price=1000,
        security_deposit=20,
        delivery_charge=100,
        city="Hyderabad",
        state="Telangana",
        pincode="500001",
        instant_booking=True,
    )
    db.session.add_all([svc, prod])
    db.session.flush()
    db.session.add(Inventory(product_id=prod.id, total_quantity=10, available_quantity=10, reserved_quantity=0))
    db.session.commit()

    return {
        "admin": admin,
        "customer": cust,
        "vendor_user": vend_user,
        "vendor": vp,
        "service": svc,
        "product": prod,
        "service_category": sc,
        "rental_category": rc,
    }
