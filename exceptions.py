"""
Custom exception hierarchy for the Semenggoh Booking System.
Group DNA: G02-A2B4-K28 (A=2 Registry+Factory, B=4 Random Events with seed K=28)
Author: Christine Kee Yan Xin (109385)
"""


# [R8] Custom exceptions: 1 base + 2 children
class SemenggohError(Exception):
    """Base exception class for all Semenggoh Booking System errors."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class InvalidPaymentError(SemenggohError):
    """Raised when a payment amount, reference, or card detail is invalid."""

    def __init__(self, message: str = "Invalid payment details provided."):
        super().__init__(message)


class InvalidBookingError(SemenggohError):
    """Raised when booking inputs, dates, or ticket parameters are invalid."""

    def __init__(self, message: str = "Invalid booking parameters provided."):
        super().__init__(message)
