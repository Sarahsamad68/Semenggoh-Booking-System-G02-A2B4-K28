"""
Tour routes, destinations, wildlife animals, and educational booklets.
Group DNA: G02-A2B4-K28
Author: Bong Jia En (109216)
"""

from abc import ABC, abstractmethod
from exceptions import InvalidBookingError


class Booklet:
    """Educational booklet containing information about Semenggoh wildlife."""

    # [R2] Class attribute
    total_booklets = 0

    def __init__(self, booklet_id: str, title: str, content: str):
        """Initialize an educational booklet."""
        self.booklet_id = booklet_id
        self.title = title
        self.content = content
        self.animals: list["Animal"] = []
        Booklet.total_booklets += 1

    def view_booklet(self) -> str:
        """Return booklet header summary."""
        return f"Booklet [{self.booklet_id}]: {self.title}"

    def show_information(self) -> str:
        """Return full booklet content and linked animals."""
        animal_names = ", ".join(a.animal_name for a in self.animals) or "General Wildlife"
        return f"{self.title} ({animal_names}): {self.content}"


class Animal:
    """Represents a wildlife species/individual at Semenggoh linked to a Booklet."""

    # [R2] Class attribute
    total_animals = 0

    def __init__(self, animal_id: str, animal_name: str, species: str, description: str, booklet: Booklet = None):
        """Initialize an animal profile and link bidirectional Booklet association."""
        self.animal_id = animal_id
        self.animal_name = animal_name
        self.species = species
        self.description = description
        self.booklet = booklet
        if booklet is not None and self not in booklet.animals:
            booklet.animals.append(self)
        Animal.total_animals += 1

    def display_info(self) -> str:
        """Return concise animal info."""
        return f"{self.animal_name} ({self.species}) - {self.description}"

    def describe(self) -> str:
        """Return animal info including associated booklet title."""
        booklet_title = self.booklet.title if self.booklet else "No Booklet"
        return f"[{self.animal_id}] {self.animal_name} ({self.species}) | Ref: {booklet_title}"


# [R4] Abstract class with >= 2 @abstractmethod
class Destination(ABC):
    """Abstract base class for destinations inside Semenggoh Nature Reserve."""

    # [R2] Class attribute
    total_destinations = 0

    def __init__(self, destination_id: str, name: str, description: str):
        """Initialize common destination attributes."""
        self.destination_id = destination_id
        self.name = name
        self.description = description
        Destination.total_destinations += 1

    @abstractmethod
    def visit_info(self) -> str:
        """Return visitor guidelines/info for this destination."""
        pass

    @abstractmethod
    def display_details(self) -> str:
        """Return full destination details."""
        pass

    def apply_event_effect(self, event_name: str) -> str:
        """Polymorphic reaction of a Destination to a seeded random event [DNA-B4]."""
        return f"Destination '{self.name}' during '{event_name}': {self.visit_info()}"


class WildlifeViewingArea(Destination):
    """Concrete destination for observing semi-wild orangutans."""

    def __init__(self, destination_id: str, name: str, description: str):
        super().__init__(destination_id, name, description)

    def visit_info(self) -> str:
        """Return viewing platform rules."""
        return f"Viewing Area [{self.name}]: Keep silent and maintain 7m distance from orangutans."

    def display_details(self) -> str:
        """Return full details for WildlifeViewingArea."""
        return f"{self.name} ({self.destination_id}): {self.description}"

    def apply_event_effect(self, event_name: str) -> str:
        """Polymorphic reaction for WildlifeViewingArea [DNA-B4]."""
        if event_name == "Rainstorm":
            return f"Viewing Area '{self.name}' -> Rainstorm: covered platform open, keep camera dry."
        if event_name == "Orangutan Festival":
            return f"Viewing Area '{self.name}' -> Festival: ranger spotlight talk every 30 mins."
        return f"Viewing Area '{self.name}' -> Trail Maintenance: standard platform rules apply."


