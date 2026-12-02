"""
Menu-driven CLI entry point for the Semenggoh Booking System.
Group DNA: G02-A2B4-K28 (A=2 Registry+Factory, B=4 Random Events with seed K=28)
Author: Bong Jia En (109216) & All Members
"""

from datetime import date
from exceptions import SemenggohError, InvalidPaymentError, InvalidBookingError
from ticket import Ticket, AdultTicket, ChildTicket, SeniorTicket, StudentTicket
from payment import Payment, DigitalPayment, CardPayment, QRPayment, WalletPayment
from booking import Visitor, Booking, BookingItem, Experience, Day, EventSimulator, DNA_SEED_K
from tour import TourRoute, Destination, WildlifeViewingArea, NatureTrail, EducationCentre, Animal, Booklet


def seed_sample_data():
    """Create initial sample objects across all 22 classes."""
    visit_day = Day("DAY01", date(2026, 12, 15))
    exp1 = Experience("EXP01", "Morning Orangutan Feeding", 60, visit_day)
    exp2 = Experience("EXP02", "Guided Rainforest Walk", 90, visit_day)

    booklet = Booklet("BK01", "Bornean Orangutan Guide", "Conservation facts on Pongo pygmaeus.")
    ritchie = Animal("AN01", "Ritchie", "Pongo pygmaeus", "Dominant male orangutan at Semenggoh.", booklet)

    viewing = WildlifeViewingArea("DST01", "Main Feeding Platform", "Primary viewing area for feeding sessions.")
    trail = NatureTrail("DST02", "Botanical & Wildlife Trail", "Shaded forest trail with native flora.", 1.8)
    trail.add_animal_and_booklet(ritchie, booklet)
    edu = EducationCentre("DST03", "Semenggoh Conservation Gallery", "Interactive exhibits on rehabilitation.", "Main Auditorium")

    route = TourRoute("RT01", "Full Semenggoh Explorer", 150)
    route.add_destination(viewing)
    route.add_destination(trail)
    route.add_destination(edu)

    simulator = EventSimulator(interval=3)
    return visit_day, [exp1, exp2], [viewing, trail, edu], route, ritchie, booklet, simulator


