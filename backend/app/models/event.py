from app.extensions import db
from app.models.mixins import TimestampMixin


class Event(TimestampMixin, db.Model):
    __tablename__ = "events"

    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name = db.Column(db.String(200), nullable=False)
    event_type = db.Column(db.String(80), nullable=False)
    event_date = db.Column(db.Date, nullable=False, index=True)
    location = db.Column(db.String(300), nullable=False)
    city = db.Column(db.String(100), nullable=True)
    guest_count = db.Column(db.Integer, default=50, nullable=False)
    total_budget = db.Column(db.Float, default=0.0, nullable=False)
    notes = db.Column(db.Text, nullable=True)

    tasks = db.relationship(
        "EventTask", back_populates="event", cascade="all, delete-orphan"
    )
    expenses = db.relationship(
        "EventExpense", back_populates="event", cascade="all, delete-orphan"
    )
    guests = db.relationship(
        "EventGuest", back_populates="event", cascade="all, delete-orphan"
    )
    bookings = db.relationship("Booking", back_populates="event")

    def to_dict(self):
        spent = sum(e.amount for e in self.expenses)
        total_tasks = len(self.tasks)
        completed_tasks = sum(1 for t in self.tasks if t.is_completed)
        return {
            "id": self.id,
            "customer_id": self.customer_id,
            "name": self.name,
            "event_type": self.event_type,
            "event_date": self.event_date.isoformat() if self.event_date else None,
            "location": self.location,
            "city": self.city,
            "guest_count": self.guest_count,
            "total_budget": self.total_budget,
            "spent_amount": round(spent, 2),
            "remaining_budget": round(self.total_budget - spent, 2),
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "progress_percent": round((completed_tasks / total_tasks) * 100) if total_tasks else 0,
            "notes": self.notes,
            "tasks": [t.to_dict() for t in self.tasks],
            "expenses": [e.to_dict() for e in self.expenses],
            "guests": [g.to_dict() for g in self.guests],
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class EventTask(TimestampMixin, db.Model):
    __tablename__ = "event_tasks"

    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(
        db.Integer, db.ForeignKey("events.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title = db.Column(db.String(255), nullable=False)
    is_completed = db.Column(db.Boolean, default=False, nullable=False)
    due_date = db.Column(db.Date, nullable=True)

    event = db.relationship("Event", back_populates="tasks")

    def to_dict(self):
        return {
            "id": self.id,
            "event_id": self.event_id,
            "title": self.title,
            "is_completed": self.is_completed,
            "due_date": self.due_date.isoformat() if self.due_date else None,
        }


class EventExpense(TimestampMixin, db.Model):
    __tablename__ = "event_expenses"

    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(
        db.Integer, db.ForeignKey("events.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(80), nullable=False, default="General")
    amount = db.Column(db.Float, nullable=False)
    booking_id = db.Column(
        db.Integer, db.ForeignKey("bookings.id", ondelete="SET NULL"), nullable=True
    )

    event = db.relationship("Event", back_populates="expenses")

    def to_dict(self):
        return {
            "id": self.id,
            "event_id": self.event_id,
            "title": self.title,
            "category": self.category,
            "amount": self.amount,
            "booking_id": self.booking_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class EventGuest(TimestampMixin, db.Model):
    __tablename__ = "event_guests"

    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(
        db.Integer, db.ForeignKey("events.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name = db.Column(db.String(150), nullable=False)
    contact = db.Column(db.String(150), nullable=True)
    rsvp_status = db.Column(db.String(30), default="INVITED", nullable=False)

    event = db.relationship("Event", back_populates="guests")

    def to_dict(self):
        return {
            "id": self.id,
            "event_id": self.event_id,
            "name": self.name,
            "contact": self.contact,
            "rsvp_status": self.rsvp_status,
        }
