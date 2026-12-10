"""Command-Line Interface & OOP Tour ([R1]-[R10]) for Semenggoh Wildlife Guardian (# [R9], # [R10])."""

from datetime import date
from exceptions import SemenggohError, InvalidBookingError, InvalidPaymentError
from ticket import Ticket, AdultTicket, ChildTicket, SeniorTicket, StudentTicket
from payment import Payment, DigitalPayment, CardPayment, QRPayment, WalletPayment
from booking import Visitor, Booking, BookingItem, Experience, Day, EventSimulator
from tour import (
    TourRoute,
    Destination,
    WildlifeViewingArea,
    NatureTrail,
    EducationCentre,
    Animal,
    Booklet,
)


def run_oop_tour():
    """Sequentially demonstrate requirements [R1] through [R10] and Group DNA G02-A2B4-K28."""
    print("=== SEMENGGOH WILDLIFE GUARDIAN — OOP TOUR (DNA G02-A2B4-K28) ===")

    # [R1] 22 Cooperating Classes
    print(
        "[R1] Cooperating Classes (22 classes): Visitor, Booking, BookingItem, Experience, Day, "
        "Payment->DigitalPayment->Card/QR/WalletPayment, Ticket->Adult/Child/Senior/StudentTicket, "
        "TourRoute, Destination->WildlifeViewingArea/NatureTrail/EducationCentre, Animal, Booklet."
    )

    # [R2] __init__ & Class Counters
    v1 = Visitor("V-001", "Christine Kee Yan Xin", 21, "012-3456789")
    t_adult = Ticket.create_from_type("adult", "T-001", 10.0)
    t_student = Ticket.create_from_type("student", "T-002", 10.0, student_id="109385")
    print(
        f"[R2] __init__ & Class Counters: Visitor.visitor_count={Visitor.visitor_count} | "
        f"Ticket.total_tickets_created={Ticket.total_tickets_created}"
    )

    # [R3] Encapsulation & @property Setters
    trail = NatureTrail("DST02", "Botanical & Canopy Trail", "Guided 1.8 km rainforest loop.", 1.8)
    try:
        trail.trail_length = -1.5
    except InvalidBookingError as err:
        print(f"[R3] @property Setters: Rejecting negative trail_length=-1.5 -> {type(err).__name__} caught!")

    # [R4] Abstract Classes (abc.ABC)
    print(
        "[R4] Abstract Classes (abc.ABC): Payment, DigitalPayment, Ticket, Destination enforce "
        "@abstractmethod (process_payment, price, describe, visit_info, display_details)."
    )

    # [R5] 3-Level Inheritance & super()
    p_card = CardPayment("PAY-01", 16.0, "TXN-8801", "4111222233334444", "Christine Kee")
    p_qr = QRPayment("PAY-02", 10.0, "TXN-8802", "DUITNOW-9920")
    p_wallet = WalletPayment("PAY-03", 9.0, "TXN-8803", "Sarawak Pay")
    print(
        f"[R5] 3-Level Inheritance & super(): isinstance(p_card, DigitalPayment)={isinstance(p_card, DigitalPayment)} "
        f"and isinstance(p_card, Payment)={isinstance(p_card, Payment)}"
    )

    # [R6] Polymorphism Loop (no if/else type checks)
    print("[R6] Polymorphism Loop (no if/else type checks):")
    for pay_obj in [p_card, p_qr, p_wallet]:
        print("   ->", pay_obj.process_payment())

    # [R7] @classmethod & @staticmethod
    print(
        f"[R7] @classmethod Ticket.create_from_type('student', sid='109385') -> RM {t_student.price:.2f} (40% off) | "
        f"@staticmethod DigitalPayment.validate_reference('TXN-8801') -> {DigitalPayment.validate_reference('TXN-8801')}"
    )

    # [R8] Custom Exceptions
    try:
        Ticket.create_from_type("student", "T-ERR", 10.0, student_id="")
    except SemenggohError as err:
        print(f"[R8] Custom Exceptions: SemenggohError -> {type(err).__name__} caught ({err})")

    # [R9] Decoupled Menu/UI
    print("[R9] Decoupled Menu/UI: main.py (CLI) and web_app.py (5-section Streamlit UI) separated from domain modules.")

    # [R10] Modular Files & Docstrings
    print("[R10] Modular Files + Docstrings: exceptions.py, ticket.py, payment.py, booking.py, tour.py, main.py, web_app.py.")

    # Group DNA G02-A2B4-K28 Integration Check
    day = Day("DAY01", date(2026, 12, 15))
    exp = Experience("EXP01", "Morning Orangutan Feeding (08:00 AM - 10:00 AM)", 120, day)
    bk = Booking("BK-001")
    bk.add_item(t_adult, exp, 1)
    bk.add_item(t_student, exp, 1)
    v1.make_booking(bk)
    booklet = Booklet("BK01", "Bornean Orangutan Field Guide", "Conservation guide on Pongo pygmaeus.")
    ritchie = Animal("AN01", "Ritchie (Semenggoh Big Boss)", "Pongo pygmaeus", "Dominant alpha male (Male, 1981).", booklet)
    sim = EventSimulator(interval=1)
    notice = sim.record_action_and_maybe_trigger([trail, ritchie])
    print(f"[DNA G02-A2B4-K28] Booking {bk.booking_id} Total = RM {bk.total_price:.2f} | {notice}")


def main():
    """Interactive CLI menu for Semenggoh Wildlife Guardian."""
    while True:
        print("\n--- SEMENGGOH WILDLIFE GUARDIAN (CLI) ---")
        print("1. View Semenggoh Schedule & Notable Orangutans")
        print("2. Create Sample Ticket & Booking")
        print("3. Run OOP Tour ([R1]-[R10] & Group DNA G02-A2B4-K28)")
        print("0. Exit")
        choice = input("Select option: ").strip()
        if choice == "1":
            print("Daily Feeding Windows: Morning 08:00 AM - 10:00 AM | Afternoon 02:00 PM - 04:00 PM")
            print("Notable Residents: Ritchie (1981), Endu (2009), Roxanne (2005), Baka (2005), Dayung (2015), Lela (1981), Kidding (2012), Anorma (1997), Roxanne Baby (2016), Sigat (2016), Sem (2016)")
        elif choice == "2":
            try:
                name = input("Visitor Name: ").strip()
                t_type = input("Ticket Type (adult/child/senior/student): ").strip().lower()
                sid = input("Student Matric ID (leave blank if not student): ").strip() or None
                qty = int(input("Quantity: ").strip())
                v = Visitor(f"V-{Visitor.visitor_count + 1:03d}", name, 21)
                t = Ticket.create_from_type(t_type, f"T-{Ticket.total_tickets_created + 1:03d}", 10.0, student_id=sid)
                d = Day("DAY01", date(2026, 12, 15))
                e = Experience("EXP01", "Morning Orangutan Feeding (08:00 AM - 10:00 AM)", 120, d)
                b = Booking(f"BK-{Booking.get_total_bookings() + 1:03d}")
                b.add_item(t, e, qty)
                v.make_booking(b)
                print(f"Success! {b.booking_id} for {v.name}: {t.describe()} x {qty} = RM {b.total_price:.2f}")
            except (SemenggohError, ValueError) as err:
                print(f"[Handled Error]: {err}")
        elif choice == "3":
            run_oop_tour()
        elif choice == "0":
            print("Exiting Semenggoh Wildlife Guardian CLI.")
            break
        else:
            print("Invalid option. Please try again.")


if __name__ == "__main__":
    main()
