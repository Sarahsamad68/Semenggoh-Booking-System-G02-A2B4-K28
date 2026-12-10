"""Payment domain classes implementing 3-level inheritance and polymorphism (# [R1]–# [R10])."""

from abc import ABC, abstractmethod
from exceptions import InvalidPaymentError


class Payment(ABC):
    """Level 1 abstract base class for all Semenggoh simulated payments."""

    total_payments = 0

    def __init__(self, payment_id, amount, reference):
        if not str(payment_id).strip():
            raise InvalidPaymentError("Payment ID cannot be empty.")
        if float(amount) <= 0:
            raise InvalidPaymentError("Payment amount must be greater than RM 0.00.")
        if not self.validate_reference(reference):
            raise InvalidPaymentError("Transaction reference must be at least 4 characters.")
        self._payment_id = str(payment_id).strip()
        self._amount = float(amount)
        self._reference = str(reference).strip()
        self._status = "PENDING"

    @property
    def payment_id(self):
        return self._payment_id

    @property
    def amount(self):
        return self._amount

    @property
    def reference(self):
        return self._reference

    @property
    def status(self):
        return self._status

    @staticmethod
    def validate_reference(reference):
        """Validate that transaction reference is non-empty and >= 4 characters (# [R7])."""
        return bool(reference) and len(str(reference).strip()) >= 4

    @abstractmethod
    def process_payment(self):
        """Process the payment and return confirmation text (# [R4])."""

    def payment_receipt(self):
        """Return formatted receipt lines."""
        return (
            f"Payment ID : {self.payment_id}\n"
            f"Reference  : {self.reference}\n"
            f"Amount Paid: RM {self.amount:.2f}\n"
            f"Status     : {self.status}"
        )


class DigitalPayment(Payment, ABC):
    """Level 2 abstract class for electronic/cashless payment channels (# [R5])."""

    def __init__(self, payment_id, amount, reference):
        super().__init__(payment_id, amount, reference)
        self._transaction_ref = str(reference).strip()

    @property
    def transaction_ref(self):
        return self._transaction_ref

    def _mark_paid(self):
        if self._status != "PAID":
            self._status = "PAID"
            Payment.total_payments += 1


class CardPayment(DigitalPayment):
    """Level 3 concrete class for credit/debit card payments."""

    def __init__(self, payment_id, amount, reference, card_number, holder_name):
        super().__init__(payment_id, amount, reference)
        digits = "".join(ch for ch in str(card_number) if ch.isdigit())
        if len(digits) < 12:
            raise InvalidPaymentError("Card number must contain at least 12 digits.")
        if not str(holder_name).strip():
            raise InvalidPaymentError("Card holder name is required.")
        self._card_last4 = digits[-4:]
        self._holder_name = str(holder_name).strip()

    @property
    def card_last4(self):
        return self._card_last4

    @property
    def holder_name(self):
        return self._holder_name

    def process_payment(self):
        self._mark_paid()
        return f"CardPayment {self.payment_id}: Paid RM {self.amount:.2f} via Card ****{self.card_last4} | Ref: {self.reference}"

    def payment_receipt(self):
        return (
            super().payment_receipt()
            + f"\nMethod     : Card ending in {self.card_last4} ({self.holder_name})"
        )


class QRPayment(DigitalPayment):
    """Level 3 concrete class for DuitNow QR payments."""

    def __init__(self, payment_id, amount, reference, qr_ref):
        super().__init__(payment_id, amount, reference)
        if not qr_ref or len(str(qr_ref).strip()) < 4:
            raise InvalidPaymentError("DuitNow QR reference must be at least 4 characters.")
        self._qr_reference = str(qr_ref).strip()

    @property
    def qr_reference(self):
        return self._qr_reference

    @qr_reference.setter
    def qr_reference(self, value):
        if not value or len(str(value).strip()) < 4:
            raise InvalidPaymentError("DuitNow QR reference must be at least 4 characters.")
        self._qr_reference = str(value).strip()

    def process_payment(self):
        self._mark_paid()
        return f"QRPayment {self.payment_id}: Paid RM {self.amount:.2f} via DuitNow QR ({self.qr_reference}) | Ref: {self.reference}"

    def payment_receipt(self):
        return super().payment_receipt() + f"\nMethod     : DuitNow QR ({self.qr_reference})"


class WalletPayment(DigitalPayment):
    """Level 3 concrete class for e-Wallet payments (Sarawak Pay, Touch 'n Go, GrabPay)."""

    def __init__(self, payment_id, amount, reference, wallet_name):
        super().__init__(payment_id, amount, reference)
        if not str(wallet_name).strip():
            raise InvalidPaymentError("e-Wallet provider name is required.")
        self._wallet_type = str(wallet_name).strip()

    @property
    def wallet_type(self):
        return self._wallet_type

    @wallet_type.setter
    def wallet_type(self, value):
        if not str(value).strip():
            raise InvalidPaymentError("e-Wallet provider name is required.")
        self._wallet_type = str(value).strip()

    def process_payment(self):
        self._mark_paid()
        return f"WalletPayment {self.payment_id}: Paid RM {self.amount:.2f} via {self.wallet_type} | Ref: {self.reference}"

    def payment_receipt(self):
        return super().payment_receipt() + f"\nMethod     : e-Wallet ({self.wallet_type})"
