"""
ShopMate - Budget helpers
Pure functions (no DB) so they are easy to unit-test.
"""
from decimal import Decimal, InvalidOperation


def list_total(items):
    """Sum quantity x estimated_price over items that have a price."""
    total = Decimal("0")
    for item in items or []:
        price = item.get("estimated_price")
        if price is None:
            continue
        try:
            total += Decimal(str(item.get("quantity") or 0)) * Decimal(str(price))
        except InvalidOperation:
            continue
    return total.quantize(Decimal("0.01"))


def budget_status(total, budget):
    """Describe total vs budget for templates.

    Returns dict with Decimal total/budget/remaining, percent used
    (0-100, capped for the progress bar), over (bool) and state:
    'none' (no budget), 'ok', 'warning' (>=80% used) or 'over'.
    """
    total = Decimal(str(total or 0)).quantize(Decimal("0.01"))
    if budget is None:
        return {"total": total, "budget": None, "remaining": None,
                "percent": 0, "over": False, "state": "none"}
    budget = Decimal(str(budget)).quantize(Decimal("0.01"))
    remaining = (budget - total).quantize(Decimal("0.01"))
    if budget > 0:
        percent = int((total / budget * 100).to_integral_value(rounding="ROUND_HALF_UP"))
    else:
        percent = 100 if total > 0 else 0
    over = total > budget
    state = "over" if over else ("warning" if percent >= 80 else "ok")
    return {"total": total, "budget": budget, "remaining": remaining,
            "percent": max(0, min(100, percent)), "over": over, "state": state}


def parse_budget(raw):
    """Parse a budget form value.

    Returns (value, error): value is Decimal or None (empty = clear
    the budget); error is True for invalid input. Accepts a comma as
    the decimal separator (common in Finland).
    """
    if raw is None:
        return None, False
    text = str(raw).strip().replace("€", "").replace(" ", "").replace(",", ".")
    if text == "":
        return None, False
    try:
        value = Decimal(text)
    except InvalidOperation:
        return None, True
    if value < 0 or value > Decimal("999999"):
        return None, True
    return value.quantize(Decimal("0.01")), False
