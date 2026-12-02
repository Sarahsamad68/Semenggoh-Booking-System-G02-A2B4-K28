"""
Core booking, visitor, experience, schedule, and seeded random event engine.
Group DNA: G02-A2B4-K28 (B=4 Random events using random.seed(28))
Author: Tracy Camilia Anak Tony (112620)
"""

import random
from datetime import date
from exceptions import InvalidBookingError
from ticket import Ticket


# [DNA-B4] Seeded random event engine with K = 28 (from G02-A2B4-K28)
DNA_SEED_K = 28
random.seed(DNA_SEED_K)


class EventSimulator:
    """Triggers a random reserve event every few actions and applies it polymorphically."""

    # [R2] Class attribute
    action_counter = 0
    EVENTS = ["Rainstorm", "Orangutan Festival", "Trail Maintenance"]

    def __init__(self, interval: int = 3):
        """Initialize simulator to trigger an event every `interval` actions."""
        self.interval = max(1, int(interval))
        self.last_event: str | None = None

    def record_action_and_maybe_trigger(self, affected_objects: list, force_event: str | None = None) -> str | None:
        """Increment action count; every `interval` actions, trigger a seeded random event [DNA-B4]."""
        EventSimulator.action_counter += 1
        if force_event is not None or (EventSimulator.action_counter % self.interval == 0):
            event_name = force_event if force_event is not None else random.choice(self.EVENTS)
            self.last_event = event_name
            results = [f"[DNA-B4] Random Event Triggered: '{event_name}' (seed={DNA_SEED_K}, action #{EventSimulator.action_counter})"]
            for obj in affected_objects:
                if hasattr(obj, "apply_event_effect"):
                    results.append("  -> " + obj.apply_event_effect(event_name))
            return "\n".join(results)
        return None


class Day:
    """Represents an operating day at Semenggoh Nature Reserve."""

    # [R2] Class attribute
    scheduled_days = 0

    def __init__(self, day_id: str, visit_date: date, opening_time: str = "08:00", closing_time: str = "16:00"):
        """Initialize an operating day."""
        if not Day.validate_date(visit_date):
            raise InvalidBookingError("Visit date must be a valid datetime.date object.")
        self.day_id = day_id
        self.visit_date = visit_date
        self.opening_time = opening_time
        self.closing_time = closing_time
        Day.scheduled_days += 1

    def check_availability(self) -> bool:
        """Check whether the visit date is open for visitors."""
        return True

    # [R7] @staticmethod used for date validation
    @staticmethod
    def validate_date(visit_date: date) -> bool:
        """Validate that the provided visit_date is a proper date instance."""
        return isinstance(visit_date, date)


class Experience:
    """Represents a wildlife experience session (e.g., Orangutan Feeding)."""

    # [R2] Class attribute
    total_experiences = 0

    def __init__(self, experience_id: str, experience_name: str, duration: int, day: Day = None):
        """Initialize an experience session."""
        if duration <= 0:
            raise InvalidBookingError("Experience duration must be positive (in minutes).")
        self.experience_id = experience_id
        self.experience_name = experience_name
        self.duration = int(duration)
        self.day = day
        Experience.total_experiences += 1

    def display_experience(self) -> str:
        """Return formatted experience summary."""
        date_str = str(self.day.visit_date) if self.day else "Daily"
        return f"{self.experience_name} ({self.duration} mins) - Available: {date_str}"

    def describe(self) -> str:
        """Return detailed experience description."""
        return f"[{self.experience_id}] {self.experience_name}: {self.duration}-minute guided session."


class BookingItem:
    """Line item inside a Booking linking a Ticket and Experience with quantity."""

    # [R2] Class attribute
    total_items = 0

    def __init__(self, ticket: Ticket, experience: Experience, quantity: int):
        """Initialize a booking line item and compute subtotal."""
        if quantity <= 0:
            raise InvalidBookingError("Booking item quantity must be at least 1.")
        self.ticket = ticket
        self.experience = experience
        self.quantity = int(quantity)
        self.subtotal = self.calculate_subtotal()
        BookingItem.total_items += 1

    def calculate_subtotal(self) -> float:
        """Compute subtotal based on ticket price and quantity."""
        self.subtotal = round(self.ticket.price() * self.quantity, 2)
        return self.subtotal


class Booking:
    """Represents a visitor's booking composed of BookingItems and Tickets."""

    # [R2] Class attribute
    total_bookings = 0

    def __init__(self, booking_id: str, status: str = "Confirmed"):
        """Initialize a booking container."""
        self.booking_id = booking_id
        self.status = status
        self.items: list[BookingItem] = []
        self.tickets: list[Ticket] = []
        self.total_price = 0.0
        Booking.total_bookings += 1

    def add_item(self, ticket: Ticket, experience: Experience, quantity: int) -> BookingItem:
        """Create and attach a BookingItem (composition) and recalculate total."""
        item = BookingItem(ticket, experience, quantity)
        self.items.append(item)
        self.tickets.append(ticket)
        self.calculate_total()
        return item

    def calculate_total(self) -> float:
        """Sum subtotals of all booking items."""
        self.total_price = round(sum(item.calculate_subtotal() for item in self.items), 2)
        return self.total_price

    def cancel(self) -> str:
        """Cancel the booking."""
        self.status = "Cancelled"
        return f"Booking {self.booking_id} has been cancelled."

    # [R7] @classmethod used to report total bookings created
    @classmethod
    def get_total_bookings(cls) -> int:
        """Return total number of Booking instances created."""
        return cls.total_bookings


class Visitor:
    """Represents a visitor who registers, makes bookings, and submits payments."""

    # [R2] Class attribute
    visitor_count = 0

    def __init__(self, visitor_id: str, name: str, age: int, phone: str):
        """Initialize a visitor with validated age."""
        self.visitor_id = visitor_id
        self.name = name
        self.age = age  # Uses @property setter [R3]
        self.phone = phone
        self.bookings: list[Booking] = []
        self.payments = []
        Visitor.visitor_count += 1

    # [R3] Private attribute with @property setter
    @property
    def age(self) -> int:
        """Return visitor age."""
        return self._age

    @age.setter
    def age(self, value: int):
        """Validate visitor age is realistic."""
        if not (0 <= int(value) <= 120):
            raise InvalidBookingError("Visitor age must be between 0 and 120.")
        self._age = int(value)

    def register(self) -> str:
        """Confirm visitor registration."""
        return f"Visitor {self.name} (ID: {self.visitor_id}, Age: {self.age}) registered."

    def make_booking(self, booking: Booking):
        """Attach a Booking to this visitor."""
        self.bookings.append(booking)

    def view_details(self) -> str:
        """Return formatted visitor profile and booking count."""
        return (
            f"Visitor: {self.name} [{self.visitor_id}] | Age: {self.age} | "
            f"Phone: {self.phone} | Bookings: {len(self.bookings)}"
        )
