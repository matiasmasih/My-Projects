"""
ShopMate - Format helpers
"""
from decimal import Decimal, InvalidOperation


# Supported currencies
CURRENCIES = ("EUR", "USD", "AFN")
DEFAULT_CURRENCY = "EUR"


def normalize_currency(currency):
    """Return a supported currency code, defaulting to EUR."""
    if currency and currency.upper() in CURRENCIES:
        return currency.upper()
    return DEFAULT_CURRENCY


def format_price(amount, currency=None):
    """Format a price with the user's currency.

    Example:
        format_price(100, 'EUR')  →  "100.00 EUR"
        format_price(2.5, 'AFN')  →  "2.50 AFN"
        format_price(None, 'EUR') →  "" (empty)
        format_price(0, 'EUR')    →  "0.00 EUR"
    """
    if amount is None:
        return ""
    try:
        value = Decimal(str(amount))
    except (InvalidOperation, ValueError):
        return str(amount)
    cur = normalize_currency(currency)
    return f"{value:.2f} {cur}"
