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

    # Demo Vendor 3 (Venues, Halls & Event Management)
    v3_user = User.query.filter_by(email="grand.palace@demo.eventease.local").first()
    if not v3_user:
        v3_user = User(
            email="grand.palace@demo.eventease.local",
            mobile="9845011223",
            password_hash=hash_password("DemoVendor123"),
            role=UserRole.VENDOR,
            is_email_verified=True,
            is_active=True,
        )
        db.session.add(v3_user)
        db.session.flush()
        v3 = VendorProfile(
            user_id=v3_user.id,
            business_name="Grand Palace Convention & Mandaps",
            owner_name="Vikramaditya Gowda",
            business_category="Marriage Halls",
            business_description="Air-conditioned convention halls, lawn venues, and turnkey event management for weddings and corporate summits.",
            business_address="88 MG Road, Indiranagar",
            city="Bengaluru",
            state="Karnataka",
            pincode="560038",
            service_locations="Bengaluru, Mysuru, Tumakuru",
            status=VendorStatus.APPROVED,
            instant_booking_enabled=False,
            avg_rating=4.9,
            total_reviews=31,
        )
        db.session.add(v3)
        db.session.flush()

        cat_hall = ServiceCategory.query.filter_by(name="Marriage Halls").first()
        cat_mgmt = ServiceCategory.query.filter_by(name="Event Management").first()
        cat_flower = ServiceCategory.query.filter_by(name="Flower Decoration").first()

        h1 = Service(
            vendor_id=v3.id,
            category_id=cat_hall.id,
            name="Royal Emerald AC Marriage Hall (800 Guests)",
            description="Pillarless 12,000 sq.ft AC banquet hall with bridal suites, valet parking for 200 cars, and dining hall.",
            starting_price=185000,
            pricing_type="per_day",
            city="Bengaluru",
            state="Karnataka",
            pincode="560038",
            coverage_area="Bengaluru Metro",
            event_types_json=["Marriage", "Reception", "Engagement", "Corporate Events"],
            terms_and_conditions="25% booking advance. Outside catering permitted with kitchen fee.",
            instant_booking=False,
            avg_rating=4.9,
            total_reviews=21,
            booking_count=44,
        )
        db.session.add(h1)
        db.session.flush()
        db.session.add(ServiceImage(service_id=h1.id, image_url="https://images.unsplash.com/photo-1519167758481-83f550bb49b3?w=800", is_primary=True))
        db.session.add(ServicePackage(service_id=h1.id, name="Half-Day Hall", description="6 hours AC hall + dining", price=110000, features_json=["AC Banquet", "Valet Parking", "2 Green Rooms"]))
        db.session.add(ServicePackage(service_id=h1.id, name="Full-Day Grand Wedding", description="24 hours hall + lawn + bridal suite", price=185000, features_json=["24h Access", "Bridal Suite", "Generator Backup", "Valet"]))

        em1 = Service(
            vendor_id=v3.id,
            category_id=cat_mgmt.id,
            name="End-to-End Wedding & Corporate Planning",
            description="Dedicated event director, timeline coordination, vendor management, and guest hospitality desk.",
            starting_price=65000,
            pricing_type="per_event",
            city="Bengaluru",
            state="Karnataka",
            pincode="560038",
            coverage_area="Karnataka & South India",
            event_types_json=["Marriage", "Reception", "Corporate Events", "College Events"],
            instant_booking=True,
            avg_rating=4.8,
            total_reviews=12,
            booking_count=18,
        )
        db.session.add(em1)
        db.session.flush()
        db.session.add(ServiceImage(service_id=em1.id, image_url="https://images.unsplash.com/photo-1511578314322-379afb476865?w=800", is_primary=True))

        fl1 = Service(
            vendor_id=v3.id,
            category_id=cat_flower.id,
            name="Traditional Jasmine & Orchid Floral Decor",
            description="Fresh temple-style jasmine garlands, entrance torans, and pastel orchid table centerpieces.",
            starting_price=22000,
            pricing_type="per_event",
            city="Bengaluru",
            state="Karnataka",
            pincode="560038",
            coverage_area="Bengaluru",
            event_types_json=["Marriage", "Srimantham", "Housewarming", "Temple Festivals"],
            instant_booking=True,
            avg_rating=4.7,
            total_reviews=9,
            booking_count=15,
        )
        db.session.add(fl1)
        db.session.flush()
        db.session.add(ServiceImage(service_id=fl1.id, image_url="https://images.unsplash.com/photo-1522673607200-164d1b6ce486?w=800", is_primary=True))

        rc_tables = RentalCategory.query.filter_by(name="Tables").first()
        rc_tents = RentalCategory.query.filter_by(name="Tents").first()
        rc_proj = RentalCategory.query.filter_by(name="Projectors").first()

        t1 = RentalProduct(
            vendor_id=v3.id, category_id=rc_tables.id,
            name="6-ft Round Banquet Tables (With Ivory Linen)",
            description="Sturdy folding round banquet tables seating 8-10 guests each, includes pressed ivory tablecloth.",
            rental_price=250, purchase_price=4800, security_deposit=200,
            min_rental_days=1, max_rental_days=10, delivery_charge=600,
            pickup_available=True, city="Bengaluru", state="Karnataka", pincode="560038",
            instant_booking=True, avg_rating=4.8, total_reviews=7, booking_count=29,
        )
        db.session.add(t1); db.session.flush()
        db.session.add(Inventory(product_id=t1.id, total_quantity=80, available_quantity=80, reserved_quantity=0))
        db.session.add(ProductImage(product_id=t1.id, image_url="https://images.unsplash.com/photo-1464366400600-7168b8af9bc3?w=800", is_primary=True))

        tn1 = RentalProduct(
            vendor_id=v3.id, category_id=rc_tents.id,
            name="Waterproof German Hangar Pagoda Tent (20x20 ft)",
            description="All-weather heavy-duty white pagoda canopy tent for outdoor receptions, stalls, and dining.",
            rental_price=6500, purchase_price=None, security_deposit=4000,
            min_rental_days=1, max_rental_days=15, delivery_charge=1500,
            pickup_available=False, city="Bengaluru", state="Karnataka", pincode="560038",
            instant_booking=False, avg_rating=4.7, total_reviews=5, booking_count=14,
        )
        db.session.add(tn1); db.session.flush()
        db.session.add(Inventory(product_id=tn1.id, total_quantity=10, available_quantity=10, reserved_quantity=0))
        db.session.add(ProductImage(product_id=tn1.id, image_url="https://images.unsplash.com/photo-1478146896981-b80fe463b330?w=800", is_primary=True))

        pr1 = RentalProduct(
            vendor_id=v3.id, category_id=rc_proj.id,
            name="Epson Full-HD 4000 Lumens Projector + 10ft Screen",
            description="Bright conference & sangeet projector with tripod screen and 10m HDMI cable.",
            rental_price=2200, purchase_price=None, security_deposit=2500,
            min_rental_days=1, max_rental_days=7, delivery_charge=300,
            pickup_available=True, city="Bengaluru", state="Karnataka", pincode="560038",
            instant_booking=True, avg_rating=4.8, total_reviews=8, booking_count=20,
        )
        db.session.add(pr1); db.session.flush()
        db.session.add(Inventory(product_id=pr1.id, total_quantity=8, available_quantity=8, reserved_quantity=0))
        db.session.add(ProductImage(product_id=pr1.id, image_url="https://images.unsplash.com/photo-1517604931442-7e0c8ed2963c?w=800", is_primary=True))

    # Demo Vendor 4 (DJ, Lighting & Bridal Makeup)
    v4_user = User.query.filter_by(email="vibe.studio@demo.eventease.local").first()
    if not v4_user:
        v4_user = User(
            email="vibe.studio@demo.eventease.local",
            mobile="9912345670",
            password_hash=hash_password("DemoVendor123"),
            role=UserRole.VENDOR,
            is_email_verified=True,
            is_active=True,
        )
        db.session.add(v4_user)
        db.session.flush()
        v4 = VendorProfile(
            user_id=v4_user.id,
            business_name="Vibe Beats DJ, Lighting & Glam",
            owner_name="Meera Nair",
            business_category="DJ and Music",
            business_description="Club-grade DJ setups, DMX intelligent stage lighting, and HD bridal makeup artists.",
            business_address="19 Banjara Hills Road 12",
            city="Hyderabad",
            state="Telangana",
            pincode="500034",
            service_locations="Hyderabad, Secunderabad, Vijayawada",
            status=VendorStatus.APPROVED,
            instant_booking_enabled=True,
            avg_rating=4.8,
            total_reviews=19,
        )
        db.session.add(v4)
        db.session.flush()

        cat_dj = ServiceCategory.query.filter_by(name="DJ and Music").first()
        cat_makeup = ServiceCategory.query.filter_by(name="Makeup and Beauty").first()
        cat_light = ServiceCategory.query.filter_by(name="Lighting").first()

        dj1 = Service(
            vendor_id=v4.id, category_id=cat_dj.id,
            name="Pro Sangeet & Reception DJ + LED Console",
            description="4-hour live DJ performance with Pioneer CDJ console, fog machine, and curated Bollywood/Tollywood/EDM sets.",
            starting_price=18000, pricing_type="per_event",
            city="Hyderabad", state="Telangana", pincode="500034",
            coverage_area="Hyderabad & Telangana",
            event_types_json=["Reception", "Birthday", "College Events", "Corporate Events"],
            instant_booking=True, avg_rating=4.9, total_reviews=16, booking_count=38,
        )
        db.session.add(dj1); db.session.flush()
        db.session.add(ServiceImage(service_id=dj1.id, image_url="https://images.unsplash.com/photo-1516450360452-9312f5e86fc7?w=800", is_primary=True))

        mk1 = Service(
            vendor_id=v4.id, category_id=cat_makeup.id,
            name="HD & Airbrush Bridal Makeup Studio",
            description="Complete bridal look with MAC/Huda products, hairstyling, saree draping, and trial session.",
            starting_price=16000, pricing_type="per_event",
            city="Hyderabad", state="Telangana", pincode="500034",
            coverage_area="Hyderabad",
            event_types_json=["Marriage", "Engagement", "Reception", "Srimantham"],
            instant_booking=True, avg_rating=4.8, total_reviews=13, booking_count=25,
        )
        db.session.add(mk1); db.session.flush()
        db.session.add(ServiceImage(service_id=mk1.id, image_url="https://images.unsplash.com/photo-1487412947147-5cebf100ffc2?w=800", is_primary=True))

        lt1 = Service(
            vendor_id=v4.id, category_id=cat_light.id,
            name="Architectural Warm Fairy & Truss Lighting",
            description="Outdoor tree fairy lights, par-can uplighters, and DMX moving-head truss setup.",
            starting_price=14000, pricing_type="per_event",
            city="Hyderabad", state="Telangana", pincode="500034",
            coverage_area="Hyderabad & Secunderabad",
            event_types_json=["Marriage", "Reception", "Cultural Festivals", "Temple Festivals"],
            instant_booking=True, avg_rating=4.7, total_reviews=8, booking_count=21,
        )
        db.session.add(lt1); db.session.flush()
        db.session.add(ServiceImage(service_id=lt1.id, image_url="https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=800", is_primary=True))

        rc_light = RentalCategory.query.filter_by(name="Lighting equipment").first()
        rc_cooler = RentalCategory.query.filter_by(name="Air coolers").first()

        le1 = RentalProduct(
            vendor_id=v4.id, category_id=rc_light.id,
            name="RGBW LED Par-Can Stage Uplighter Pack (10 Units)",
            description="DMX-controllable aluminum LED par lights for stage washes and pillar uplighting.",
            rental_price=2800, purchase_price=28000, security_deposit=2000,
            min_rental_days=1, max_rental_days=7, delivery_charge=350,
            pickup_available=True, city="Hyderabad", state="Telangana", pincode="500034",
            instant_booking=True, avg_rating=4.8, total_reviews=5, booking_count=17,
        )
        db.session.add(le1); db.session.flush()
        db.session.add(Inventory(product_id=le1.id, total_quantity=15, available_quantity=15, reserved_quantity=0))
        db.session.add(ProductImage(product_id=le1.id, image_url="https://images.unsplash.com/photo-1508700115892-45ecd05ae2ad?w=800", is_primary=True))

        ac1 = RentalProduct(
            vendor_id=v4.id, category_id=rc_cooler.id,
            name="Heavy-Duty Jumbo Desert Air Cooler (100L)",
            description="High-throw commercial air cooler for outdoor mandaps, shamianas, and dining tents.",
            rental_price=900, purchase_price=None, security_deposit=1000,
            min_rental_days=1, max_rental_days=10, delivery_charge=400,
            pickup_available=True, city="Hyderabad", state="Telangana", pincode="500034",
            instant_booking=True, avg_rating=4.6, total_reviews=6, booking_count=23,
        )
        db.session.add(ac1); db.session.flush()
        db.session.add(Inventory(product_id=ac1.id, total_quantity=25, available_quantity=25, reserved_quantity=0))
        db.session.add(ProductImage(product_id=ac1.id, image_url="https://images.unsplash.com/photo-1585771724684-38269d6639fd?w=800", is_primary=True))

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