class NatureTrail(Destination):
    """Concrete destination representing a forest trail with animals and booklets."""

    def __init__(self, destination_id: str, name: str, description: str, trail_length: float):
        super().__init__(destination_id, name, description)
        self.trail_length = trail_length  # Uses @property setter [R3]
        self.animals: list[Animal] = []
        self.booklets: list[Booklet] = []

    # [R3] Private attribute with @property setter
    @property
    def trail_length(self) -> float:
        """Return trail length in kilometers."""
        return self._trail_length

    @trail_length.setter
    def trail_length(self, value: float):
        """Ensure trail length is positive."""
        if float(value) <= 0:
            raise InvalidBookingError("Trail length must be greater than 0 km.")
        self._trail_length = float(value)

    def add_animal_and_booklet(self, animal: Animal, booklet: Booklet):
        """Link an animal and booklet to this nature trail."""
        self.animals.append(animal)
        if booklet not in self.booklets:
            self.booklets.append(booklet)

    def visit_info(self) -> str:
        """Return hiking advisory for the trail."""
        return f"Nature Trail [{self.name}] ({self.trail_length} km): Wear proper hiking shoes."

    def display_details(self) -> str:
        """Return trail details and spotted wildlife count."""
        return f"{self.name} ({self.trail_length} km): {self.description} | Animals logged: {len(self.animals)}"

    def apply_event_effect(self, event_name: str) -> str:
        """Polymorphic reaction for NatureTrail [DNA-B4]."""
        if event_name == "Rainstorm":
            return f"Nature Trail '{self.name}' -> Rainstorm: slippery boardwalks; caution advised."
        if event_name == "Orangutan Festival":
            return f"Nature Trail '{self.name}' -> Festival: guided wildlife spotting walk active."
        return f"Nature Trail '{self.name}' -> Trail Maintenance: short loop ({round(self.trail_length * 0.5, 2)} km) open."


class EducationCentre(Destination):
    """Concrete destination representing an exhibition or conservation gallery."""

    def __init__(self, destination_id: str, name: str, description: str, facility_name: str):
        super().__init__(destination_id, name, description)
        self.facility_name = facility_name

    def visit_info(self) -> str:
        """Return visitor info for the education centre."""
        return f"Education Centre [{self.name}] - Facility: {self.facility_name} (Air-conditioned gallery)."

    def display_details(self) -> str:
        """Return full details for EducationCentre."""
        return f"{self.name} ({self.facility_name}): {self.description}"

    def apply_event_effect(self, event_name: str) -> str:
        """Polymorphic reaction for EducationCentre [DNA-B4]."""
        if event_name == "Rainstorm":
            return f"Education Centre '{self.name}' -> Rainstorm: designated indoor shelter zone."
        if event_name == "Orangutan Festival":
            return f"Education Centre '{self.name}' -> Festival: hosting conservation film screening."
        return f"Education Centre '{self.name}' -> Trail Maintenance: exhibition open as usual."


class TourRoute:
    """Aggregates multiple Destination stops into a guided tour route."""

    # [R2] Class attribute
    total_routes = 0

    def __init__(self, route_id: str, route_name: str, duration: int):
        """Initialize a tour route."""
        self.route_id = route_id
        self.route_name = route_name
        self.duration = int(duration)
        self.destinations: list[Destination] = []
        TourRoute.total_routes += 1

    def add_destination(self, destination: Destination):
        """Aggregate a Destination into the route."""
        self.destinations.append(destination)

    def show_route(self) -> str:
        """Return formatted route itinerary."""
        stops = " -> ".join(d.name for d in self.destinations) or "No stops added"
        return f"Route [{self.route_id}] {self.route_name} ({self.duration} mins): {stops}"

    def calculate_destination(self) -> int:
        """Return total number of destinations in this route."""
        return len(self.destinations)
