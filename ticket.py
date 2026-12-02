"""
Ticket hierarchy, pricing logic, and Registry + Factory (Group DNA A=2).
Group DNA: G02-A2B4-K28
Author: Syafiqah Maisarah Binti Abdul Samad (112507)
"""

from abc import ABC, abstractmethod
from exceptions import InvalidBookingError


# [R4] Abstract class with >= 2 @abstractmethod
class Ticket(ABC):
    """Abstract base class representing a Semenggoh admission ticket."""

    # [R2] Class attribute
    total_tickets_created = 0

    # [DNA-A2] Subclass registry stored as a class attribute
    _registry: dict[str, type["Ticket"]] = {}

    def __init__(self, ticket_id: str, base_price: float):
        """Initialize a ticket with an ID and validated base price."""
        self.ticket_id = ticket_id
        self.base_price = base_price  # Uses @property setter [R3]
        Ticket.total_tickets_created += 1

    def __init_subclass__(cls, **kwargs):
        """Automatically register concrete ticket subclasses in _registry."""
        super().__init_subclass__(**kwargs)
        key = cls.__name__.replace("Ticket", "").lower()
        if key:
            Ticket._registry[key] = cls

    # [DNA-A2] @classmethod factory creating the right subclass from a string
    @classmethod
    def create_from_type(cls, ticket_type: str, ticket_id: str, base_price: float, **kwargs) -> "Ticket":
        """Create a Ticket subclass instance from a string key using the class registry."""
        normalized = ticket_type.strip().lower()
        if normalized in ("child", "children"):
            normalized = "child"
        ticket_cls = cls._registry.get(normalized)
        if ticket_cls is None:
            available = ", ".join(sorted(cls._registry.keys()))
            raise InvalidBookingError(f"Unknown ticket type '{ticket_type}'. Available: {available}")
        return ticket_cls(ticket_id=ticket_id, base_price=base_price, **kwargs)

    # [R3] Private attribute with @property setter that rejects bad values
    @property
    def base_price(self) -> float:
        """Return the ticket's base price."""
        return self._base_price

    @base_price.setter
    def base_price(self, value: float):
        """Validate and set the base price."""
        if value <= 0:
            raise InvalidBookingError("Ticket base price must be greater than RM 0.")
        self._base_price = float(value)

    @abstractmethod
    def price(self) -> float:
        """Calculate the final ticket price."""
        pass

    @abstractmethod
    def describe(self) -> str:
        """Return a human-readable description of the ticket."""
        pass

    def apply_event_effect(self, event_name: str) -> str:
        """Default polymorphic reaction to a reserve random event [DNA-B4]."""
        return f"{self.describe()} | Event '{event_name}': standard rate active (RM {self.price():.2f})."


class AdultTicket(Ticket):
    """Concrete ticket class for adult visitors."""

    def __init__(self, ticket_id: str, base_price: float, adult_rate: float = 1.0):
        super().__init__(ticket_id, base_price)
        if adult_rate <= 0:
            raise InvalidBookingError("Adult rate must be positive.")
        self.adult_rate = float(adult_rate)

    def price(self) -> float:
        """Return calculated adult ticket price."""
        return round(self.base_price * self.adult_rate, 2)

    def describe(self) -> str:
        """Describe the adult ticket."""
        return f"Adult Ticket [{self.ticket_id}] - RM {self.price():.2f} (Rate: {self.adult_rate}x)"

    def apply_event_effect(self, event_name: str) -> str:
        """Polymorphic event reaction for AdultTicket [DNA-B4]."""
        if event_name == "Rainstorm":
            return f"{self.describe()} -> Rainstorm advisory: rain ponchos available at shelter."
        if event_name == "Orangutan Festival":
            return f"{self.describe()} -> Festival perk: complimentary conservation talk pass included."
        return f"{self.describe()} -> Trail maintenance: rerouted to viewing platform."


