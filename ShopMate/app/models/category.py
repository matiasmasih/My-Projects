"""
ShopMate - Categories Model
Data access for the categories table.
"""
from datetime import datetime, timezone
from config.database import query_one, query_all, execute


def get_user_categories(user_id):
    """Return all non-deleted categories for a user."""
    sql = (
        "SELECT id, name, icon, created_at "
        "FROM categories "
        "WHERE user_id = ? AND deleted_at IS NULL "
        "ORDER BY name ASC"
    )
    return query_all(sql, (user_id,))


def get_category(cat_id, user_id):
    """Fetch a single category owned by the user."""
    sql = (
        "SELECT id, name, icon, created_at "
        "FROM categories "
        "WHERE id = ? AND user_id = ? AND deleted_at IS NULL"
    )
    return query_one(sql, (cat_id, user_id))


def get_category_by_name(user_id, name):
    """Fetch a category by name, including soft-deleted ones."""
    return query_one(
        "SELECT id, name, icon, deleted_at FROM categories "
        "WHERE user_id = ? AND name = ?",
        (user_id, name),
    )


def restore_category(cat_id, user_id, icon=None):
    """Revive a soft-deleted category."""
    execute(
        "UPDATE categories SET deleted_at = NULL, icon = ? "
        "WHERE id = ? AND user_id = ?",
        (icon, cat_id, user_id),
    )
    return True


def create_category(user_id, name, icon=None):
    """Create a new category."""
    return execute(
        "INSERT INTO categories (user_id, name, icon) VALUES (?, ?, ?)",
        (user_id, name, icon),
    )


def update_category(cat_id, user_id, name, icon=None):
    """Update a category."""
    execute(
        "UPDATE categories SET name=?, icon=? "
        "WHERE id=? AND user_id=? AND deleted_at IS NULL",
        (name, icon, cat_id, user_id),
    )
    return True


def soft_delete_category(cat_id, user_id):
    """Soft-delete a category."""
    execute(
        "UPDATE categories SET deleted_at=? "
        "WHERE id=? AND user_id=? AND deleted_at IS NULL",
        (datetime.now(timezone.utc).replace(tzinfo=None), cat_id, user_id),
    )
    return True
