"""
Payment processing hierarchy demonstrating 3-level inheritance and super().
Group DNA: G02-A2B4-K28
Author: Christine Kee Yan Xin (109385)
"""

from abc import ABC, abstractmethod
from exceptions import InvalidPaymentError


# [R4] Abstract class with >= 2 @abstractmethod
# [R5] Inheritance Level 1: Parent (Payment)
class Payment(ABC):
    """Abstract base class representing a booking payment."""

    # [R2] Class attribute
    total_payments = 0

    def __init__(self, payment_id: str, amount: float, status: str = "Pending"):
        """Initialize a payment with ID, validated amount, and status."""
        if amount <= 0:
            raise InvalidPaymentError("Payment amount must be greater than RM 0.")
        self.payment_id = payment_id
        self.amount = float(amount)
        self.status = status
        Payment.total_payments += 1

    @abstractmethod
    def process_payment(self) -> str:
        """Process the payment and return confirmation status."""
        pass

    @abstractmethod
    def payment_receipt(self) -> str:
        """Generate a formatted receipt string."""
        pass


# [R5] Inheritance Level 2: Child (DigitalPayment -> Payment)
class DigitalPayment(Payment, ABC):
    """Abstract subclass for electronic/digital payment methods."""

    def __init__(self, payment_id: str, amount: float, transaction_ref: str, status: str = "Pending"):
        super().__init__(payment_id, amount, status)
        self._transaction_ref = transaction_ref  # Protected attribute (# transaction_ref)
        if not self.validate_reference():
            raise InvalidPaymentError(f"Invalid digital transaction reference: '{transaction_ref}'.")

    def validate_reference(self) -> bool:
        """Validate that transaction reference is non-empty and at least 4 chars."""
        return bool(self._transaction_ref and len(self._transaction_ref.strip()) >= 4)

    def payment_receipt(self) -> str:
        """Return standard digital payment receipt."""
        return (
            f"[Receipt {self.payment_id}] Ref: {self._transaction_ref} | "
            f"Amount: RM {self.amount:.2f} | Status: {self.status}"
        )


# [R5] Inheritance Level 3: Grandchild 1 (CardPayment -> DigitalPayment -> Payment)
class CardPayment(DigitalPayment):
    """Concrete payment class for credit/debit card transactions."""

    def __init__(self, payment_id: str, amount: float, transaction_ref: str, card_number: str, card_holder: str):
        super().__init__(payment_id, amount, transaction_ref)
        cleaned = card_number.replace(" ", "").replace("-", "")
        if len(cleaned) < 12 or not cleaned.isdigit():
            raise InvalidPaymentError("Card number must contain at least 12 digits.")
        if not card_holder.strip():
            raise InvalidPaymentError("Card holder name cannot be empty.")
        self.card_number = cleaned
        self.card_holder = card_holder.strip()

    def process_payment(self) -> str:
        """Process card payment and update status."""
        self.status = "Paid (Card)"
        masked = f"****-****-****-{self.card_number[-4:]}"
        return f"Card payment of RM {self.amount:.2f} approved for {self.card_holder} ({masked})."


# [R5] Inheritance Level 3: Grandchild 2 (QRPayment -> DigitalPayment -> Payment)
class QRPayment(DigitalPayment):
    """Concrete payment class for DuitNow / QR code transactions."""

    def __init__(self, payment_id: str, amount: float, transaction_ref: str, qr_reference: str):
        super().__init__(payment_id, amount, transaction_ref)
        if not qr_reference.strip():
            raise InvalidPaymentError("QR reference code cannot be empty.")
        self.qr_reference = qr_reference.strip()

    def process_payment(self) -> str:
        """Process QR payment and update status."""
        self.status = "Paid (QR)"
        return f"QR payment of RM {self.amount:.2f} verified via QR Ref: {self.qr_reference}."


# [R5] Inheritance Level 3: Grandchild 3 (WalletPayment -> DigitalPayment -> Payment)
class WalletPayment(DigitalPayment):
    """Concrete payment class for e-Wallet transactions (e.g., Sarawak Pay, TnG)."""

    def __init__(self, payment_id: str, amount: float, transaction_ref: str, wallet_type: str):
        super().__init__(payment_id, amount, transaction_ref)
        if not wallet_type.strip():
            raise InvalidPaymentError("Wallet type cannot be empty.")
        self.wallet_type = wallet_type.strip()

    def process_payment(self) -> str:
        """Process e-Wallet payment and update status."""
        self.status = "Paid (e-Wallet)"
        return f"{self.wallet_type} wallet payment of RM {self.amount:.2f} completed (Ref: {self._transaction_ref})."
