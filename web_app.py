from pathlib import Path
from datetime import date, datetime
import streamlit as st

try:
    from exceptions import SemenggohError, InvalidPaymentError, InvalidBookingError
except ModuleNotFoundError:
    class SemenggohError(Exception):
        pass

    class InvalidPaymentError(SemenggohError):
        pass

    class InvalidBookingError(SemenggohError):
        pass

try:
    from ticket import Ticket
except ModuleNotFoundError:
    class Ticket:
        total_tickets_created = 0

        def __init__(self, ticket_id, price, category="adult", student_id=None, discount=0.0):
            self.ticket_id = ticket_id
            self.price = float(price)
            self.category = category
            self.student_id = student_id
            self.discount = float(discount)
            Ticket.total_tickets_created += 1

        @classmethod
        def create_from_type(cls, t_type, ticket_id, base_price=10.0, student_id=None, discount=0.0):
            t_type = t_type.lower()
            if t_type == "child":
                return cls(ticket_id, base_price * 0.5, "child")
            if t_type == "student":
                if not student_id:
                    raise InvalidBookingError("Student Matric ID is required.")
                return cls(ticket_id, base_price * 0.6, "student", student_id=student_id)
            if t_type == "senior":
                return cls(ticket_id, max(0.0, base_price - discount), "senior", discount=discount)
            return cls(ticket_id, base_price, "adult")

        def describe(self):
            extra = f" (ID: {self.student_id})" if self.student_id else ""
            return f"{self.category.title()} Ticket{extra} [RM {self.price:.2f}]"

try:
    from payment import Payment, CardPayment, QRPayment, WalletPayment
except ModuleNotFoundError:
    class Payment:
        total_payments = 0

        def __init__(self, payment_id, amount, reference):
            if not reference or len(str(reference).strip()) < 4:
                raise InvalidPaymentError("Transaction reference must be at least 4 characters.")
            self.payment_id = payment_id
            self.amount = float(amount)
            self.reference = str(reference).strip()

        def process_payment(self):
            Payment.total_payments += 1
            return f"Payment {self.payment_id} approved (RM {self.amount:.2f})."

        def payment_receipt(self):
            return (
                f"Payment ID : {self.payment_id}\n"
                f"Reference  : {self.reference}\n"
                f"Amount Paid: RM {self.amount:.2f}"
            )

    class CardPayment(Payment):
        def __init__(self, payment_id, amount, reference, card_number, holder_name):
            super().__init__(payment_id, amount, reference)
            digits = "".join(ch for ch in str(card_number) if ch.isdigit())
            if len(digits) < 12:
                raise InvalidPaymentError("Card number must have at least 12 digits.")
            if not str(holder_name).strip():
                raise InvalidPaymentError("Card holder name is required.")
            self.card_last4 = digits[-4:]
            self.holder_name = str(holder_name).strip()

        def payment_receipt(self):
            return (
                super().payment_receipt()
                + f"\nMethod     : Card ending in {self.card_last4} ({self.holder_name})"
            )

    class QRPayment(Payment):
        def __init__(self, payment_id, amount, reference, qr_ref):
            super().__init__(payment_id, amount, reference)
            if not str(qr_ref).strip():
                raise InvalidPaymentError("DuitNow QR reference is required.")
            self.qr_ref = str(qr_ref).strip()

        def payment_receipt(self):
            return super().payment_receipt() + f"\nMethod     : DuitNow QR ({self.qr_ref})"

    class WalletPayment(Payment):
        def __init__(self, payment_id, amount, reference, wallet_name):
            super().__init__(payment_id, amount, reference)
            self.wallet_name = wallet_name

        def payment_receipt(self):
            return super().payment_receipt() + f"\nMethod     : e-Wallet ({self.wallet_name})"

try:
    from booking import Visitor, Booking, Experience, Day, EventSimulator
except ModuleNotFoundError:
    class Day:
        def __init__(self, day_id, visit_date):
            self.day_id = day_id
            self.visit_date = visit_date

    class Experience:
        def __init__(self, exp_id, experience_name, duration_mins, day):
            self.exp_id = exp_id
            self.experience_name = experience_name
            self.duration_mins = duration_mins
            self.day = day

    class Booking:
        _total_bookings = 0

        def __init__(self, booking_id):
            self.booking_id = booking_id
            self.items = []
            self.total_price = 0.0
            Booking._total_bookings += 1

        @classmethod
        def get_total_bookings(cls):
            return cls._total_bookings

        def add_item(self, ticket, experience, qty):
            if qty <= 0:
                raise InvalidBookingError("Quantity must be greater than 0.")
            subtotal = float(ticket.price) * int(qty)
            self.items.append((ticket, experience, int(qty), subtotal))
            self.total_price += subtotal

    class Visitor:
        visitor_count = 0

        def __init__(self, visitor_id, name, age, phone):
            self.visitor_id = visitor_id
            self.name = name
            self.age = age
            self.phone = phone
            self.bookings = []
            Visitor.visitor_count += 1

        def make_booking(self, booking):
            self.bookings.append(booking)

    class EventSimulator:
        def __init__(self, interval=2):
            self.interval = interval
            self.counter = 0

        def record_action_and_maybe_trigger(self, targets):
            self.counter += 1
            if self.counter % self.interval == 0:
                return "Note: Semi-wild orangutans spotted near canopy branches ahead of feeding."
            return None

try:
    from tour import TourRoute, WildlifeViewingArea, NatureTrail, EducationCentre, Animal, Booklet
except ModuleNotFoundError:
    class Booklet:
        def __init__(self, booklet_id, title, summary):
            self.booklet_id = booklet_id
            self.title = title
            self.summary = summary

        def show_information(self):
            return f"{self.title}: {self.summary}"

    class Animal:
        def __init__(self, animal_id, name, species, bio, booklet=None):
            self.animal_id = animal_id
            self.name = name
            self.species = species
            self.bio = bio
            self.booklet = booklet

        def describe(self):
            return f"{self.name} ({self.species}) - {self.bio}"

    class Destination:
        def __init__(self, dest_id, name, description):
            self.dest_id = dest_id
            self.name = name
            self.description = description

        def visit_info(self):
            return self.description

    class WildlifeViewingArea(Destination):
        pass

    class NatureTrail(Destination):
        def __init__(self, dest_id, name, description, distance_km=1.5):
            super().__init__(dest_id, name, description)
            self.distance_km = distance_km

        def visit_info(self):
            return f"{self.description} (Trail length: {self.distance_km} km)"

    class EducationCentre(Destination):
        def __init__(self, dest_id, name, description, hall_name="Main Hall"):
            super().__init__(dest_id, name, description)
            self.hall_name = hall_name

        def visit_info(self):
            return f"{self.description} (Location: {self.hall_name})"

    class TourRoute:
        def __init__(self, route_id, title, duration_mins):
            self.route_id = route_id
            self.title = title
            self.duration_mins = duration_mins
            self.destinations = []

        def add_destination(self, dest):
            self.destinations.append(dest)

        def show_route(self):
            names = [d.name for d in self.destinations]
            return f"{self.title} ({self.duration_mins} mins): " + " -> ".join(names)


# =====================================================================
# [Image & Video Configuration]
# =====================================================================
HOME_HERO_BG_URL = "https://images.trvl-media.com/place/6276476/2fe0aa80-cbfe-4170-acd2-0583f913da05.jpg"

ORANGUTAN_IMAGES = {
    # Gambar Home Utama (Papan Tanda Semenggoh Nature Reserve)
    "home_hero": "home1.jpg",
    # Gambar Home Polaroid Inset (Orang utan bergayut makan pisang)
    "home_inset": "home2.jpg",
    # Gambar Kumpulan UNIMAS di Wildlife
    "unimas_trip": "gambar2_2.jpg",
    # Gambar Banner Kolaj Orang Utan di atas Notable Named Orangutans
    "notable_group_banner": "Orangutans_banner.jpeg",
}

ENJOYING_SEMENGGOH_VIDEOS = [
    {
        "title": "Video of Enjoying Semenggoh 1",
        "caption": "Semi-wild Bornean orangutans descending from the rainforest canopy.",
        "url": "https://www.youtube.com/watch?v=hBY5iGbnQaM",
    },
    {
        "title": "Video of Enjoying Semenggoh 2",
        "caption": "Feeding session moments and natural forest foraging behavior.",
        "url": "https://www.youtube.com/watch?v=l9iRQqu5_-E",
    },
    {
        "title": "Video of Enjoying Semenggoh 3",
        "caption": "Close-up canopy movement inside Semenggoh Nature Reserve.",
        "url": "https://www.youtube.com/watch?v=fKftGJ3xRX8",
    },
]
# =====================================================================


