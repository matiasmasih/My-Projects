"""
ShopMate - History Model
Data access for shopping_history table.
"""
from config.database import query_all, execute


def log_action(user_id, action, weekly_item_id=None, one_time_item_id=None):
    """Record an action in the history."""
    execute(
        "INSERT INTO shopping_history (user_id, action, weekly_item_id, one_time_item_id) "
        "VALUES (?, ?, ?, ?)",
        (user_id, action, weekly_item_id, one_time_item_id)
    )


def get_user_history(user_id, limit=50):
    """Fetch history, joining item names for display."""
    sql = (
        "SELECT sh.id, sh.action, sh.created_at, "
        "wi.name AS weekly_name, oti.name AS onetime_name, "
        "otl.title AS list_title "
        "FROM shopping_history sh "
        "LEFT JOIN weekly_items wi ON sh.weekly_item_id = wi.id "
        "LEFT JOIN one_time_items oti ON sh.one_time_item_id = oti.id "
        "LEFT JOIN one_time_lists otl ON oti.list_id = otl.id "
        "WHERE sh.user_id = ? "
        "ORDER BY sh.created_at DESC LIMIT ?"
    )
    return query_all(sql, (user_id, limit))

def delete_history_item(history_id, user_id):
    """Delete a single history record."""
    execute(
        "DELETE FROM shopping_history WHERE id = ? AND user_id = ?",
        (history_id, user_id)
    )
    return True
