from app.extensions import db
from app.models.mixins import TimestampMixin


EVENT_TYPES = [
    "Marriage",
    "Reception",
    "Engagement",
    "Birthday",
    "Srimantham",
    "Housewarming",
    "College Events",
    "Corporate Events",
    "Temple Festivals",
    "Cultural Festivals",
    "Anniversary",
    "Baby Shower",
    "Other Custom Events",
]


class ServiceCategory(TimestampMixin, db.Model):
    __tablename__ = "service_categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    slug = db.Column(db.String(140), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    icon = db.Column(db.String(60), nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    services = db.relationship("Service", back_populates="category")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "slug": self.slug,
            "description": self.description,
            "icon": self.icon,
            "is_active": self.is_active,
        }


class RentalCategory(TimestampMixin, db.Model):
    __tablename__ = "rental_categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    slug = db.Column(db.String(140), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    icon = db.Column(db.String(60), nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    products = db.relationship("RentalProduct", back_populates="category")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "slug": self.slug,
            "description": self.description,
            "icon": self.icon,
            "is_active": self.is_active,
        }


class Service(TimestampMixin, db.Model):
    __tablename__ = "services"

    id = db.Column(db.Integer, primary_key=True)
    vendor_id = db.Column(
        db.Integer, db.ForeignKey("vendor_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    category_id = db.Column(
        db.Integer, db.ForeignKey("service_categories.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    name = db.Column(db.String(200), nullable=False, index=True)
    description = db.Column(db.Text, nullable=False)
    starting_price = db.Column(db.Float, nullable=False, index=True)
    pricing_type = db.Column(db.String(60), nullable=False, default="per_event")
    city = db.Column(db.String(100), nullable=False, index=True)
    state = db.Column(db.String(100), nullable=False)
    pincode = db.Column(db.String(12), nullable=False, index=True)
    coverage_area = db.Column(db.String(300), nullable=False)
    event_types_json = db.Column(db.JSON, default=list, nullable=False)
    terms_and_conditions = db.Column(db.Text, nullable=True)
    instant_booking = db.Column(db.Boolean, default=False, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_available = db.Column(db.Boolean, default=True, nullable=False)
    avg_rating = db.Column(db.Float, default=0.0, nullable=False)
    total_reviews = db.Column(db.Integer, default=0, nullable=False)
    booking_count = db.Column(db.Integer, default=0, nullable=False)

    vendor = db.relationship("VendorProfile", back_populates="services")
    category = db.relationship("ServiceCategory", back_populates="services")
    images = db.relationship(
        "ServiceImage", back_populates="service", cascade="all, delete-orphan"
    )
    packages = db.relationship(
        "ServicePackage", back_populates="service", cascade="all, delete-orphan"
    )

    def to_dict(self, include_details=True):
        data = {
            "id": self.id,
            "vendor_id": self.vendor_id,
            "vendor_name": self.vendor.business_name if self.vendor else None,
            "vendor_verified": self.vendor.is_verified if self.vendor else False,
            "category_id": self.category_id,
            "category_name": self.category.name if self.category else None,
            "name": self.name,
            "description": self.description,
            "starting_price": self.starting_price,
            "pricing_type": self.pricing_type,
            "city": self.city,
            "state": self.state,
            "pincode": self.pincode,
            "coverage_area": self.coverage_area,
            "event_types": self.event_types_json or [],
            "instant_booking": self.instant_booking,
            "is_active": self.is_active,
            "is_available": self.is_available,
            "avg_rating": round(self.avg_rating, 2),
            "total_reviews": self.total_reviews,
            "booking_count": self.booking_count,
            "images": [img.to_dict() for img in self.images],
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_details:
            data["terms_and_conditions"] = self.terms_and_conditions
            data["packages"] = [pkg.to_dict() for pkg in self.packages]
        return data


class ServiceImage(TimestampMixin, db.Model):
    __tablename__ = "service_images"

    id = db.Column(db.Integer, primary_key=True)
    service_id = db.Column(
        db.Integer, db.ForeignKey("services.id", ondelete="CASCADE"), nullable=False, index=True
    )
    image_url = db.Column(db.String(500), nullable=False)
    is_primary = db.Column(db.Boolean, default=False, nullable=False)

    service = db.relationship("Service", back_populates="images")

    def to_dict(self):
        return {"id": self.id, "image_url": self.image_url, "is_primary": self.is_primary}


class ServicePackage(TimestampMixin, db.Model):
    __tablename__ = "service_packages"

    id = db.Column(db.Integer, primary_key=True)
    service_id = db.Column(
        db.Integer, db.ForeignKey("services.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    price = db.Column(db.Float, nullable=False)
    features_json = db.Column(db.JSON, default=list, nullable=False)

    service = db.relationship("Service", back_populates="packages")

    def to_dict(self):
        return {
            "id": self.id,
            "service_id": self.service_id,
            "name": self.name,
            "description": self.description,
            "price": self.price,
            "features": self.features_json or [],
        }


class RentalProduct(TimestampMixin, db.Model):
    __tablename__ = "rental_products"

    id = db.Column(db.Integer, primary_key=True)
    vendor_id = db.Column(
        db.Integer, db.ForeignKey("vendor_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    category_id = db.Column(
        db.Integer, db.ForeignKey("rental_categories.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    name = db.Column(db.String(200), nullable=False, index=True)
    description = db.Column(db.Text, nullable=False)
    rental_price = db.Column(db.Float, nullable=False, index=True)
    purchase_price = db.Column(db.Float, nullable=True)
    security_deposit = db.Column(db.Float, default=0.0, nullable=False)
    min_rental_days = db.Column(db.Integer, default=1, nullable=False)
    max_rental_days = db.Column(db.Integer, default=30, nullable=False)
    delivery_charge = db.Column(db.Float, default=0.0, nullable=False)
    pickup_available = db.Column(db.Boolean, default=True, nullable=False)
    damage_policy = db.Column(db.Text, nullable=True)
    city = db.Column(db.String(100), nullable=False, index=True)
    state = db.Column(db.String(100), nullable=False)
    pincode = db.Column(db.String(12), nullable=False, index=True)
    instant_booking = db.Column(db.Boolean, default=True, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    avg_rating = db.Column(db.Float, default=0.0, nullable=False)
    total_reviews = db.Column(db.Integer, default=0, nullable=False)
    booking_count = db.Column(db.Integer, default=0, nullable=False)

    vendor = db.relationship("VendorProfile", back_populates="rental_products")
    category = db.relationship("RentalCategory", back_populates="products")
    images = db.relationship(
        "ProductImage", back_populates="product", cascade="all, delete-orphan"
    )
    inventory = db.relationship(
        "Inventory", back_populates="product", uselist=False, cascade="all, delete-orphan"
    )

    def to_dict(self):
        inv = self.inventory
        available_qty = inv.available_quantity if inv else 0
        total_qty = inv.total_quantity if inv else 0
        return {
            "id": self.id,
            "vendor_id": self.vendor_id,
            "vendor_name": self.vendor.business_name if self.vendor else None,
            "vendor_verified": self.vendor.is_verified if self.vendor else False,
            "category_id": self.category_id,
            "category_name": self.category.name if self.category else None,
            "name": self.name,
            "description": self.description,
            "rental_price": self.rental_price,
            "purchase_price": self.purchase_price,
            "security_deposit": self.security_deposit,
            "min_rental_days": self.min_rental_days,
            "max_rental_days": self.max_rental_days,
            "delivery_charge": self.delivery_charge,
            "pickup_available": self.pickup_available,
            "damage_policy": self.damage_policy,
            "city": self.city,
            "state": self.state,
            "pincode": self.pincode,
            "instant_booking": self.instant_booking,
            "is_active": self.is_active,
            "available_quantity": available_qty,
            "total_quantity": total_qty,
            "is_available": self.is_active and available_qty > 0,
            "avg_rating": round(self.avg_rating, 2),
            "total_reviews": self.total_reviews,
            "booking_count": self.booking_count,
            "images": [img.to_dict() for img in self.images],
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class ProductImage(TimestampMixin, db.Model):
    __tablename__ = "product_images"

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(
        db.Integer, db.ForeignKey("rental_products.id", ondelete="CASCADE"), nullable=False, index=True
    )
    image_url = db.Column(db.String(500), nullable=False)
    is_primary = db.Column(db.Boolean, default=False, nullable=False)

    product = db.relationship("RentalProduct", back_populates="images")

    def to_dict(self):
        return {"id": self.id, "image_url": self.image_url, "is_primary": self.is_primary}


class Inventory(TimestampMixin, db.Model):
    __tablename__ = "inventory"

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(
        db.Integer, db.ForeignKey("rental_products.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    total_quantity = db.Column(db.Integer, default=0, nullable=False)
    available_quantity = db.Column(db.Integer, default=0, nullable=False)
    reserved_quantity = db.Column(db.Integer, default=0, nullable=False)

    product = db.relationship("RentalProduct", back_populates="inventory")

    def to_dict(self):
        return {
            "product_id": self.product_id,
            "total_quantity": self.total_quantity,
            "available_quantity": self.available_quantity,
            "reserved_quantity": self.reserved_quantity,
        }


class Availability(TimestampMixin, db.Model):
    __tablename__ = "availabilities"
    __table_args__ = (
        db.UniqueConstraint("vendor_id", "date", name="uq_vendor_availability_date"),
    )

    id = db.Column(db.Integer, primary_key=True)
    vendor_id = db.Column(
        db.Integer, db.ForeignKey("vendor_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    date = db.Column(db.Date, nullable=False, index=True)
    is_available = db.Column(db.Boolean, default=True, nullable=False)
    reason = db.Column(db.String(255), nullable=True)

    vendor = db.relationship("VendorProfile", back_populates="availabilities")

    def to_dict(self):
        return {
            "id": self.id,
            "vendor_id": self.vendor_id,
            "date": self.date.isoformat(),
            "is_available": self.is_available,
            "reason": self.reason,
        }
