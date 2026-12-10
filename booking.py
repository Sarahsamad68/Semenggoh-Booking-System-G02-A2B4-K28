"""Booking, composition, visitor, schedule, and event simulation classes (# [R1]–# [R10])."""

from datetime import date
from exceptions import InvalidBookingError


class Day:
    """Represents a visit day and operating schedule for Semenggoh Nature Reserve."""

    def __init__(self, day_id, visit_date, opening_time="08:00 AM", closing_time="04:00 PM"):
        if not str(day_id).strip():
            raise InvalidBookingError("Day ID cannot be empty.")
        if not self.validate_date(visit_date):
            raise InvalidBookingError("Invalid visit date provided.")
        self._day_id = str(day_id).strip()
        self._visit_date = visit_date
        self.opening_time = opening_time
        self.closing_time = closing_time

    @property
    def day_id(self):
        return self._day_id

    @day_id.setter
    def day_id(self, value):
        if not str(value).strip():
            raise InvalidBookingError("Day ID cannot be empty.")
        self._day_id = str(value).strip()

    @property
    def visit_date(self):
        return self._visit_date

    @staticmethod
    def validate_date(visit_date):
        """Validate that visit_date is a date object or ISO YYYY-MM-DD string (# [R7])."""
        if isinstance(visit_date, date):
            return True
        if isinstance(visit_date, str):
            try:
                date.fromisoformat(visit_date.strip())
                return True
            except ValueError:
                return False
        return False

    def check_availability(self):
        return f"Semenggoh open on {self.visit_date} ({self.opening_time} - {self.closing_time})"


class Experience:
    """Represents a scheduled feeding session or guided trail walk."""

    def __init__(self, exp_id, experience_name, duration_mins, day):
        if not str(exp_id).strip() or not str(experience_name).strip():
            raise InvalidBookingError("Experience ID and name are required.")
        if int(duration_mins) <= 0:
            raise InvalidBookingError("Experience duration must be positive.")
        self.exp_id = str(exp_id).strip()
        self.experience_name = str(experience_name).strip()
        self.duration_mins = int(duration_mins)
        self.day = day

    def describe(self):
        return f"{self.experience_name} ({self.duration_mins} mins)"


class BookingItem:
    """Line item inside a Booking (composition child of Booking)."""

    def __init__(self, ticket, experience, quantity):
        if int(quantity) <= 0:
            raise InvalidBookingError("Quantity must be greater than 0.")
        self.ticket = ticket
        self.experience = experience
        self.quantity = int(quantity)
        self.subtotal = self.calculate_subtotal()

    def calculate_subtotal(self):
        self.subtotal = round(float(self.ticket.price) * self.quantity, 2)
        return self.subtotal


class Booking:
    """Represents a visitor reservation owning one or more BookingItem objects."""

    _total_bookings = 0

    def __init__(self, booking_id):
        if not str(booking_id).strip():
            raise InvalidBookingError("Booking ID cannot be empty.")
        self.booking_id = str(booking_id).strip()
        self.status = "CONFIRMED"
        self.items = []
        self.total_price = 0.0
        Booking._total_bookings += 1

    @classmethod
    def get_total_bookings(cls):
        """Return total number of bookings created (# [R7])."""
        return cls._total_bookings

    def add_item(self, ticket, experience, qty):
        item = BookingItem(ticket, experience, qty)
        self.items.append(item)
        self.calculate_total()
        return item

    def calculate_total(self):
        self.total_price = round(sum(item.subtotal for item in self.items), 2)
        return self.total_price

    def cancel(self):
        self.status = "CANCELLED"


class Visitor:
    """Represents a sanctuary visitor who can register and make bookings."""

    visitor_count = 0

    def __init__(self, visitor_id, name, age, phone="N/A"):
        if not str(visitor_id).strip():
            raise InvalidBookingError("Visitor ID cannot be empty.")
        if not str(name).strip():
            raise InvalidBookingError("Visitor name cannot be empty.")
        if int(age) < 0 or int(age) > 120:
            raise InvalidBookingError("Visitor age must be between 0 and 120.")
        self._visitor_id = str(visitor_id).strip()
        self.name = str(name).strip()
        self.age = int(age)
        self.phone = str(phone).strip() or "N/A"
        self.bookings = []
        Visitor.visitor_count += 1

    @property
    def visitor_id(self):
        return self._visitor_id

    @visitor_id.setter
    def visitor_id(self, value):
        if not str(value).strip():
            raise InvalidBookingError("Visitor ID cannot be empty.")
        self._visitor_id = str(value).strip()

    def make_booking(self, booking):
        self.bookings.append(booking)

    def view_details(self):
        return f"Visitor {self.visitor_id}: {self.name} (Age: {self.age}, Bookings: {len(self.bookings)})"


class EventSimulator:
    """Simulates periodic wildlife field notices during booking interactions (Group DNA G02-A2B4-K28)."""

    def __init__(self, interval=2):
        if int(interval) <= 0:
            raise InvalidBookingError("Simulator interval must be at least 1.")
        self.interval = int(interval)
        self.counter = 0

    def record_action_and_maybe_trigger(self, targets):
        self.counter += 1
        if self.counter % self.interval == 0:
            return (
                "Field Notice: Semi-wild orangutans spotted near canopy branches ahead of feeding "
                "(sightings are never guaranteed)."
            )
        return None