# [Step 2] OOP Tour menu option demonstrating R1 to R10 and Group DNA G02-A2B4-K28
def run_oop_tour():
    """Demonstrate R1 through R10 and Group DNA G02-A2B4-K28 sequentially."""
    print("\n" + "=" * 68)
    print("SEMENGGOH BOOKING SYSTEM - OOP TOUR (Group DNA: G02-A2B4-K28)")
    print("=" * 68)

    visit_day, experiences, destinations, route, ritchie, booklet, simulator = seed_sample_data()

    # [R1] 8+ classes working together
    print("\n[R1] Classes Working Together (22 UML classes collaborating):")
    visitor = Visitor("V001", "Lau Hiap Meng", 21, "012-3456789")
    booking = Booking("B001")
    t_student = Ticket.create_from_type("student", "T001", 10.0, student_id="24066791")
    booking.add_item(t_student, experiences[0], 2)
    visitor.make_booking(booking)
    print(" ", visitor.view_details())
    print(f"  Booking {booking.booking_id} Total: RM {booking.total_price:.2f} | {route.show_route()}")

    # [R2] __init__ in every class + class attributes
    print("\n[R2] __init__ & Class Attributes (Object Counters):")
    print(
        f"  Booking.total_bookings = {Booking.total_bookings}, "
        f"Visitor.visitor_count = {Visitor.visitor_count}, "
        f"Ticket.total_tickets_created = {Ticket.total_tickets_created}"
    )

    # [R3] Private attributes with @property setters rejecting bad values
    print("\n[R3] Encapsulation (@property setters rejecting invalid values):")
    try:
        t_student.base_price = -15.0
    except InvalidBookingError as err:
        print(f"  Rejected negative base_price -> {err}")

    # [R4] Abstract classes with @abstractmethod
    print("\n[R4] Abstract Base Classes (ABC + @abstractmethod):")
    try:
        Payment("P000", 10.0)
    except TypeError as err:
        print(f"  Cannot instantiate abstract Payment directly -> {err}")

    # [R5] Inheritance: parent -> child -> grandchild using super()
    print("\n[R5] 3-Level Inheritance (Payment -> DigitalPayment -> Card/QR/Wallet):")
    p_card = CardPayment("P001", 20.0, "REF1001", "4111222233334444", "Lau Hiap Meng")
    p_qr = QRPayment("P002", 15.0, "REF1002", "DUITNOW-9988")
    p_wallet = WalletPayment("P003", 12.0, "REF1003", "Sarawak Pay")
    for pay in (p_card, p_qr, p_wallet):
        print(" ", pay.process_payment())

    # [R6] Polymorphism loop calling same method on different objects
    print("\n[R6] Polymorphism (Calling price() & describe() across 4 Ticket subclasses):")
    ticket_list = [
        Ticket.create_from_type("adult", "T101", 10.0),
        Ticket.create_from_type("child", "T102", 10.0, max_age=12),
        Ticket.create_from_type("senior", "T103", 10.0, discount=2.0),
        Ticket.create_from_type("student", "T104", 10.0, student_id="109385"),
    ]
    for t in ticket_list:
        print(f"  {t.describe()} -> RM {t.price():.2f}")

    # [R7] @classmethod and @staticmethod used
    print("\n[R7] @classmethod & @staticmethod:")
    print(f"  @classmethod Booking.get_total_bookings() -> {Booking.get_total_bookings()}")
    print(f"  @staticmethod Day.validate_date(date(2026, 12, 15)) -> {Day.validate_date(visit_day.visit_date)}")

    # [R8] Custom exceptions (1 base + 2 children)
    print("\n[R8] Custom Exceptions (SemenggohError -> InvalidPaymentError / InvalidBookingError):")
    try:
        QRPayment("P999", -50.0, "REF999", "QR999")
    except InvalidPaymentError as err:
        print(f"  InvalidPaymentError caught: {err}")

    # [R9] & [R10] Menu separation & Multi-file structure with docstrings
    print("\n[R9] Menu Separation: main.py handles CLI menus separately from domain classes.")
    print("[R10] Multi-file Modules & Docstrings: exceptions.py, ticket.py, payment.py, booking.py, tour.py, main.py")
    print(f"  Sample Class Docstring (Booking): {Booking.__doc__}")

    # [DNA-A2] Registry + @classmethod factory
    print("\n[DNA-A2] Registry + Factory (Registered keys:", ", ".join(sorted(Ticket._registry.keys())), "):")
    factory_ticket = Ticket.create_from_type("senior", "T-DNA2", 10.0, discount=1.0)
    print(f"  Created via Ticket.create_from_type('senior', ...): {factory_ticket.describe()}")

    # [DNA-B4] Seeded random events (K=28) affecting objects polymorphically
    print(f"\n[DNA-B4] Seeded Random Events (seed={DNA_SEED_K}, polymorphic effects):")
    event_log = simulator.record_action_and_maybe_trigger(destinations + ticket_list, force_event="Orangutan Festival")
    if event_log:
        print(event_log)

    print("=" * 68 + "\n")


