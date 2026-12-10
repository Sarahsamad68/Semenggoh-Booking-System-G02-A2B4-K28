"""Ticket domain classes with abstraction, inheritance, polymorphism, and factory methods (# [R1]–# [R10])."""

from abc import ABC, abstractmethod
from exceptions import InvalidBookingError


class Ticket(ABC):
    """Abstract base class representing an entry ticket to Semenggoh Nature Reserve."""

    total_tickets_created = 0

    def __init__(self, ticket_id, base_price=10.0):
        if not str(ticket_id).strip():
            raise InvalidBookingError("Ticket ID cannot be empty.")
        if float(base_price) < 0:
            raise InvalidBookingError("Base ticket price cannot be negative.")
        self._ticket_id = str(ticket_id).strip()
        self._base_price = float(base_price)
        Ticket.total_tickets_created += 1

    @property
    def ticket_id(self):
        return self._ticket_id

    @property
    def base_price(self):
        return self._base_price

    @base_price.setter
    def base_price(self, value):
        if float(value) < 0:
            raise InvalidBookingError("Base ticket price cannot be negative.")
        self._base_price = float(value)

    @property
    @abstractmethod
    def price(self):
        """Return final payable ticket price in RM."""

    @abstractmethod
    def describe(self):
        """Return human-readable summary of the ticket."""

    @classmethod
    def create_from_type(cls, t_type, ticket_id, base_price=10.0, student_id=None, discount=1.0):
        """Factory classmethod creating the appropriate Ticket subclass (# [R7])."""
        kind = str(t_type).strip().lower()
        if kind == "adult":
            return AdultTicket(ticket_id, base_price)
        if kind == "child":
            return ChildTicket(ticket_id, base_price)
        if kind == "senior":
            return SeniorTicket(ticket_id, base_price, discount=discount)
        if kind == "student":
            return StudentTicket(ticket_id, base_price, student_id=student_id)
        raise InvalidBookingError(f"Unsupported ticket category: {t_type}")


class AdultTicket(Ticket):
    """Standard adult admission ticket."""

    def __init__(self, ticket_id, base_price=10.0, adult_rate=1.0):
        super().__init__(ticket_id, base_price)
        if float(adult_rate) <= 0:
            raise InvalidBookingError("Adult rate multiplier must be positive.")
        self._adult_rate = float(adult_rate)

    @property
    def price(self):
        return round(self.base_price * self._adult_rate, 2)

    def describe(self):
        return f"Adult Ticket ({self.ticket_id}) [RM {self.price:.2f}]"


class ChildTicket(Ticket):
    """Discounted child admission ticket (50% off base price)."""

    def __init__(self, ticket_id, base_price=10.0, max_age=12):
        super().__init__(ticket_id, base_price)
        if int(max_age) <= 0 or int(max_age) > 17:
            raise InvalidBookingError("Child max_age must be between 1 and 17.")
        self._max_age = int(max_age)

    @property
    def max_age(self):
        return self._max_age

    @max_age.setter
    def max_age(self, value):
        if int(value) <= 0 or int(value) > 17:
            raise InvalidBookingError("Child max_age must be between 1 and 17.")
        self._max_age = int(value)

    @property
    def price(self):
        return round(self.base_price * 0.5, 2)

    def describe(self):
        return f"Child Ticket (<= {self.max_age} yrs, {self.ticket_id}) [RM {self.price:.2f}]"


class SeniorTicket(Ticket):
    """Discounted senior citizen admission ticket (RM 1.00 off by default)."""

    def __init__(self, ticket_id, base_price=10.0, discount=1.0):
        super().__init__(ticket_id, base_price)
        if float(discount) < 0 or float(discount) > self.base_price:
            raise InvalidBookingError("Senior discount must be between 0 and base price.")
        self._discount = float(discount)

    @property
    def price(self):
        return round(max(0.0, self.base_price - self._discount), 2)

    def describe(self):
        return f"Senior Ticket ({self.ticket_id}, RM {self._discount:.2f} off) [RM {self.price:.2f}]"


class StudentTicket(Ticket):
    """Discounted student admission ticket requiring a valid Matric ID (40% off)."""

    def __init__(self, ticket_id, base_price=10.0, student_id=None, student_rate=0.6):
        super().__init__(ticket_id, base_price)
        if not student_id or not str(student_id).strip():
            raise InvalidBookingError("Student Matric ID is required for StudentTicket.")
        if not (0 < float(student_rate) <= 1.0):
            raise InvalidBookingError("Student rate must be between 0 and 1.")
        self._student_id = str(student_id).strip()
        self._student_rate = float(student_rate)

    @property
    def student_id(self):
        return self._student_id

    @property
    def price(self):
        return round(self.base_price * self._student_rate, 2)

    def describe(self):
        return f"Student Ticket (ID: {self.student_id}) [RM {self.price:.2f}]"
