"""Custom exception hierarchy for Semenggoh Wildlife Guardian (# [R8], # [R10])."""


class SemenggohError(Exception):
    """Base exception for all Semenggoh Wildlife Guardian domain and validation errors."""

    def __init__(self, message="An error occurred in Semenggoh Wildlife Guardian."):
        super().__init__(message)
        self.message = message


class InvalidBookingError(SemenggohError):
    """Raised when visitor details, ticket parameters, dates, or booking quantities are invalid."""


class InvalidPaymentError(SemenggohError):
    """Raised when payment references, card details, or payment amounts are invalid."""