class ChildTicket(Ticket):
    """Concrete ticket class for child visitors with a maximum age limit."""

    def __init__(self, ticket_id: str, base_price: float, max_age: int = 12):
        super().__init__(ticket_id, base_price)
        self.max_age = max_age  # Uses @property setter [R3]

    # [R3] Private attribute with @property setter
    @property
    def max_age(self) -> int:
        """Return the maximum eligible age for a child ticket."""
        return self._max_age

    @max_age.setter
    def max_age(self, value: int):
        """Ensure max_age is between 1 and 17."""
        if not (1 <= int(value) <= 17):
            raise InvalidBookingError("Child ticket max_age must be between 1 and 17.")
        self._max_age = int(value)

    def price(self) -> float:
        """Return discounted child ticket price (50% of base)."""
        return round(self.base_price * 0.5, 2)

    def describe(self) -> str:
        """Describe the child ticket."""
        return f"Child Ticket [{self.ticket_id}] (Age <= {self.max_age}) - RM {self.price():.2f}"

    def apply_event_effect(self, event_name: str) -> str:
        """Polymorphic event reaction for ChildTicket [DNA-B4]."""
        if event_name == "Rainstorm":
            return f"{self.describe()} -> Rainstorm safety: children stay under covered boardwalk."
        if event_name == "Orangutan Festival":
            return f"{self.describe()} -> Festival perk: free wildlife activity sheet."
        return f"{self.describe()} -> Trail maintenance: guided indoor gallery activity."


class SeniorTicket(Ticket):
    """Concrete ticket class for senior visitors with a flat discount."""

    def __init__(self, ticket_id: str, base_price: float, discount: float = 1.0):
        super().__init__(ticket_id, base_price)
        if discount < 0 or discount >= base_price:
            raise InvalidBookingError("Senior discount must be non-negative and less than base price.")
        self.discount = float(discount)

    def price(self) -> float:
        """Return senior ticket price after discount."""
        return round(self.base_price - self.discount, 2)

    def describe(self) -> str:
        """Describe the senior ticket."""
        return f"Senior Ticket [{self.ticket_id}] (-RM {self.discount:.2f} discount) - RM {self.price():.2f}"

    def apply_event_effect(self, event_name: str) -> str:
        """Polymorphic event reaction for SeniorTicket [DNA-B4]."""
        if event_name == "Rainstorm":
            return f"{self.describe()} -> Rainstorm care: priority buggy shuttle to main gate."
        if event_name == "Orangutan Festival":
            return f"{self.describe()} -> Festival perk: reserved shaded seating."
        return f"{self.describe()} -> Trail maintenance: flat accessible route selected."


class StudentTicket(Ticket):
    """Concrete ticket class for students with a valid matric card."""

    def __init__(self, ticket_id: str, base_price: float, student_id: str = "MATRIC-DEFAULT", student_rate: float = 0.6):
        super().__init__(ticket_id, base_price)
        if not student_id or not student_id.strip():
            raise InvalidBookingError("Valid student matric ID is required for StudentTicket.")
        if not (0 < student_rate <= 1.0):
            raise InvalidBookingError("Student rate must be between 0 and 1.0.")
        self.student_id = student_id.strip()
        self.student_rate = float(student_rate)

    def price(self) -> float:
        """Return discounted student ticket price."""
        return round(self.base_price * self.student_rate, 2)

    def describe(self) -> str:
        """Describe the student ticket."""
        return f"Student Ticket [{self.ticket_id}] (Matric: {self.student_id}) - RM {self.price():.2f}"

    def apply_event_effect(self, event_name: str) -> str:
        """Polymorphic event reaction for StudentTicket [DNA-B4]."""
        if event_name == "Rainstorm":
            return f"{self.describe()} -> Rainstorm note: briefing moved to conservation hall."
        if event_name == "Orangutan Festival":
            return f"{self.describe()} -> Festival perk: student research poster showcase access."
        return f"{self.describe()} -> Trail maintenance: field observation notes session."

# [R6] Polymorphism loop calling price() & describe() across Ticket subclasses
def summarize_ticket_rates(tickets: list[Ticket]) -> list[str]:
    """Return formatted descriptions and prices polymorphically for a list of tickets."""
    return [f"{ticket.describe()} -> Final Price: RM {ticket.price():.2f}" for ticket in tickets]
