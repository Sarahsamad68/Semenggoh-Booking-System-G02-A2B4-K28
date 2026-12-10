"""Tour routes, destinations, orangutan profiles, and field booklet domain classes (# [R1]–# [R10])."""

from abc import ABC, abstractmethod
from exceptions import InvalidBookingError


class Booklet:
    """Digital conservation field booklet associated with Semenggoh wildlife and trails."""

    def __init__(self, booklet_id, title, summary):
        if not str(booklet_id).strip() or not str(title).strip():
            raise InvalidBookingError("Booklet ID and title are required.")
        self.booklet_id = str(booklet_id).strip()
        self.title = str(title).strip()
        self.summary = str(summary).strip()

    def show_information(self):
        return f"{self.title}: {self.summary}"


class Animal:
    """Represents a named semi-wild Bornean orangutan resident at Semenggoh Nature Reserve."""

    def __init__(self, animal_id, name, species="Pongo pygmaeus", bio="", booklet=None):
        if not str(animal_id).strip() or not str(name).strip():
            raise InvalidBookingError("Animal ID and name are required.")
        self.animal_id = str(animal_id).strip()
        self.name = str(name).strip()
        self.animal_name = self.name
        self.species = str(species).strip()
        self.bio = str(bio).strip()
        self.booklet = booklet

    def describe(self):
        return f"{self.name} ({self.species}) - {self.bio}"


class Destination(ABC):
    """Abstract base class for points of interest inside Semenggoh Nature Reserve (# [R4])."""

    def __init__(self, dest_id, name, description):
        if not str(dest_id).strip() or not str(name).strip():
            raise InvalidBookingError("Destination ID and name are required.")
        self.dest_id = str(dest_id).strip()
        self.name = str(name).strip()
        self.description = str(description).strip()

    @abstractmethod
    def visit_info(self):
        """Return visitor information for this destination."""

    @abstractmethod
    def display_details(self):
        """Return detailed structured description of this destination."""


class WildlifeViewingArea(Destination):
    """Observation platform for scheduled orangutan feeding sessions."""

    def visit_info(self):
        return self.description

    def display_details(self):
        return f"[Viewing Area {self.dest_id}] {self.name}: {self.description}"


class NatureTrail(Destination):
    """Guided rainforest trail with validated trail length in kilometres."""

    def __init__(self, dest_id, name, description, trail_length=1.8):
        super().__init__(dest_id, name, description)
        if float(trail_length) <= 0:
            raise InvalidBookingError("Trail length must be greater than 0 km.")
        self._trail_length = float(trail_length)
        self.featured_animals = []
        self.booklets = []

    @property
    def trail_length(self):
        return self._trail_length

    @trail_length.setter
    def trail_length(self, value):
        if float(value) <= 0:
            raise InvalidBookingError("Trail length must be greater than 0 km.")
        self._trail_length = float(value)

    def add_animal_and_booklet(self, animal, booklet):
        self.featured_animals.append(animal)
        self.booklets.append(booklet)

    def visit_info(self):
        return f"{self.description} (Trail length: {self.trail_length:.1f} km)"

    def display_details(self):
        return f"[Nature Trail {self.dest_id}] {self.name} ({self.trail_length:.1f} km): {self.description}"


class EducationCentre(Destination):
    """Conservation and research exhibition hall at Semenggoh."""

    def __init__(self, dest_id, name, description, facility_name="Main Conservation Hall"):
        super().__init__(dest_id, name, description)
        if not str(facility_name).strip():
            raise InvalidBookingError("Facility name cannot be empty.")
        self._facility_name = str(facility_name).strip()

    @property
    def facility_name(self):
        return self._facility_name

    @facility_name.setter
    def facility_name(self, value):
        if not str(value).strip():
            raise InvalidBookingError("Facility name cannot be empty.")
        self._facility_name = str(value).strip()

    def visit_info(self):
        return f"{self.description} (Location: {self.facility_name})"

    def display_details(self):
        return f"[Education Centre {self.dest_id}] {self.name} @ {self.facility_name}: {self.description}"


class TourRoute:
    """Aggregates multiple Destination stops into a guided Semenggoh tour route."""

    def __init__(self, route_id, title, duration_mins):
        if not str(route_id).strip() or not str(title).strip():
            raise InvalidBookingError("Route ID and title are required.")
        if int(duration_mins) <= 0:
            raise InvalidBookingError("Route duration must be positive.")
        self.route_id = str(route_id).strip()
        self.title = str(title).strip()
        self.duration_mins = int(duration_mins)
        self.destinations = []

    def add_destination(self, dest):
        if not isinstance(dest, Destination):
            raise InvalidBookingError("Only Destination instances can be added to a TourRoute.")
        self.destinations.append(dest)

    def show_route(self):
        names = [d.name for d in self.destinations]
        return f"{self.title} ({self.duration_mins} mins): " + " -> ".join(names)