def resolve_image(source_or_path):
    if not source_or_path:
        return None
    s = str(source_or_path).strip()
    if s.startswith(("http://", "https://")):
        return s
    p = Path(s)
    if not p.is_absolute():
        p = Path(__file__).resolve().parent / p
    return str(p) if p.exists() else None


def render_orangutan_image(key, caption=None, fallback_text="Semenggoh Orangutan Photo", is_banner=False):
    img_target = resolve_image(ORANGUTAN_IMAGES.get(key))
    if img_target:
        try:
            st.image(img_target, caption=caption, use_container_width=True)
            return
        except Exception:
            pass
    box_class = "landscape-banner-placeholder" if is_banner else "empty-photo-box"
    st.markdown(
        f"""
        <div class="{box_class}">
            <div style="font-size: 32px; margin-bottom: 8px; opacity: 0.6;">&#128247;</div>
            <div style="font-weight: 700; color: #173A27; font-size: 16px;">{fallback_text}</div>
            <div style="font-size: 12px; color: #7C6D5D; margin-top: 6px;">
                Upload <code>{ORANGUTAN_IMAGES.get(key)}</code> in the same folder as <code>web_app.py</code>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def safe_call_describe(obj, fallback=""):
    if hasattr(obj, "describe") and callable(obj.describe):
        return obj.describe()
    if hasattr(obj, "show_info") and callable(obj.show_info):
        return obj.show_info()
    return fallback or str(obj)


def safe_visit_info(dest):
    if hasattr(dest, "visit_info") and callable(dest.visit_info):
        return dest.visit_info()
    if hasattr(dest, "describe") and callable(dest.describe):
        return dest.describe()
    return str(dest)


def safe_build_animal(animal_id, name, species, bio, booklet=None):
    for kwargs in (
        {"animal_id": animal_id, "name": name, "species": species, "bio": bio, "booklet": booklet},
        {"name": name, "species": species, "bio": bio},
        {"animal_name": name, "species": species, "bio": bio},
        {"name": name, "species": species},
    ):
        try:
            return Animal(**kwargs)
        except TypeError:
            continue
    for args in (
        (animal_id, name, species, bio, booklet),
        (animal_id, name, species, bio),
        (name, species, bio),
        (name, species),
        (name,),
    ):
        try:
            return Animal(*args)
        except TypeError:
            continue
    return Animal()


st.set_page_config(
    page_title="Semenggoh Wildlife Guardian",
    page_icon="leaf",
    layout="wide",
)

MORNING_FEEDING_TIME = "08:00 AM - 10:00 AM"
AFTERNOON_FEEDING_TIME = "02:00 PM - 04:00 PM"

st.markdown(
    f"""
    <style>
    .stApp {{
        background-color: #F4EFE6;
        color: #1E2923;
    }}
    .stButton > button[kind="primary"] {{
        background-color: #C4572D;
        border-color: #C4572D;
        color: #FFFFFF;
    }}
    .stButton > button[kind="primary"]:hover {{
        background-color: #AD4922;
        border-color: #AD4922;
        color: #FFFFFF;
    }}
    .stButton > button[kind="secondary"] {{
        background-color: #FAF7F2;
        border-color: #DFD7C5;
        color: #1E2923;
    }}
    .top-demo-strip {{
        font-size: 11px;
        color: #6F675D;
        padding: 4px 2px 10px 2px;
        border-bottom: 1px solid #E5DEC9;
        margin-bottom: 12px;
        display: flex;
        justify-content: space-between;
    }}
    .brand-title {{
        font-family: Georgia, "Times New Roman", serif;
        font-size: 20px;
        font-weight: 700;
        color: #173A27;
        line-height: 1.15;
    }}
    .brand-sub {{
        font-size: 9px;
        letter-spacing: 2px;
        color: #8C7A65;
        text-transform: uppercase;
    }}
    .hero-card {{
        background-image: linear-gradient(
            135deg,
            rgba(250, 247, 242, 0.91) 0%,
            rgba(250, 247, 242, 0.82) 100%
        ), url("{HOME_HERO_BG_URL}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        border: 1px solid #DFD7C5;
        border-radius: 12px;
        padding: 30px 28px;
        margin-bottom: 14px;
        box-shadow: 0 8px 22px rgba(23, 58, 39, 0.08);
    }}
    .field-kicker {{
        font-size: 10px;
        letter-spacing: 2px;
        color: #6E5F50;
        font-weight: 700;
        text-transform: uppercase;
        margin-bottom: 8px;
    }}
    .rainforest-tag {{
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.5px;
        color: #2D6A44;
        text-transform: uppercase;
        margin-bottom: 10px;
    }}
    .hero-h1 {{
        font-family: Georgia, "Times New Roman", serif;
        font-size: 44px;
        line-height: 1.12;
        color: #15211B;
        margin: 0 0 14px 0;
    }}
    .hero-h1 em {{
        font-style: italic;
        color: #C4572D;
    }}
    .hero-desc {{
        font-size: 14px;
        line-height: 1.65;
        color: #2F3B34;
        font-weight: 500;
        margin-bottom: 10px;
    }}
    .polaroid-frame {{
        background-color: #FFFFFF;
        padding: 8px 8px 14px 8px;
        border: 1px solid #DFD7C5;
        border-radius: 6px;
        box-shadow: 0 6px 18px rgba(23, 58, 39, 0.08);
        margin-top: -42px;
        margin-left: 10px;
        position: relative;
        z-index: 2;
    }}
    .empty-photo-box {{
        background-color: #EFE8DA;
        border: 2px dashed #C8B99E;
        border-radius: 12px;
        height: 205px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 16px;
        margin-bottom: 10px;
    }}
    .landscape-banner-placeholder {{
        background: linear-gradient(135deg, #EFE8DA 0%, #E5DBC8 100%);
        border: 2px dashed #B5A384;
        border-radius: 14px;
        height: 290px;
        width: 100%;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 24px;
        margin: 10px 0 22px 0;
        box-shadow: inset 0 2px 10px rgba(23, 58, 39, 0.05);
    }}
    .sanctuary-intro-box {{
        background-color: #FAF7F2;
        border: 1px solid #DFD7C5;
        border-left: 5px solid #173A27;
        border-radius: 12px;
        padding: 20px 24px;
        margin-bottom: 18px;
        box-shadow: 0 4px 12px rgba(23, 58, 39, 0.05);
    }}
    .sanctuary-intro-box a {{
        color: #C4572D;
        font-weight: 700;
        text-decoration: underline;
    }}
    .unimas-trip-card {{
        background-color: #FAF7F2;
        border: 1px solid #DFD7C5;
        border-left: 5px solid #C4572D;
        border-radius: 12px;
        padding: 20px 22px;
        margin-bottom: 24px;
        box-shadow: 0 6px 16px rgba(23, 58, 39, 0.06);
    }}
    .ou-dossier-card {{
        background-color: #FAF7F2;
        border: 1px solid #DFD7C5;
        border-radius: 14px;
        overflow: hidden;
        margin-bottom: 18px;
        box-shadow: 0 6px 18px rgba(23, 58, 39, 0.07);
        transition: transform 0.2s ease;
    }}
    .ou-dossier-top {{
        background: linear-gradient(135deg, #173A27 0%, #244F37 100%);
        padding: 16px 20px;
        color: #FDFBF7;
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 10px;
    }}
    .ou-dossier-top.alpha {{
        background: linear-gradient(135deg, #7C3318 0%, #B84D25 100%);
    }}
    .ou-num {{
        font-size: 10px;
        letter-spacing: 2px;
        color: #E2C17D;
        font-weight: 700;
        text-transform: uppercase;
        margin-bottom: 3px;
    }}
    .ou-name {{
        font-family: Georgia, "Times New Roman", serif;
        font-size: 21px;
        font-weight: 700;
        color: #FFFFFF;
        line-height: 1.2;
        margin: 0;
    }}
    .ou-epithet {{
        font-size: 12.5px;
        font-style: italic;
        color: #E8DEC8;
        margin-top: 2px;
    }}
    .ou-badge {{
        background-color: rgba(255, 255, 255, 0.16);
        border: 1px solid rgba(255, 255, 255, 0.32);
        color: #FFFDF9;
        font-size: 11px;
        font-weight: 700;
        padding: 5px 10px;
        border-radius: 20px;
        white-space: nowrap;
    }}
    .ou-dossier-body {{
        padding: 16px 20px 18px 20px;
    }}
    .ou-meta-row {{
        font-size: 12px;
        font-weight: 700;
        color: #2D6A44;
        background-color: #EFE8DA;
        padding: 6px 12px;
        border-radius: 6px;
        margin-bottom: 12px;
        display: inline-block;
    }}
    .ou-desc {{
        font-size: 13.8px;
        line-height: 1.65;
        color: #2E3A34;
        margin: 0;
    }}
    .new-addition-card {{
        background: linear-gradient(145deg, #FAF7F2 0%, #F2EBDD 100%);
        border: 1px solid #D8CCB6;
        border-top: 4px solid #C4572D;
        border-radius: 12px;
        padding: 18px 20px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(23, 58, 39, 0.05);
        margin-bottom: 14px;
    }}
    .wristband-notice {{
        background-color: #FFF8E7;
        border: 1px solid #E6C785;
        border-left: 5px solid #C4572D;
        border-radius: 10px;
        padding: 14px 18px;
        margin-top: 12px;
        color: #3A2E1F;
        font-size: 14px;
    }}
    .pkg-card {{
        background-color: #FAF7F2;
        border: 1px solid #DFD7C5;
        border-radius: 6px;
        overflow: hidden;
        margin-bottom: 10px;
    }}
    .pkg-header {{
        background-color: #2D6A44;
        color: #FFFFFF;
        font-family: "Trebuchet MS", Arial, sans-serif;
        font-size: 16px;
        font-weight: 700;
        padding: 12px 18px;
    }}
    .pkg-body {{
        padding: 16px 18px 14px 18px;
    }}
    .pkg-desc {{
        font-size: 13px;
        color: #6B726C;
        margin: 0 0 12px 0;
        line-height: 1.45;
    }}
    .pkg-price {{
        font-size: 15px;
        font-weight: 700;
        color: #1E2923;
        margin-bottom: 4px;
    }}
    .pkg-price span {{
        font-weight: 400;
        color: #555D58;
        font-size: 14px;
    }}
    .basket-panel {{
        background-color: #173A27;
        color: #F3F0E8;
        border-radius: 6px;
        padding: 22px 20px;
        border: 1px solid #1E4731;
    }}
    .basket-kicker {{
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.2px;
        color: #E7E2D6;
        text-transform: uppercase;
        margin-bottom: 14px;
    }}
    .basket-note {{
        font-size: 12px;
        color: #D7DED8;
        margin-top: 12px;
        margin-bottom: 14px;
        line-height: 1.5;
    }}
    .info-card, .feeding-box {{
        background-color: #FAF7F2;
        border: 1px solid #DFD7C5;
        border-left: 4px solid #2D6A44;
        border-radius: 6px;
        padding: 18px 20px;
        margin-bottom: 14px;
    }}
    @keyframes pageFlipIn {{
        0% {{
            opacity: 0.45;
            transform: perspective(1200px) rotateY(-8deg) scale(0.99);
        }}
        100% {{
            opacity: 1;
            transform: perspective(1200px) rotateY(0deg) scale(1);
        }}
    }}
    .book-cover-card {{
        background: linear-gradient(145deg, #173A27 0%, #10271B 100%);
        color: #F4EFE6;
        border: 3px solid #C6A15B;
        border-radius: 6px 18px 18px 6px;
        padding: 44px 36px;
        box-shadow: -8px 0 0 #0C1E15, 0 18px 36px rgba(23, 58, 39, 0.25);
        animation: pageFlipIn 0.45s ease-out;
        min-height: 430px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }}
    .book-cover-gold {{
        color: #E2C17D;
        font-size: 11px;
        letter-spacing: 3px;
        text-transform: uppercase;
        font-weight: 700;
    }}
    .book-cover-title {{
        font-family: Georgia, "Times New Roman", serif;
        font-size: 40px;
        line-height: 1.15;
        color: #FDFBF7;
        margin: 14px 0;
    }}
    .book-cover-title em {{
        color: #E2C17D;
        font-style: italic;
    }}
    .book-spread-left {{
        background: linear-gradient(to right, #FAF7F2 92%, #EDE4D3 100%);
        border: 1px solid #DDD2BE;
        border-right: 2px solid #C8B99E;
        border-radius: 14px 4px 4px 14px;
        padding: 28px 28px 22px 28px;
        min-height: 450px;
        box-shadow: -6px 12px 24px rgba(23, 58, 39, 0.08);
        animation: pageFlipIn 0.4s ease-out;
    }}
    .book-spread-right {{
        background: linear-gradient(to left, #FAF7F2 92%, #EDE4D3 100%);
        border: 1px solid #DDD2BE;
        border-left: 2px solid #C8B99E;
        border-radius: 4px 14px 14px 4px;
        padding: 28px 28px 22px 28px;
        min-height: 450px;
        box-shadow: 6px 12px 24px rgba(23, 58, 39, 0.08);
        animation: pageFlipIn 0.45s ease-out;
    }}
    .book-page-header {{
        display: flex;
        justify-content: space-between;
        font-size: 10px;
        letter-spacing: 2px;
        color: #8A7968;
        text-transform: uppercase;
        border-bottom: 1px dashed #D8CCB8;
        padding-bottom: 8px;
        margin-bottom: 16px;
    }}
    .book-page-title {{
        font-family: Georgia, "Times New Roman", serif;
        font-size: 24px;
        color: #173A27;
        margin: 0 0 10px 0;
    }}
    .book-sketch-box {{
        background-color: #F1EAE0;
        border: 1px dashed #B9A88E;
        border-radius: 8px;
        padding: 12px 14px;
        margin: 12px 0;
        font-size: 13.5px;
        color: #36423C;
    }}
    .book-page-footer {{
        margin-top: 20px;
        padding-top: 8px;
        border-top: 1px solid #EAE0CE;
        font-size: 11px;
        color: #8C7A65;
        display: flex;
        justify-content: space-between;
    }}
    .entry-stamp {{
        display: inline-block;
        border: 2px solid #C4572D;
        color: #C4572D;
        padding: 4px 10px;
        border-radius: 4px;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.5px;
        transform: rotate(-3deg);
        margin-top: 8px;
    }}
    .footer-strip {{
        background-color: #EAE2D3;
        border-radius: 6px;
        padding: 10px 16px;
        font-size: 11px;
        letter-spacing: 1.5px;
        color: #5C5248;
        text-align: center;
        margin-top: 20px;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

if "bookings" not in st.session_state:
    st.session_state.bookings = []
if "simulator" not in st.session_state:
    st.session_state.simulator = EventSimulator(interval=2)
if "last_event_msg" not in st.session_state:
    st.session_state.last_event_msg = None
if "active_section" not in st.session_state:
    st.session_state.active_section = "Home"
if "booklet_spread" not in st.session_state:
    st.session_state.booklet_spread = 0
if "visit_qtys" not in st.session_state:
    st.session_state.visit_qtys = {
        "morning_feeding": 1,
        "afternoon_feeding": 0,
        "guided_trail": 0,
        "conservation_gallery": 0,
    }
if "field_notes" not in st.session_state:
    st.session_state.field_notes = [
        {
            "time": "08:45 AM",
            "observer": "Field Guide Ahmad",
            "zone": "Main Feeding Platform",
            "note": "Ritchie descended from upper dipterocarp canopy to forage on bananas and papayas.",
        },
        {
            "time": "09:15 AM",
            "observer": "Visitor Field Log",
            "zone": "Botanical & Canopy Trail",
            "note": "Heard long-call vocalization echoing from Ridge Sector B; fresh leaf nest spotted at 18m height.",
        },
    ]

visit_day = Day("DAY01", date(2026, 12, 15))
exp1 = Experience("EXP01", f"Morning Orangutan Feeding ({MORNING_FEEDING_TIME})", 120, visit_day)
exp2 = Experience("EXP02", f"Afternoon Orangutan Feeding ({AFTERNOON_FEEDING_TIME})", 120, visit_day)
exp3 = Experience("EXP03", "Guided Rainforest Trail Walk (10:30 AM - 12:00 PM)", 90, visit_day)

experiences = {
    exp1.experience_name: exp1,
    exp2.experience_name: exp2,
    exp3.experience_name: exp3,
}

booklet_main = Booklet(
    "BK01",
    "Bornean Orangutan Field Guide",
    "Conservation facts on Pongo pygmaeus, Semenggoh rehabilitation milestones, and ethical forest viewing.",
)
booklet_feeding = Booklet(
    "BK02",
    "Feeding Platform & Canopy Etiquette",
    f"Scheduled feeding windows run {MORNING_FEEDING_TIME} and {AFTERNOON_FEEDING_TIME}. Keep safe distance and never feed wildlife directly.",
)
booklets = [booklet_main, booklet_feeding]

notable_orangutans_data = [
    {
        "num": "01",
        "id": "AN01",
        "name": "Ritchie",
        "epithet": "Semenggoh Big Boss",
        "gender_birth": "Male, 1981",
        "highlight": True,
        "desc": (
            'The "Big Boss" at Semenggoh Wildlife Centre was rescued from the pet trade by a journalist named '
            'James Ritchie, thus he was named after his saviour. Ritchie, as the alpha male of Semenggoh, rules '
            'his territory with an "iron fist," landing himself a fierce reputation amongst other male orangutans '
            "who dare to challenge his stake at Semenggoh Wildlife Centre. Ritchie is no longer as fierce and "
            "hot-tempered as he used to be. He allows rangers to be near him, whether to feed him or to take "
            "footage of his newest injury. One thing that has not changed ever since is that he never likes seeing "
            "crowds of noisy visitors; he really enjoys the peace of a quiet environment. Ritchie won in a fistfight "
            "with Aman, and another contender named George lost his fingers in the duel, which was later stopped "
            "only by the interference of the Centre's officers. His current contender is an uprising young male "
            "named Edwin. Allegiance to the Big Boss can be seen in the way other orangutans move away to clear "
            "themselves out of his path. A hot-headed giant, he is happiest in the company of female orangutans "
            "around him. If he feels a bit under the weather, some facilities might have to face the brunt of his "
            "moodiness. From observations carried out, Ritchie's demeanour is seriously bordering on sensitive—he "
            "dislikes tripods and umbrellas, being teased or provoked, loud noises, and being photographed! He also "
            "does not like seeing his own reflection in the mirror."
        ),
    },
    {
        "num": "02",
        "id": "AN02",
        "name": "Endu",
        "epithet": "The Survivor",
        "gender_birth": "Female, 2009",
        "highlight": False,
        "desc": (
            "Endu is Delima's youngest offspring. After being orphaned, Endu was cared for by her sister, Selina. "
            "Today, she has become a young, independent lady and is often seen tailing her sister, Selina, and "
            "nephew, Sem, from a distance."
        ),
    },
    {
        "num": "03",
        "id": "AN03",
        "name": "Roxanne",
        "epithet": "The Cunning Mummy",
        "gender_birth": "Female, 2005",
        "highlight": False,
        "desc": (
            "Roxanne has finally become a mother and currently has 2 babies. She is following in her mother's "
            "footsteps by rarely turning up at the centre."
        ),
    },
    {
        "num": "04",
        "id": "AN04",
        "name": "Baka",
        "epithet": "The Mostorious",
        "gender_birth": "Male, 2005",
        "highlight": False,
        "desc": (
            "Baka was born in 2005. Formerly a mama's boy who clung tightly to his mother, Baka is now one of the "
            "centre's most notorious playboys, constantly seen chasing the female residents."
        ),
    },
    {
        "num": "05",
        "id": "AN05",
        "name": "Dayung",
        "epithet": "Enigmatic Cutie",
        "gender_birth": "Female, 2015",
        "highlight": False,
        "desc": "Dayung is the first offspring of Roxanne and is rarely seen at the centre.",
    },
    {
        "num": "06",
        "id": "AN06",
        "name": "Lela",
        "epithet": "The Mystery Lady",
        "gender_birth": "Female, 1981",
        "highlight": False,
        "desc": (
            "Lela always presents herself in her own time, does not keep to a regular schedule, and remains elusive. "
            "She intermittently shows up at the feeding platform. She has four offspring (Anorma, Roxanne, "
            "Unjung/Dayung, and Kidding)."
        ),
    },
    {
        "num": "07",
        "id": "AN07",
        "name": "Kidding",
        "epithet": "The Mystery Boy",
        "gender_birth": "Male, 2012",
        "highlight": False,
        "desc": (
            "Kidding is Lela's fourth offspring and is rarely seen at the centre. However, Kidding is usually "
            "observed to be contented playing by himself, away from his mother."
        ),
    },
    {
        "num": "08",
        "id": "AN08",
        "name": "Anorma / Arnorma",
        "epithet": "The Mystery Prince",
        "gender_birth": "Male, 1997",
        "highlight": False,
        "desc": (
            'Anorma is the "Prince of the Wild" in Semenggoh. He is the first son of Lela, though he is no longer '
            "attached to his mother. Like his mother, Anorma also returns to the Centre rarely and only presents "
            "himself according to his preferred time. When he is around, he likes to keep his distance not just "
            "from the visitors, but also from the staff."
        ),
    },
    {
        "num": "09",
        "id": "AN09",
        "name": "Roxanne Baby",
        "epithet": "The Surprise Baby",
        "gender_birth": "Male, 2016",
        "highlight": False,
        "desc": (
            "Yes, we were surprised by the presence of Roxanne and her new baby! Just 5 months apart from her last "
            "turn-up for feeding, Roxanne came with her cute newborn infant. Clinging very tightly to the shy "
            "mother, the gender remained unknown at the time."
        ),
    },
    {
        "num": "10",
        "id": "AN10",
        "name": "Sigat",
        "epithet": "The Dandy",
        "gender_birth": "Male, 2016",
        "highlight": False,
        "desc": (
            'Sigat is Saddamina\'s second offspring. The name "Sigat" was chosen to reflect the success of Semenggoh '
            "in transforming from a centre for orangutan refuge into a home for these endangered Bornean orangutans. "
            '"Sigat"—which means handsome, smart, beautiful, and diligent in Malay, Iban, and Bidayuh—signifies the '
            "beauty of the orangutans raised in Semenggoh that now behave just like their cousins in the wild."
        ),
    },
    {
        "num": "11",
        "id": "AN11",
        "name": "Sem",
        "epithet": "The Inquisitive",
        "gender_birth": "Male, 2016",
        "highlight": False,
        "desc": 'Sem was the first infant of Selina. He was named "Sem," taking the first three letters from Semenggoh.',
    },
]

for item in notable_orangutans_data:
    item["obj"] = safe_build_animal(
        item["id"],
        f"{item['name']} ({item['epithet']})",
        "Pongo pygmaeus",
        item["desc"],
        booklet_main,
    )

ritchie = notable_orangutans_data[0]["obj"]

new_additions_data = [
    {"name": "Shi Tan Ji", "status": "Unknown, 2023"},
    {"name": "Analisa's New Born Baby", "status": "Unknown, 2022"},
    {"name": "Selina's New Born Baby", "status": "Unknown, 2022"},
]

viewing = WildlifeViewingArea(
    "DST01",
    "Main Feeding Platform",
    f"Primary observation platform for Semenggoh scheduled feeding sessions ({MORNING_FEEDING_TIME} and {AFTERNOON_FEEDING_TIME}).",
)
trail = NatureTrail(
    "DST02",
    "Botanical & Canopy Trail",
    "Shaded lowland dipterocarp rainforest trail with native flora and primate observation points.",
    1.8,
)
if hasattr(trail, "add_animal_and_booklet") and callable(trail.add_animal_and_booklet):
    trail.add_animal_and_booklet(ritchie, booklet_main)

edu = EducationCentre(
    "DST03",
    "Semenggoh Conservation & Research Gallery",
    "Interactive exhibits on orangutan rehabilitation, habitat restoration, and field monitoring.",
    "Main Conservation Hall",
)
destinations = [viewing, trail, edu]

route = TourRoute("RT01", "Semenggoh Full Field Route", 150)
for dest in destinations:
    if hasattr(route, "add_destination") and callable(route.add_destination):
        route.add_destination(dest)

semenggoh_packages = [
    {
        "key": "morning_feeding",
        "title": "Morning Orangutan Feeding",
        "desc": MORNING_FEEDING_TIME,
        "price": 10.00,
        "unit": "/ Adult",
        "experience_name": exp1.experience_name,
    },
    {
        "key": "afternoon_feeding",
        "title": "Afternoon Orangutan Feeding",
        "desc": AFTERNOON_FEEDING_TIME,
        "price": 10.00,
        "unit": "/ Adult",
        "experience_name": exp2.experience_name,
    },
    {
        "key": "guided_trail",
        "title": "Botanical Canopy Nature Trail",
        "desc": "Guided 1.8 km Loop",
        "price": 6.00,
        "unit": "/ Student",
        "experience_name": exp3.experience_name,
    },
    {
        "key": "conservation_gallery",
        "title": "Wildlife Education Centre",
        "desc": "Conservation Hall",
        "price": 9.00,
        "unit": "/ Senior",
        "experience_name": exp3.experience_name,
    },
]

st.markdown(
    """
    <div class="top-demo-strip">
        <span><strong>INDEPENDENT EDUCATIONAL DEMO &middot; SEMENGGOH WILDLIFE GUARDIAN</strong></span>
        <span>Not official Semenggoh admission &middot; Simulated payment &middot; Orangutan sightings are never guaranteed</span>
    </div>
    """,
    unsafe_allow_html=True,
)

h_brand, h_n1, h_n2, h_n3, h_n4, h_n5, h_cta = st.columns([2.05, 0.9, 1.0, 1.25, 1.0, 1.05, 1.2])
with h_brand:
    st.markdown(
        """
        <div class="brand-title">SEMENGGOH / WildlifeGuardian</div>
        <div class="brand-sub">KUCHING, SARAWAK &middot; DNA G02-A2B4-K28</div>
        """,
        unsafe_allow_html=True,
    )

nav_buttons = [
    (h_n1, "Home", "Home"),
    (h_n2, "Wildlife", "Wildlife"),
    (h_n3, "Plan & Packages", "Plan & Packages"),
    (h_n4, "Tickets", "Tickets"),
    (h_n5, "Booklet", "Booklet"),
]
for col_obj, sec_key, sec_label in nav_buttons:
    b_type = "primary" if st.session_state.active_section == sec_key else "secondary"
    if col_obj.button(sec_label, key=f"nav_{sec_key}", type=b_type, use_container_width=True):
        st.session_state.active_section = sec_key
        st.rerun()

with h_cta:
    if st.button("Reserve Visit", key="top_cta_btn", type="primary", use_container_width=True):
        st.session_state.active_section = "Tickets"
        st.rerun()

st.divider()

section = st.session_state.active_section

# =====================================================================
# 1. HOME
# =====================================================================
if section == "Home":
    left_col, right_col = st.columns([1.15, 1.0], gap="large")
    with left_col:
        st.markdown(
            f"""
            <div class="hero-card">
                <div class="field-kicker">BORNEO FIELD NOTES &middot; ISSUE 01 &middot; SEMENGGOH</div>
                <div class="rainforest-tag">THE RAINFOREST IS ALIVE</div>
                <h1 class="hero-h1">Meet the <em>forest's</em><br/>remarkable<br/>guardians.</h1>
                <p class="hero-desc">
                    Discover Semenggoh Nature Reserve in Sarawak—home to semi-wild Bornean orangutans
                    (<em>Pongo pygmaeus</em>). Plan your visit around daily feeding windows
                    (Morning <strong>{MORNING_FEEDING_TIME}</strong> &amp; Afternoon
                    <strong>{AFTERNOON_FEEDING_TIME}</strong>), explore field guides, and reserve your pass.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        c_btn1, c_btn2 = st.columns(2)
        if c_btn1.button("Explore Semenggoh orangutans ->", type="secondary", use_container_width=True):
            st.session_state.active_section = "Wildlife"
            st.rerun()
        if c_btn2.button("Curate your Semenggoh visit ->", type="primary", use_container_width=True):
            st.session_state.active_section = "Plan & Packages"
            st.rerun()

    with right_col:
        render_orangutan_image(
            "home_hero",
            caption="Welcome to Semenggoh Nature Reserve, Sarawak",
            fallback_text="Upload 'home1.jpg' in the same folder as web_app.py",
        )
        p_col, info_col = st.columns([1.05, 1.35])
        with p_col:
            st.markdown('<div class="polaroid-frame">', unsafe_allow_html=True)
            render_orangutan_image("home_inset", fallback_text="Upload 'home2.jpg'")
            st.markdown("</div>", unsafe_allow_html=True)
        with info_col:
            st.markdown(
                f"""
                <div class="feeding-box">
                    <strong>Semenggoh Daily Feeding Windows</strong><br/>
                    Morning Session: <strong>{MORNING_FEEDING_TIME}</strong><br/>
                    Afternoon Session: <strong>{AFTERNOON_FEEDING_TIME}</strong>
                </div>
                """,
                unsafe_allow_html=True,
            )

# =====================================================================
# 2. PLAN & PACKAGES
# =====================================================================
elif section == "Plan & Packages":
    st.subheader("Semenggoh Feeding Sessions, Trails & Tour Route")
    left_grid, right_basket = st.columns([2.25, 1.05], gap="large")

    with left_grid:
        row1_c1, row1_c2 = st.columns(2, gap="medium")
        row2_c1, row2_c2 = st.columns(2, gap="medium")
        grid_slots = [row1_c1, row1_c2, row2_c1, row2_c2]

        for idx, item in enumerate(semenggoh_packages):
            k = item["key"]
            cur_qty = st.session_state.visit_qtys.get(k, 0)
            with grid_slots[idx]:
                st.markdown(
                    f"""
                    <div class="pkg-card">
                        <div class="pkg-header">{item["title"]}</div>
                        <div class="pkg-body">
                            <div class="pkg-desc">{item["desc"]}</div>
                            <div class="pkg-price">RM {item["price"]:.2f} <span>{item["unit"]}</span></div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                b_minus, b_val, b_plus = st.columns([1, 2.2, 1])
                if b_minus.button("-", key=f"minus_{k}", use_container_width=True):
                    st.session_state.visit_qtys[k] = max(0, cur_qty - 1)
                    st.rerun()
                b_val.markdown(
                    f"<div style='text-align:center;padding-top:6px;font-size:13px;color:#333B36;'>Qty: {cur_qty}</div>",
                    unsafe_allow_html=True,
                )
                if b_plus.button("+", key=f"plus_{k}", use_container_width=True):
                    st.session_state.visit_qtys[k] = min(20, cur_qty + 1)
                    st.rerun()

        st.write("")
        route_text = route.show_route() if hasattr(route, "show_route") and callable(route.show_route) else str(route)
        st.markdown(f"**Recommended Semenggoh Route:** {route_text}")
        for dest in destinations:
            d_name = getattr(dest, "name", None) or getattr(dest, "dest_name", None) or str(dest)
            st.markdown(
                f"<div class='info-card'><strong>{d_name}</strong><br/><span>{safe_visit_info(dest)}</span></div>",
                unsafe_allow_html=True,
            )

    with right_basket:
        selected_items = [
            (it, st.session_state.visit_qtys.get(it["key"], 0))
            for it in semenggoh_packages
            if st.session_state.visit_qtys.get(it["key"], 0) > 0
        ]
        subtotal_rm = sum(it["price"] * q for it, q in selected_items)

        items_block = "".join(
            f"<div style='margin-bottom:10px;'>"
            f"<div style='font-weight:700;font-size:13px;color:#FFFFFF;'>{i+1}. {it['title']} ({q}x)</div>"
            f"<div style='font-size:12px;color:#D7DED8;'>Subtotal: RM {it['price']*q:.2f}</div>"
            f"</div>"
            for i, (it, q) in enumerate(selected_items)
        ) or "<div class='basket-note'>No session selected yet.</div>"

        st.markdown(
            f"""
            <div class="basket-panel">
                <div class="basket-kicker">YOUR VISIT BASKET</div>
                {items_block}
                <div style="border-top:1px solid rgba(255,255,255,0.22);margin-top:14px;padding-top:12px;">
                    <div style="font-size:15px;font-weight:700;color:#FFFFFF;">Total Payable: RM {subtotal_rm:.2f}</div>
                    <div class="basket-note">Note: Semi-wild orangutan sightings are never guaranteed.</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.write("")
        if st.button("Proceed to Tickets & Pay ->", key="basket_continue", type="primary", use_container_width=True):
            st.session_state.active_section = "Tickets"
            st.rerun()

# =====================================================================
# 3. WILDLIFE
# =====================================================================
elif section == "Wildlife":
    st.markdown(
        """
        <div class="sanctuary-intro-box">
            <div class="field-kicker">ABOUT THE SANCTUARY &middot; EST. 1975 &middot; KUCHING, SARAWAK</div>
            <h3 style="margin: 0 0 8px 0; font-family: Georgia, 'Times New Roman', serif; color: #173A27;">
                Semenggoh Wildlife Centre (Semenggoh Nature Reserve)
            </h3>
            <p style="margin: 0; font-size: 14.5px; line-height: 1.65; color: #2D3832;">
                <strong>Semenggoh Wildlife Centre</strong> (also known as <strong>Semenggoh Nature Reserve</strong>)
                is a major orangutan sanctuary and nature reserve located about <strong>24 km south of Kuching, Sarawak, Malaysia</strong>.
                Founded in <strong>1975</strong>, it protects semi-wild Bornean orangutans that roam freely across the surrounding forest reserve.
                Check practical details on the
                <a href="https://borneoadventure.com/destinations/semenggoh-wildlife-centre/" target="_blank" rel="noopener noreferrer">
                    https://borneoadventure.com/destinations/semenggoh-wildlife-centre/
                </a>
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="unimas-trip-card">', unsafe_allow_html=True)
    trip_img_col, trip_txt_col = st.columns([1.25, 1.0], gap="large")
    with trip_img_col:
        render_orangutan_image(
            "unimas_trip",
            caption="UNIMAS Students at Semenggoh Nature Reserve Entrance",
            fallback_text="Upload 'gambar2_2.jpg' in the same folder as web_app.py",
        )
    with trip_txt_col:
        st.markdown(
            """
            <div class="field-kicker">FIELD EXPEDITION LOG &middot; UNIVERSITI MALAYSIA SARAWAK (UNIMAS)</div>
            <h3 style="margin: 0 0 10px 0; font-family: Georgia, 'Times New Roman', serif; color: #173A27;">
                UNIMAS Student — KMK 2213 OOP (G2) DNA G02-A2B4-K28 Experience Going to Semenggoh
            </h3>
            <p style="font-size: 14px; line-height: 1.65; color: #3A4640; margin-bottom: 12px;">
                Our team from <strong>Universiti Malaysia Sarawak (UNIMAS)</strong>, course
                <strong>KMK 2213 Object-Oriented Programming (Group 2)</strong>, visited
                <strong>Semenggoh Nature Reserve</strong> to observe semi-wild Bornean orangutans in their
                natural rainforest habitat and gather real-world field insights for our conservation system.
            </p>
            <div style="background-color: #EFE8DA; border-radius: 8px; padding: 10px 14px; font-size: 12.5px; color: #173A27;">
                <strong>Course:</strong> KMK 2213 OOP (G2)<br/>
                <strong>Team DNA ID:</strong> G02-A2B4-K28<br/>
                <strong>Location:</strong> Semenggoh Nature Reserve, Kuching, Sarawak
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)

    st.subheader("Notable Named Orangutans")
    st.caption(
        "Semenggoh Resident Family Tree & Field Biographies — Sightings are never guaranteed because semi-wild "
        "individuals roam freely across the 653-hectare forest reserve."
    )

    render_orangutan_image(
        "notable_group_banner",
        caption="Semenggoh Nature Reserve — Bornean Orangutan Sanctuary Residents",
        fallback_text="Upload 'Orangutans_banner.jpeg' in the same folder as web_app.py",
        is_banner=True,
    )

    boss = notable_orangutans_data[0]
    st.markdown(
        f"""
        <div class="ou-dossier-card">
            <div class="ou-dossier-top alpha">
                <div>
                    <div class="ou-num">RESIDENT #{boss['num']} &middot; {boss['id']} &middot; ALPHA SPOTLIGHT</div>
                    <h3 class="ou-name">{boss['name']} <span style="font-weight:400; font-size:17px;">({boss['epithet']})</span></h3>
                    <div class="ou-epithet">Pongo pygmaeus &middot; Dominant Male of Semenggoh Wildlife Centre</div>
                </div>
                <div class="ou-badge">{boss['gender_birth']}</div>
            </div>
            <div class="ou-dossier-body">
                <div class="ou-meta-row">Gender &amp; Birth Year: {boss['gender_birth']}</div>
                <p class="ou-desc">{boss['desc']}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    remaining_ou = notable_orangutans_data[1:]
    for row_start in range(0, len(remaining_ou), 2):
        pair = remaining_ou[row_start : row_start + 2]
        cols = st.columns(2, gap="medium")
        for idx, item in enumerate(pair):
            with cols[idx]:
                st.markdown(
                    f"""
                    <div class="ou-dossier-card">
                        <div class="ou-dossier-top">
                            <div>
                                <div class="ou-num">RESIDENT #{item['num']} &middot; {item['id']}</div>
                                <h4 class="ou-name">{item['name']}</h4>
                                <div class="ou-epithet">({item['epithet']})</div>
                            </div>
                            <div class="ou-badge">{item['gender_birth']}</div>
                        </div>
                        <div class="ou-dossier-body">
                            <div class="ou-meta-row">Gender &amp; Birth Year: {item['gender_birth']}</div>
                            <p class="ou-desc">{item['desc']}</p>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    st.markdown("#### 12. New Additions / No Description")
    na_cols = st.columns(3, gap="medium")
    for idx, na in enumerate(new_additions_data):
        with na_cols[idx]:
            st.markdown(
                f"""
                <div class="new-addition-card">
                    <div class="field-kicker">NEW SANCTUARY ADDITION</div>
                    <h4 style="margin: 4px 0 8px 0; font-family: Georgia, 'Times New Roman', serif; color: #173A27;">
                        {na['name']}
                    </h4>
                    <div class="ou-meta-row" style="margin-bottom: 0;">{na['status']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.divider()
    st.subheader("Videos of Enjoying Semenggoh")
    st.caption("Watch real visitor moments and semi-wild orangutan sightings inside Semenggoh Nature Reserve.")

    v_cols = st.columns(len(ENJOYING_SEMENGGOH_VIDEOS), gap="medium")
    for idx, vid in enumerate(ENJOYING_SEMENGGOH_VIDEOS):
        with v_cols[idx]:
            st.video(vid["url"])
            st.markdown(
                f"""
                <div class="feeding-box">
                    <div class="field-kicker">VIDEO {idx + 1} &middot; SEMENGGOH</div>
                    <strong>{vid['title']}</strong><br/>
                    <span>{vid['caption']}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

# =====================================================================
# 4. TICKETS
# =====================================================================
elif section == "Tickets":
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Visitors", getattr(Visitor, "visitor_count", 0))
    m2.metric(
        "Total Bookings",
        Booking.get_total_bookings() if hasattr(Booking, "get_total_bookings") else len(st.session_state.bookings),
    )
    m3.metric("Tickets Issued", getattr(Ticket, "total_tickets_created", 0))
    m4.metric("Payments Completed", getattr(Payment, "total_payments", 0))

    st.divider()
    t_book, t_pay = st.tabs(["1. Book Semenggoh Tickets", "2. Simulated Payment & E-Pass"])

    default_exp_idx = 0
    default_qty = 1
    for pkg in semenggoh_packages:
        q = st.session_state.visit_qtys.get(pkg["key"], 0)
        if q > 0:
            exp_keys = list(experiences.keys())
            if pkg["experience_name"] in exp_keys:
                default_exp_idx = exp_keys.index(pkg["experience_name"])
            default_qty = q
            break

    with t_book:
        st.info(
            f"Semenggoh Orangutan Feeding Windows -> Morning: {MORNING_FEEDING_TIME} | "
            f"Afternoon: {AFTERNOON_FEEDING_TIME}"
        )
        with st.form("booking_form"):
            c1, c2 = st.columns(2)
            with c1:
                v_name = st.text_input("Visitor Full Name", placeholder="e.g. Christine Kee Yan Xin")
                v_age = st.number_input("Age", min_value=0, max_value=120, value=21)
                v_phone = st.text_input("Phone Number", placeholder="e.g. 012-3456789")
            with c2:
                exp_choice = st.selectbox("Select Semenggoh Session", list(experiences.keys()), index=default_exp_idx)
                ticket_type = st.selectbox(
                    "Ticket Category",
                    ["adult", "child", "senior", "student"],
                    format_func=lambda x: {
                        "adult": "Adult Ticket (RM 10.00)",
                        "child": "Child Ticket - 50% Off (RM 5.00)",
                        "senior": "Senior Ticket - RM 1 Off (RM 9.00)",
                        "student": "Student Ticket - 40% Off (RM 6.00)",
                    }[x],
                )
                qty = st.number_input("Quantity", min_value=1, max_value=20, value=max(1, int(default_qty)))
                student_id = st.text_input("Student Matric ID (Required for Student Ticket)", placeholder="e.g. 109385")

            if st.form_submit_button("Reserve Semenggoh Visit", type="primary"):
                try:
                    if not v_name.strip():
                        raise InvalidBookingError("Please enter visitor name.")
                    vid = f"V-{getattr(Visitor, 'visitor_count', 0) + 1:03d}"
                    visitor = Visitor(vid, v_name.strip(), int(v_age), v_phone.strip() or "N/A")
                    t_id = f"T-{getattr(Ticket, 'total_tickets_created', 0) + 1:03d}"
                    if ticket_type == "student":
                        if not student_id.strip():
                            raise InvalidBookingError("Student Matric ID is required for Student Ticket.")
                        ticket = Ticket.create_from_type("student", t_id, 10.0, student_id=student_id.strip())
                    elif ticket_type == "senior":
                        ticket = Ticket.create_from_type("senior", t_id, 10.0, discount=1.0)
                    else:
                        ticket = Ticket.create_from_type(ticket_type, t_id, 10.0)

                    next_bk_num = (
                        Booking.get_total_bookings() + 1
                        if hasattr(Booking, "get_total_bookings")
                        else len(st.session_state.bookings) + 1
                    )
                    booking = Booking(f"BK-{next_bk_num:03d}")
                    selected_exp = experiences[exp_choice]
                    booking.add_item(ticket, selected_exp, int(qty))
                    if hasattr(visitor, "make_booking") and callable(visitor.make_booking):
                        visitor.make_booking(booking)

                    sim = st.session_state.simulator
                    if hasattr(sim, "record_action_and_maybe_trigger") and callable(sim.record_action_and_maybe_trigger):
                        st.session_state.last_event_msg = sim.record_action_and_maybe_trigger(destinations + [ticket])

                    st.session_state.bookings.append({
                        "booking": booking,
                        "visitor": visitor,
                        "ticket": ticket,
                        "experience": selected_exp,
                        "qty": int(qty),
                        "paid": False,
                        "receipt": None,
                    })
                    st.success(
                        f"Booking {booking.booking_id} created for {visitor.name} "
                        f"({selected_exp.experience_name}) | Total: RM {booking.total_price:.2f}"
                    )
                except (SemenggohError, ValueError, TypeError) as err:
                    st.error(f"Booking Error: {err}")

        if st.session_state.last_event_msg:
            st.info(str(st.session_state.last_event_msg))

    with t_pay:
        if not st.session_state.bookings:
            st.warning("No bookings yet. Create a reservation first.")
        else:
            booking_options = {
                f"{b['booking'].booking_id} - {b['visitor'].name} (RM {b['booking'].total_price:.2f}) [{'PAID' if b['paid'] else 'UNPAID'}]": idx
                for idx, b in enumerate(st.session_state.bookings)
            }
            selected_label = st.selectbox("Select Booking", list(booking_options.keys()))
            record = st.session_state.bookings[booking_options[selected_label]]
            bk = record["booking"]

            if record["paid"]:
                st.success("Simulated payment completed. Semenggoh E-Pass & QR Code Ready:")
                st.code(record["receipt"], language="text")
                st.caption(f"QR Pass Payload: SEMENGGOH|{bk.booking_id}|{record['visitor'].name}|PAID")
                st.markdown(
                    """
                    <div class="wristband-notice">
                        <strong>Counter Collection Reminder:</strong><br/>
                        Please collect your <strong>paper wristbands and physical tickets</strong> at the counter upon arrival.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                ticket_desc = safe_call_describe(record["ticket"], "Ticket")
                st.write(f"Amount Due: RM {bk.total_price:.2f} | Item: {ticket_desc} x {record['qty']}")
                method = st.radio(
                    "Payment Method",
                    ["Card Payment", "DuitNow QR", "e-Wallet (Sarawak Pay / TnG)"],
                    horizontal=True,
                )
                with st.form("payment_form"):
                    ref = st.text_input("Transaction Reference", value=f"REF{bk.booking_id.replace('-', '')}")
                    card_no = ""
                    holder = ""
                    qr_ref = ""
                    wallet = ""
                    if method == "Card Payment":
                        card_no = st.text_input("Card Number (12+ digits)", value="4111222233334444")
                        holder = st.text_input("Card Holder Name", value=record["visitor"].name)
                    elif method == "DuitNow QR":
                        qr_ref = st.text_input("DuitNow QR Reference", value="DUITNOW-8899")
                    else:
                        wallet = st.selectbox("Select e-Wallet", ["Sarawak Pay", "Touch 'n Go eWallet", "GrabPay"])

                    if st.form_submit_button("Complete Simulated Payment", type="primary"):
                        try:
                            if len(ref.strip()) < 4:
                                raise InvalidPaymentError("Reference must be at least 4 characters.")
                            pid = f"PAY-{getattr(Payment, 'total_payments', 0) + 1:03d}"
                            if method == "Card Payment":
                                pay_obj = CardPayment(pid, bk.total_price, ref.strip(), card_no.strip(), holder.strip())
                            elif method == "DuitNow QR":
                                pay_obj = QRPayment(pid, bk.total_price, ref.strip(), qr_ref.strip())
                            else:
                                pay_obj = WalletPayment(pid, bk.total_price, ref.strip(), wallet)

                            msg = pay_obj.process_payment()
                            receipt_body = (
                                pay_obj.payment_receipt()
                                if hasattr(pay_obj, "payment_receipt") and callable(pay_obj.payment_receipt)
                                else f"Payment ID: {pid} | Status: PAID | Amount: RM {bk.total_price:.2f}"
                            )
                            record["paid"] = True
                            record["receipt"] = (
                                "================ SEMENGGOH E-TICKET ================\n"
                                f"Booking ID : {bk.booking_id}\n"
                                f"Visitor    : {record['visitor'].name} (Age: {record['visitor'].age})\n"
                                f"Session    : {record['experience'].experience_name}\n"
                                f"Ticket     : {ticket_desc} x {record['qty']}\n"
                                f"{receipt_body}\n"
                                "----------------------------------------------------\n"
                                "NOTE: Please collect your paper wristbands and\n"
                                "      physical tickets at the counter.\n"
                                "===================================================="
                            )
                            st.success(str(msg))
                            st.rerun()
                        except (SemenggohError, ValueError, TypeError) as err:
                            st.error(f"Payment Error: {err}")

# =====================================================================
# 5. BOOKLET
# =====================================================================
elif section == "Booklet":
    st.subheader("Semenggoh Interactive Digital Field Booklet")
    st.caption("Flip page by page using the controls below or jump directly to any chapter.")

    spread_labels = [
        "Cover",
        "Pages 02-03: Guardians",
        "Pages 04-05: Forest & Calls",
        "Pages 06-07: Rules & Stamp",
        "Back Cover",
    ]
    max_spread = len(spread_labels) - 1

    chap_cols = st.columns(len(spread_labels))
    for i, label in enumerate(spread_labels):
        btn_style = "primary" if st.session_state.booklet_spread == i else "secondary"
        if chap_cols[i].button(label, key=f"chap_{i}", type=btn_style, use_container_width=True):
            st.session_state.booklet_spread = i
            st.rerun()

    st.markdown("")
    spread = st.session_state.booklet_spread

    if spread == 0:
        _, center_book, _ = st.columns([0.5, 1.4, 0.5])
        with center_book:
            st.markdown(
                f"""
                <div class="book-cover-card">
                    <div>
                        <div class="book-cover-gold">SEMENGGOH NATURE RESERVE &middot; SARAWAK</div>
                        <h2 class="book-cover-title">Borneo<br/><em>Field</em><br/>Booklet</h2>
                        <p style="color: #D6CFC2; font-size: 15px; line-height: 1.6;">
                            An illustrated field &amp; visitor pocket compendium on <strong>Pongo pygmaeus</strong>,
                            rainforest vocalizations, fruiting cycles, and ethical wildlife stewardship.
                        </p>
                    </div>
                    <div>
                        <div style="border-top: 1px solid rgba(226,193,125,0.35); padding-top: 14px; display: flex; justify-content: space-between; font-size: 12px; color: #E2C17D;">
                            <span>ISSUE 01 &middot; {booklet_main.booklet_id} &amp; {booklet_feeding.booklet_id}</span>
                            <span>8 ILLUSTRATED PAGES &rarr;</span>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    elif spread == 1:
        left_p, right_p = st.columns(2, gap="small")
        with left_p:
            st.markdown(
                f"""
                <div class="book-spread-left">
                    <div class="book-page-header">
                        <span>CHAPTER I &middot; {booklet_main.booklet_id}</span>
                        <span>PAGE 02</span>
                    </div>
                    <h3 class="book-page-title">{booklet_main.title}</h3>
                    <p style="font-size: 14px; line-height: 1.65; color: #3D4943;">
                        {booklet_main.show_information()}
                    </p>
                    <div class="book-sketch-box">
                        <strong>Field Biology Snapshot (Pongo pygmaeus)</strong><br/>
                        &bull; <strong>Sanctuary History:</strong> Founded in 1975, ~24 km south of Kuching.<br/>
                        &bull; <strong>Arm Span:</strong> Up to 2.2 meters for brachiation across dipterocarp canopies.<br/>
                        &bull; <strong>Arboreal Nesting:</strong> Builds a fresh leafy platform every single night at 15–25m height.
                    </div>
                    <div class="book-page-footer">
                        <span>Semenggoh Wildlife Guardian</span>
                        <span>02</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with right_p:
            st.markdown(
                """
                <div class="book-spread-right">
                    <div class="book-page-header">
                        <span>NOTABLE NAMED ORANGUTANS</span>
                        <span>PAGE 03</span>
                    </div>
                    <h3 class="book-page-title">Semenggoh Resident Directory</h3>
                    <div class="book-sketch-box">
                        <strong>Senior &amp; Adult Residents:</strong><br/>
                        &bull; <strong>Ritchie (Male, 1981):</strong> Semenggoh Big Boss.<br/>
                        &bull; <strong>Lela (Female, 1981):</strong> The Mystery Lady.<br/>
                        &bull; <strong>Anorma / Arnorma (Male, 1997):</strong> The Mystery Prince.<br/>
                        &bull; <strong>Roxanne (Female, 2005) &amp; Baka (Male, 2005):</strong> The Cunning Mummy &amp; The Mostorious.
                    </div>
                    <div class="book-sketch-box">
                        <strong>Younger Generation &amp; New Additions:</strong><br/>
                        &bull; <strong>Endu (2009), Kidding (2012), Dayung (2015)</strong><br/>
                        &bull; <strong>Roxanne Baby, Sigat &amp; Sem (2016)</strong><br/>
                        &bull; <strong>New Additions:</strong> Shi Tan Ji (2023), Analisa's &amp; Selina's New Born Babies (2022).
                    </div>
                    <div class="entry-stamp">VERIFIED FIELD RECORD</div>
                    <div class="book-page-footer">
                        <span>Borneo Field Notes</span>
                        <span>03</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    elif spread == 2:
        left_p, right_p = st.columns(2, gap="small")
        with left_p:
            st.markdown(
                """
                <div class="book-spread-left">
                    <div class="book-page-header">
                        <span>CHAPTER II &middot; BIOACOUSTICS</span>
                        <span>PAGE 04</span>
                    </div>
                    <h3 class="book-page-title">Primate Vocalization Glossary</h3>
                    <div class="book-sketch-box">
                        <strong>1. The Long-Call (1–2 km range)</strong><br/>
                        Deep bubbling bellows amplified by the adult flanged male's throat sac to declare territory and guide females.
                    </div>
                    <div class="book-sketch-box">
                        <strong>2. Kiss-Squeak Alarm</strong><br/>
                        Sharp intake of air through pursed lips—a polite warning that visitors or predators are standing too close.
                    </div>
                    <div class="book-sketch-box">
                        <strong>3. Branch-Shake Display</strong><br/>
                        Rhythmic swaying and snapping of dead twigs to signal dominance without physical conflict.
                    </div>
                    <div class="book-page-footer">
                        <span>Listen quietly on trails</span>
                        <span>04</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with right_p:
            st.markdown(
                f"""
                <div class="book-spread-right">
                    <div class="book-page-header">
                        <span>ECOLOGY &amp; SEASONS</span>
                        <span>PAGE 05</span>
                    </div>
                    <h3 class="book-page-title">Fruiting Season &amp; Sightings</h3>
                    <p style="font-size: 14px; line-height: 1.65; color: #3D4943;">
                        Semenggoh spans <strong>653 hectares</strong> of regenerating lowland dipterocarp rainforest.
                        Because our orangutans are semi-wild, sightings fluctuate naturally with forest fruiting cycles.
                    </p>
                    <div class="book-sketch-box">
                        <strong>Peak Fruiting Months (Nov – Feb):</strong><br/>
                        Wild figs, durians, and rambutans ripen deep inside the forest—orangutans rarely visit the feeding platform.
                    </div>
                    <div class="book-sketch-box">
                        <strong>Supplementary Feeding Windows:</strong><br/>
                        Morning: <strong>{MORNING_FEEDING_TIME}</strong><br/>
                        Afternoon: <strong>{AFTERNOON_FEEDING_TIME}</strong>
                    </div>
                    <div class="book-page-footer">
                        <span>653 Ha Forest Reserve</span>
                        <span>05</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    elif spread == 3:
        left_p, right_p = st.columns(2, gap="small")
        with left_p:
            st.markdown(
                f"""
                <div class="book-spread-left">
                    <div class="book-page-header">
                        <span>CHAPTER III &middot; {booklet_feeding.booklet_id}</span>
                        <span>PAGE 06</span>
                    </div>
                    <h3 class="book-page-title">{booklet_feeding.title}</h3>
                    <p style="font-size: 14px; line-height: 1.6; color: #3D4943;">
                        {booklet_feeding.show_information()}
                    </p>
                    <div class="book-sketch-box">
                        <strong>Golden Sanctuary Rules:</strong><br/>
                        &bull; Maintain at least <strong>10 meters</strong> distance at all times.<br/>
                        &bull; Turn off camera flash and keep voices hushed (especially around Ritchie!).<br/>
                        &bull; Never bring food, plastic bags, or snacks onto trails.<br/>
                        &bull; If an orangutan approaches the boardwalk, step back calmly behind safety lines.
                    </div>
                    <div class="book-page-footer">
                        <span>Zero-Trace Rainforest Code</span>
                        <span>06</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with right_p:
            latest_note = st.session_state.field_notes[0]
            st.markdown(
                f"""
                <div class="book-spread-right">
                    <div class="book-page-header">
                        <span>VISITOR FIELD STAMP</span>
                        <span>PAGE 07</span>
                    </div>
                    <h3 class="book-page-title">Latest Field Entry</h3>
                    <div class="book-sketch-box">
                        <div class="field-kicker">{latest_note['time']} &middot; {latest_note['zone']}</div>
                        <strong>Recorded by {latest_note['observer']}:</strong><br/>
                        <em>"{latest_note['note']}"</em>
                    </div>
                    <div class="entry-stamp">STAMPED IN BOOKLET LOG</div>
                    <p style="font-size: 13px; color: #5C5248; margin-top: 14px;">
                        Use the form below the book to stamp your own observation onto Page 07.
                    </p>
                    <div class="book-page-footer">
                        <span>Interactive Field Log</span>
                        <span>07</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    else:
        _, center_book, _ = st.columns([0.5, 1.4, 0.5])
        with center_book:
            st.markdown(
                """
                <div class="book-cover-card">
                    <div>
                        <div class="book-cover-gold">CONSERVATION PLEDGE &middot; PAGE 08</div>
                        <h2 class="book-cover-title">Protect Borneo's<br/><em>Living Canopy</em></h2>
                        <p style="color: #D6CFC2; font-size: 15px; line-height: 1.65;">
                            Every visitor ticket supports forest habitat protection, conservation patrols,
                            and long-term wildlife rehabilitation in Sarawak.
                        </p>
                    </div>
                    <div>
                        <div style="border-top: 1px solid rgba(226,193,125,0.35); padding-top: 14px; display: flex; justify-content: space-between; font-size: 12px; color: #E2C17D;">
                            <span>SEMENGGOH WILDLIFE GUARDIAN</span>
                            <span>END OF BOOKLET</span>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("")
    p_prev, p_mid, p_next = st.columns([1, 1.4, 1])
    with p_prev:
        if st.button(
            "<- Flip Previous Page",
            disabled=(spread == 0),
            use_container_width=True,
        ):
            st.session_state.booklet_spread = max(0, spread - 1)
            st.rerun()
    with p_mid:
        st.markdown(
            f"<div style='text-align:center; padding-top:8px; font-weight:600; color:#173A27;'>"
            f"Reading: {spread_labels[spread]} ({spread + 1} of {max_spread + 1})"
            f"</div>",
            unsafe_allow_html=True,
        )
    with p_next:
        if st.button(
            "Flip Next Page ->",
            type="primary",
            disabled=(spread == max_spread),
            use_container_width=True,
        ):
            st.session_state.booklet_spread = min(max_spread, spread + 1)
            st.rerun()

    st.divider()
    st.markdown("#### Stamp Your Observation into the Field Booklet")
    with st.form("field_note_form"):
        fn_col1, fn_col2 = st.columns(2)
        with fn_col1:
            observer_name = st.text_input("Observer Name", placeholder="e.g. Student Researcher")
        with fn_col2:
            obs_zone = st.selectbox(
                "Observation Zone",
                ["Main Feeding Platform", "Botanical & Canopy Trail", "Semenggoh Conservation & Research Gallery"],
            )
        obs_text = st.text_area(
            "Observation Note",
            placeholder="Describe primate behavior, canopy height, vocalizations, or trail flora...",
        )
        if st.form_submit_button("Stamp Note onto Page 07", type="primary"):
            if observer_name.strip() and obs_text.strip():
                st.session_state.field_notes.insert(
                    0,
                    {
                        "time": datetime.now().strftime("%I:%M %p"),
                        "observer": observer_name.strip(),
                        "zone": obs_zone,
                        "note": obs_text.strip(),
                    },
                )
                st.session_state.booklet_spread = 3
                st.success("Field observation stamped onto Page 07 of the booklet!")
                st.rerun()
            else:
                st.warning("Please enter both your name and observation note.")

    with st.expander(f"View All Recorded Field Booklet Logs ({len(st.session_state.field_notes)} entries)"):
        for entry in st.session_state.field_notes:
            st.markdown(
                f"""
                <div class="info-card">
                    <div class="field-kicker">{entry['time']} &middot; {entry['zone']} &middot; BY {entry['observer'].upper()}</div>
                    <span>{entry['note']}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

st.markdown(
    """
    <div class="footer-strip">
        SEMENGGOH NATURE RESERVE &middot; ORANGUTAN CONSERVATION &middot; KUCHING, SARAWAK
    </div>
    """,
    unsafe_allow_html=True,
)
