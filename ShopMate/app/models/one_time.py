"""
ShopMate - One-Time Shopping Model
Data access for one_time_lists and one_time_items.
"""
from datetime import datetime, timezone
from config.database import query_one, query_all, execute


# --- LISTS ---

def get_user_lists(user_id):
    """Get all non-deleted one-time lists."""
    sql = (
        "SELECT id, title, budget, status, created_at, completed_at, archived_at "
        "FROM one_time_lists "
        "WHERE user_id = ? AND deleted_at IS NULL "
        "ORDER BY created_at DESC"
    )
    return query_all(sql, (user_id,))


def get_list(list_id, user_id):
    """Get a single list."""
    sql = (
        "SELECT id, title, budget, status, created_at, completed_at, archived_at "
        "FROM one_time_lists "
        "WHERE id = ? AND user_id = ? AND deleted_at IS NULL"
    )
    return query_one(sql, (list_id, user_id))


def create_list(user_id, title):
    """Create a new list."""
    return execute(
        "INSERT INTO one_time_lists (user_id, title, status) VALUES (?, ?, 'active')",
        (user_id, title),
    )


def update_list_status(list_id, user_id, status):
    """Update list status (active, completed, archived)."""
    timestamp_col = ""
    if status == "completed":
        timestamp_col = ", completed_at = ?"
    elif status == "archived":
        timestamp_col = ", archived_at = ?"

    if timestamp_col:
        execute(
            f"UPDATE one_time_lists SET status = ? {timestamp_col} "
            "WHERE id = ? AND user_id = ? AND deleted_at IS NULL",
            (status, datetime.now(timezone.utc).replace(tzinfo=None), list_id, user_id),
        )
    else:
        execute(
            "UPDATE one_time_lists SET status = ? "
            "WHERE id = ? AND user_id = ? AND deleted_at IS NULL",
            (status, list_id, user_id),
        )
    return True


def delete_list(list_id, user_id):
    """Soft delete a list."""
    execute(
        "UPDATE one_time_lists SET deleted_at = ? "
        "WHERE id = ? AND user_id = ? AND deleted_at IS NULL",
        (datetime.now(timezone.utc).replace(tzinfo=None), list_id, user_id),
    )
    return True


# --- ITEMS ---

def get_list_items(list_id):
    """Get all items for a specific list."""
    sql = (
        "SELECT oi.id, oi.name, oi.quantity, oi.unit, oi.is_purchased, "
        "oi.category_id, oi.estimated_price, oi.barcode, "
        "c.name AS category_name, c.icon AS category_icon "
        "FROM one_time_items oi "
        "LEFT JOIN categories c ON c.id = oi.category_id AND c.deleted_at IS NULL "
        "WHERE oi.list_id = ? AND oi.deleted_at IS NULL "
        "ORDER BY oi.created_at ASC"
    )
    return query_all(sql, (list_id,))

def create_item(list_id, data):
    """Create an item in a list."""
    sql = (
        "INSERT INTO one_time_items "
        "(list_id, category_id, name, quantity, unit, estimated_price, barcode) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)"
    )
    return execute(sql, (
        list_id,
        data.get("category_id"),
        data["name"],
        data["quantity"],
        data["unit"],
        data.get("estimated_price"),
        data.get("barcode"),
    ))

def toggle_item(item_id, list_id):
    """Toggle item purchased status."""
    item = query_one(
        "SELECT is_purchased FROM one_time_items "
        "WHERE id = ? AND list_id = ? AND deleted_at IS NULL",
        (item_id, list_id)
    )
    if not item:
        return None

    new_status = not item["is_purchased"]
    execute(
        "UPDATE one_time_items SET is_purchased = ? "
        "WHERE id = ? AND list_id = ? AND deleted_at IS NULL",
        (new_status, item_id, list_id)
    )
    return new_status


def delete_item(item_id, list_id):
    """Soft delete an item."""
    execute(
        "UPDATE one_time_items SET deleted_at = ? WHERE id = ? AND list_id = ?",
        (datetime.now(timezone.utc).replace(tzinfo=None), item_id, list_id)
    )
    return True

def update_list_budget(list_id, user_id, budget):
    """Update the budget for a list. budget can be None (clear)."""
    execute(
        "UPDATE one_time_lists SET budget = ? "
        "WHERE id = ? AND user_id = ? AND deleted_at IS NULL",
        (budget, list_id, user_id),
    )
    return True
