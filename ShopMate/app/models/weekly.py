"""
ShopMate - Weekly Items Model
Data access for weekly_items and weekly_item_status tables.
"""
from datetime import date, datetime, timedelta, timezone
from config.database import query_one, query_all, execute


def get_week_start(d: date = None, start_day: str = "sunday") -> date:
    """Return the first day of the week containing d.

    start_day is "monday" or "sunday" (the user's saved preference).
    """
    if d is None:
        d = date.today()
    # weekday(): Monday=0 ... Sunday=6
    if start_day == "monday":
        offset = d.weekday()
    else:
        offset = (d.weekday() + 1) % 7
    return d - timedelta(days=offset)


def get_week_days(start_day: str = "sunday", d: date = None):
    """Return the 7 dates of the current week, in display order."""
    first = get_week_start(d, start_day)
    return [first + timedelta(days=i) for i in range(7)]


def get_user_weekly_items(user_id, week_start=None):
    """Return all non-deleted weekly items for a user, with current week status."""
    if week_start is None:
        week_start = get_week_start()

    sql = (
        "SELECT wi.id, wi.name, wi.quantity, wi.unit, wi.estimated_price, "
        "wi.notes, wi.barcode, wi.category_id, c.name AS category_name, "
        "COALESCE(ws.is_purchased, FALSE) AS is_purchased, "
        "ws.purchased_at "
        "FROM weekly_items wi "
        "LEFT JOIN categories c ON c.id = wi.category_id AND c.deleted_at IS NULL "
        "LEFT JOIN weekly_item_status ws "
        "  ON ws.weekly_item_id = wi.id AND ws.week_start_date = ? "
        "WHERE wi.user_id = ? AND wi.deleted_at IS NULL "
        "ORDER BY wi.created_at DESC"
    )
    return query_all(sql, (week_start, user_id))


def get_weekly_item(item_id, user_id):
    """Fetch a single weekly item owned by the user."""
    sql = (
        "SELECT id, user_id, category_id, name, quantity, unit, "
        "estimated_price, notes, barcode, created_at "
        "FROM weekly_items "
        "WHERE id = ? AND user_id = ? AND deleted_at IS NULL"
    )
    return query_one(sql, (item_id, user_id))


def find_weekly_item_by_barcode(user_id, barcode):
    """Find a previous weekly item by barcode, for quick re-adding."""
    if not barcode:
        return None
    sql = (
        "SELECT id, category_id, name, quantity, unit, estimated_price, notes, barcode "
        "FROM weekly_items "
        "WHERE user_id = ? AND barcode = ? AND deleted_at IS NULL "
        "ORDER BY created_at DESC LIMIT 1"
    )
    return query_one(sql, (user_id, barcode))


def create_weekly_item(user_id, data):
    """Create a new weekly item."""
    sql = (
        "INSERT INTO weekly_items "
        "(user_id, category_id, name, quantity, unit, estimated_price, notes, barcode) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)"
    )
    return execute(sql, (
        user_id,
        data.get("category_id"),
        data["name"],
        data["quantity"],
        data["unit"],
        data.get("estimated_price"),
        data.get("notes"),
        data.get("barcode"),
    ))


def update_weekly_item(item_id, user_id, data):
    """Update an existing weekly item."""
    sql = (
        "UPDATE weekly_items SET "
        "category_id=?, name=?, quantity=?, unit=?, estimated_price=?, notes=?, barcode=? "
        "WHERE id=? AND user_id=? AND deleted_at IS NULL"
    )
    execute(sql, (
        data.get("category_id"),
        data["name"],
        data["quantity"],
        data["unit"],
        data.get("estimated_price"),
        data.get("notes"),
        data.get("barcode"),
        item_id,
        user_id,
    ))
    return True


def soft_delete_weekly_item(item_id, user_id):
    """Soft-delete a weekly item."""
    execute(
        "UPDATE weekly_items SET deleted_at=? WHERE id=? AND user_id=? AND deleted_at IS NULL",
        (datetime.now(timezone.utc).replace(tzinfo=None), item_id, user_id),
    )
    return True


def set_purchase_status(weekly_item_id, week_start, is_purchased):
    """Upsert purchase status for a given week."""
    existing = query_one(
        "SELECT id FROM weekly_item_status WHERE weekly_item_id=? AND week_start_date=?",
        (weekly_item_id, week_start),
    )
    purchased_at = datetime.now(timezone.utc).replace(tzinfo=None) if is_purchased else None

    if existing:
        execute(
            "UPDATE weekly_item_status SET is_purchased=?, purchased_at=? WHERE id=?",
            (is_purchased, purchased_at, existing["id"]),
        )
    else:
        execute(
            "INSERT INTO weekly_item_status "
            "(weekly_item_id, week_start_date, is_purchased, purchased_at) "
            "VALUES (?, ?, ?, ?)",
            (weekly_item_id, week_start, is_purchased, purchased_at),
        )
    return True

def get_weekly_budget(user_id):
    """Get the user's weekly budget, or None if not set."""
    row = query_one(
        "SELECT budget FROM weekly_budget WHERE user_id = ?",
        (user_id,)
    )
    return row["budget"] if row else None


def set_weekly_budget(user_id, budget):
    """Set or update the user's weekly budget. budget can be None to clear."""
    if budget is None:
        execute(
            "DELETE FROM weekly_budget WHERE user_id = ?",
            (user_id)
        )
    else:
        existing = query_one(
            "SELECT id FROM weekly_budget WHERE user_id = ?",
            (user_id)
        )
        if existing:
            execute(
                "UPDATE weekly_budget SET budget = ? WHERE user_id = ?",
                (budget, user_id)
            )
        else:
            execute(
                "INSERT INTO weekly_budget (user_id, budget) VALUES (?, ?)",
                (user_id, budget)
            )
    return True


def get_smart_suggestions(user_id, week_start, limit=8):
    """Frequent items that are not in this week's list yet."""
    current = query_all(
        "SELECT LOWER(name) AS name FROM weekly_items "
        "WHERE user_id = ? AND deleted_at IS NULL",
        (user_id,),
    )
    current_names = {row["name"] for row in current}

    rows = query_all(
        "SELECT name, quantity, unit, estimated_price, category_id, barcode, "
        "COUNT(*) AS times FROM ("
        "  SELECT name, quantity, unit, estimated_price, category_id, barcode "
        "  FROM weekly_items WHERE user_id = ? "
        "  UNION ALL "
        "  SELECT oi.name, oi.quantity, oi.unit, oi.estimated_price, "
        "         oi.category_id, oi.barcode "
        "  FROM one_time_items oi "
        "  JOIN one_time_lists ol ON ol.id = oi.list_id "
        "  WHERE ol.user_id = ?"
        ") AS all_items "
        "GROUP BY name, quantity, unit, estimated_price, category_id, barcode "
        "ORDER BY times DESC, name ASC LIMIT 30",
        (user_id, user_id),
    )

    suggestions = []
    seen = set()
    for row in rows:
        key = (row["name"] or "").lower()
        if key in current_names or key in seen:
            continue
        seen.add(key)
        suggestions.append(row)
        if len(suggestions) >= limit:
            break
    return suggestions
