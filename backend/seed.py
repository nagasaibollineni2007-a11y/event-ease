 """
Seeds Event Ease with all 20 service categories, 15 rental categories,
and clearly labelled demo marketplace listings for local development.
Admin accounts are NOT seeded with hardcoded passwords here; use `flask create-admin`.
"""
from app import create_app
from app.extensions import db
from app.models import (
    CustomerProfile,
    Inventory,
    ProductImage,
    RentalCategory,
    RentalProduct,
    Service,
    ServiceCategory,
    ServiceImage,
    ServicePackage,
    User,
    UserRole,
    VendorProfile,
    VendorStatus,
)
from app.utils.security import hash_password

SERVICE_CATEGORIES = [
    ("Catering", "utensils"),
    ("Food and Snacks", "coffee"),
    ("Decoration", "sparkles"),
    ("Stage Decoration", "crown"),
    ("Flower Decoration", "flower"),
    ("Photography", "camera"),
    ("Videography", "video"),
    ("Makeup and Beauty", "palette"),
    ("Entertainment", "smile"),
    ("DJ and Music", "music"),
    ("Sound Systems", "volume-2"),
    ("Lighting", "sun"),
    ("Marriage Halls", "building"),
    ("Function Halls", "landmark"),
    ("Tents and Shamiana", "tent"),
    ("Chairs and Tables", "armchair"),
    ("Transportation", "car"),
    ("Event Management", "clipboard-list"),
    ("Return Gifts", "gift"),
    ("Other Event Services", "grid"),
]

RENTAL_CATEGORIES = [
    ("Chairs", "armchair"),
    ("Tables", "table"),
    ("Plates", "disc"),
    ("Cooking equipment", "flame"),
    ("Tents", "tent"),
    ("Speakers", "speaker"),
    ("Microphones", "mic"),
    ("Projectors", "projector"),
    ("Generators", "zap"),
    ("Fans", "wind"),
    ("Air coolers", "snowflake"),
    ("Lighting equipment", "lightbulb"),
    ("Decoration materials", "sparkles"),
    ("Stage equipment", "layers"),
    ("Other event equipment", "box"),
]


def _slug(text: str) -> str:
    return text.lower().replace("&", "and").replace(" ", "-")