# [R9] Menu kept separate from domain classes
def main_menu():
    """Run the interactive menu loop for the Semenggoh Booking System."""
    visit_day, experiences, destinations, route, ritchie, booklet, simulator = seed_sample_data()
    bookings: list[Booking] = []

    while True:
        print("\n--- SEMENGGOH BOOKING SYSTEM (G02-A2B4-K28) ---")
        print("1. Make a Booking")
        print("2. Explore Destinations & Wildlife")
        print("3. Process Payment for a Booking")
        print("4. View Ticket Rates (Polymorphism Demo)")
        print("5. View System Summary (@classmethod & Counters)")
        print("6. Run OOP Tour (R1 - R10 & Group DNA)")
        print("0. Exit")

        choice = input("Select an option: ").strip()

        try:
            if choice == "1":
                vid = input("Visitor ID: ").strip() or "V100"
                name = input("Visitor Name: ").strip() or "Guest"
                age = int(input("Visitor Age: ").strip())
                phone = input("Phone Number: ").strip() or "010-0000000"
                visitor = Visitor(vid, name, age, phone)

                print("Ticket Types: 1=Adult (RM10), 2=Child (RM5), 3=Senior (RM9), 4=Student (RM6)")
                t_choice = input("Choose ticket type (1-4): ").strip()
                t_id = f"T-{len(bookings)+1}"
                if t_choice == "1":
                    ticket = Ticket.create_from_type("adult", t_id, 10.0)
                elif t_choice == "2":
                    ticket = Ticket.create_from_type("child", t_id, 10.0)
                elif t_choice == "3":
                    ticket = Ticket.create_from_type("senior", t_id, 10.0, discount=1.0)
                elif t_choice == "4":
                    sid = input("Enter Student Matric ID: ").strip()
                    ticket = Ticket.create_from_type("student", t_id, 10.0, student_id=sid)
                else:
                    raise InvalidBookingError("Invalid ticket type selected.")

                qty = int(input("Quantity: ").strip())
                booking = Booking(f"BK-{Booking.get_total_bookings() + 1:03d}")
                booking.add_item(ticket, experiences[0], qty)
                visitor.make_booking(booking)
                bookings.append(booking)
                print(f"Success! {visitor.register()}")
                print(f"Created {booking.booking_id} | Total Price: RM {booking.total_price:.2f}")

                # [DNA-B4] Every few actions, a seeded random event may occur
                ev = simulator.record_action_and_maybe_trigger(destinations + [ticket])
                if ev:
                    print("\n" + ev)

            elif choice == "2":
                print("\n--- Tour Route & Destinations ---")
                print(route.show_route())
                for dest in destinations:
                    print(" -", dest.visit_info())
                print("Featured Wildlife:", ritchie.describe())
                print("Booklet Info:", booklet.show_information())

            elif choice == "3":
                if not bookings:
                    print("No bookings available yet. Please create a booking first (Option 1).")
                    continue
                latest = bookings[-1]
                print(f"Paying for {latest.booking_id} (Amount Due: RM {latest.total_price:.2f})")
                method = input("Payment Method (1=Card, 2=QR, 3=Wallet): ").strip()
                ref = input("Transaction Reference (min 4 chars): ").strip()
                if method == "1":
                    cnum = input("Card Number (12+ digits): ").strip()
                    cholder = input("Card Holder Name: ").strip()
                    pay = CardPayment(f"PAY-{Payment.total_payments+1}", latest.total_price, ref, cnum, cholder)
                elif method == "2":
                    qref = input("QR Reference: ").strip()
                    pay = QRPayment(f"PAY-{Payment.total_payments+1}", latest.total_price, ref, qref)
                elif method == "3":
                    wtype = input("Wallet Type (e.g. Sarawak Pay / TnG): ").strip()
                    pay = WalletPayment(f"PAY-{Payment.total_payments+1}", latest.total_price, ref, wtype)
                else:
                    raise InvalidPaymentError("Invalid payment method selected.")
                print(pay.process_payment())
                print(pay.payment_receipt())

            elif choice == "4":
                print("\n--- Ticket Rates ---")
                sample_tickets = [
                    Ticket.create_from_type("adult", "T-A", 10.0),
                    Ticket.create_from_type("child", "T-C", 10.0),
                    Ticket.create_from_type("senior", "T-SR", 10.0, discount=1.0),
                    Ticket.create_from_type("student", "T-ST", 10.0, student_id="UM-2026"),
                ]
                for t in sample_tickets:
                    print(" -", t.describe())

            elif choice == "5":
                print(f"Total Visitors: {Visitor.visitor_count}")
                print(f"Total Bookings (@classmethod): {Booking.get_total_bookings()}")
                print(f"Total Tickets Created: {Ticket.total_tickets_created}")
                print(f"Total Payments Processed: {Payment.total_payments}")

            elif choice == "6":
                run_oop_tour()

            elif choice == "0":
                print("Thank you for visiting Semenggoh Nature Reserve!")
                break
            else:
                print("Invalid option. Please choose 0-6.")

        except (SemenggohError, ValueError) as e:
            # [R8] Program never crashes on bad input
            print(f"[Handled Error] {e}")


if __name__ == "__main__":
    main_menu()