def seed_database():
    for name, icon in SERVICE_CATEGORIES:
        if not ServiceCategory.query.filter_by(name=name).first():
            db.session.add(
                ServiceCategory(name=name, slug=_slug(name), icon=icon, description=f"Professional {name.lower()} for your event.")
            )

    for name, icon in RENTAL_CATEGORIES:
        if not RentalCategory.query.filter_by(name=name).first():
            db.session.add(
                RentalCategory(name=name, slug=_slug(name), icon=icon, description=f"Quality {name.lower()} available for rent or purchase.")
            )
    db.session.commit()

    # Demo Vendor 1
    v1_user = User.query.filter_by(email="royal.caterers@demo.eventease.local").first()
    if not v1_user:
        v1_user = User(
            email="royal.caterers@demo.eventease.local",
            mobile="9876543210",
            password_hash=hash_password("DemoVendor123"),
            role=UserRole.VENDOR,
            is_email_verified=True,
            is_active=True,
        )
        db.session.add(v1_user)
        db.session.flush()
        v1 = VendorProfile(
            user_id=v1_user.id,
            business_name="Royal Heritage Caterers & Decor",
            owner_name="Ramesh Rao",
            business_category="Catering",
            business_description="Full-service traditional and modern catering, floral stage decor, and banquet setups across Telangana & AP.",
            business_address="Plot 42, Jubilee Hills Road No 10",
            city="Hyderabad",
            state="Telangana",
            pincode="500033",
            service_locations="Hyderabad, Secunderabad, Warangal, Vijayawada",
            status=VendorStatus.APPROVED,
            instant_booking_enabled=True,
            avg_rating=4.8,
            total_reviews=24,
        )
        db.session.add(v1)
        db.session.flush()

        cat_catering = ServiceCategory.query.filter_by(name="Catering").first()
        cat_stage = ServiceCategory.query.filter_by(name="Stage Decoration").first()

        s1 = Service(
            vendor_id=v1.id,
            category_id=cat_catering.id,
            name="Grand South & North Indian Wedding Feast",
            description="Authentic multi-cuisine wedding catering with live counters, traditional banana-leaf service, and dedicated hospitality staff.",
            starting_price=45000,
            pricing_type="per_event",
            city="Hyderabad",
            state="Telangana",
            pincode="500033",
            coverage_area="Hyderabad & 100km radius",
            event_types_json=["Marriage", "Reception", "Engagement", "Srimantham", "Housewarming"],
            terms_and_conditions="50% advance upon confirmation. Final guest count due 48 hours prior.",
            instant_booking=True,
            avg_rating=4.9,
            total_reviews=18,
            booking_count=32,
        )
        db.session.add(s1)
        db.session.flush()
        db.session.add(ServiceImage(service_id=s1.id, image_url="https://images.unsplash.com/photo-1555244162-803834f70033?w=800", is_primary=True))
        db.session.add(ServicePackage(service_id=s1.id, name="Silver Feast (150 Guests)", description="12-item traditional menu with welcome drinks", price=45000, features_json=["Welcome Drink", "2 Starters", "Main Course", "2 Desserts", "Service Staff"]))
        db.session.add(ServicePackage(service_id=s1.id, name="Royal Gold (300 Guests)", description="24-item grand buffet + live chaat & dosa counters", price=95000, features_json=["Live Counters", "24-Item Buffet", "4 Desserts", "Uniformed Staff"]))

        s2 = Service(
            vendor_id=v1.id,
            category_id=cat_stage.id,
            name="Fresh Floral Mandap & Reception Stage",
            description="Custom floral arches, marigold & orchid drapes, LED backdrop, and couple seating.",
            starting_price=28000,
            pricing_type="per_event",
            city="Hyderabad",
            state="Telangana",
            pincode="500033",
            coverage_area="Hyderabad, Secunderabad",
            event_types_json=["Marriage", "Reception", "Engagement", "Anniversary"],
            instant_booking=False,
            avg_rating=4.7,
            total_reviews=11,
            booking_count=19,
        )
        db.session.add(s2)
        db.session.flush()
        db.session.add(ServiceImage(service_id=s2.id, image_url="https://images.unsplash.com/photo-1519225421980-715cb0215aed?w=800", is_primary=True))

    # Demo Vendor 2 (Rentals + Photography)
    v2_user = User.query.filter_by(email="pixel.rentals@demo.eventease.local").first()
    if not v2_user:
        v2_user = User(
            email="pixel.rentals@demo.eventease.local",
            mobile="9876501234",
            password_hash=hash_password("DemoVendor123"),
            role=UserRole.VENDOR,
            is_email_verified=True,
            is_active=True,
        )
        db.session.add(v2_user)
        db.session.flush()
        v2 = VendorProfile(
            user_id=v2_user.id,
            business_name="Lumina AV, Rentals & Studio",
            owner_name="Karthik Subramanian",
            business_category="Photography",
            business_description="Candid wedding photography, JBL sound systems, generators, chairs, and event equipment rentals.",
            business_address="14, Anna Nagar East",
            city="Chennai",
            state="Tamil Nadu",
            pincode="600102",
            service_locations="Chennai, Kanchipuram, Pondicherry, Bengaluru",
            status=VendorStatus.APPROVED,
            instant_booking_enabled=True,
            avg_rating=4.6,
            total_reviews=15,
        )
        db.session.add(v2)
        db.session.flush()

        cat_photo = ServiceCategory.query.filter_by(name="Photography").first()
        s3 = Service(
            vendor_id=v2.id,
            category_id=cat_photo.id,
            name="Candid & Cinematic Event Photography",
            description="2 candid photographers, 1 traditional photographer, edited gallery within 7 days.",
            starting_price=35000,
            pricing_type="per_day",
            city="Chennai",
            state="Tamil Nadu",
            pincode="600102",
            coverage_area="Chennai & South India",
            event_types_json=["Marriage", "Birthday", "College Events", "Corporate Events", "Baby Shower"],
            instant_booking=True,
            avg_rating=4.8,
            total_reviews=14,
            booking_count=27,
        )
        db.session.add(s3)
        db.session.flush()
        db.session.add(ServiceImage(service_id=s3.id, image_url="https://images.unsplash.com/photo-1511285560929-80b456fea0bc?w=800", is_primary=True))

        rc_chairs = RentalCategory.query.filter_by(name="Chairs").first()
        rc_speakers = RentalCategory.query.filter_by(name="Speakers").first()
        rc_gen = RentalCategory.query.filter_by(name="Generators").first()

        p1 = RentalProduct(
            vendor_id=v2.id,
            category_id=rc_chairs.id,
            name="Chiavari Gold Banquet Chairs",
            description="Premium cushioned gold Chiavari chairs ideal for weddings, receptions, and VIP seating.",
            rental_price=85,
            purchase_price=2400,
            security_deposit=50,
            min_rental_days=1,
            max_rental_days=14,
            delivery_charge=500,
            pickup_available=True,
            damage_policy="Minor wear covered; structural damage charged at replacement cost.",
            city="Chennai",
            state="Tamil Nadu",
            pincode="600102",
            instant_booking=True,
            avg_rating=4.7,
            total_reviews=9,
            booking_count=41,
        )
        db.session.add(p1)
        db.session.flush()
        db.session.add(Inventory(product_id=p1.id, total_quantity=300, available_quantity=300, reserved_quantity=0))
        db.session.add(ProductImage(product_id=p1.id, image_url="https://images.unsplash.com/photo-1503602642458-232111445657?w=800", is_primary=True))

        p2 = RentalProduct(
            vendor_id=v2.id,
            category_id=rc_speakers.id,
            name="JBL Dual 15-inch PA Sound System + Mixer",
            description="High-clarity 2000W PA speaker pair with 8-channel mixer and 2 wireless microphones.",
            rental_price=3500,
            purchase_price=None,
            security_deposit=2000,
            min_rental_days=1,
            max_rental_days=7,
            delivery_charge=400,
            pickup_available=True,
            damage_policy="Must be protected from rain and power surges.",
            city="Chennai",
            state="Tamil Nadu",
            pincode="600102",
            instant_booking=True,
            avg_rating=4.9,
            total_reviews=6,
            booking_count=22,
        )
        db.session.add(p2)
        db.session.flush()
        db.session.add(Inventory(product_id=p2.id, total_quantity=12, available_quantity=12, reserved_quantity=0))
        db.session.add(ProductImage(product_id=p2.id, image_url="https://images.unsplash.com/photo-1545454675-3531b543be5d?w=800", is_primary=True))

        p3 = RentalProduct(
            vendor_id=v2.id,
            category_id=rc_gen.id,
            name="Silent 25kVA Event Diesel Generator",
            description="Acoustic-enclosed silent generator suitable for outdoor weddings and temple festivals.",
            rental_price=5500,
            purchase_price=None,
            security_deposit=5000,
            min_rental_days=1,
            max_rental_days=10,
            delivery_charge=1200,
            pickup_available=False,
            damage_policy="Fuel charged as per actuals or 8 hours included.",
            city="Chennai",
            state="Tamil Nadu",
            pincode="600102",
            instant_booking=False,
            avg_rating=4.5,
            total_reviews=4,
            booking_count=10,
        )
        db.session.add(p3)
        db.session.flush()
        db.session.add(Inventory(product_id=p3.id, total_quantity=4, available_quantity=4, reserved_quantity=0))
        db.session.add(ProductImage(product_id=p3.id, image_url="https://images.unsplash.com/photo-1581092160607-ee22621dd758?w=800", is_primary=True))

    # Demo Customer
    c_user = User.query.filter_by(email="ananya.customer@demo.eventease.local").first()
    if not c_user:
        c_user = User(
            email="ananya.customer@demo.eventease.local",
            mobile="9123456789",
            password_hash=hash_password("DemoCustomer123"),
            role=UserRole.CUSTOMER,
            is_email_verified=True,
            is_active=True,
        )
        db.session.add(c_user)
        db.session.flush()
        db.session.add(
            CustomerProfile(
                user_id=c_user.id,
                full_name="Ananya Sharma",
                state="Telangana",
                city="Hyderabad",
                pincode="500033",
            )
        )

    db.session.commit()
    print("Seeded Event Ease database successfully.")


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        db.create_all()
        seed_database()
