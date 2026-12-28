"""
ShopMate - Sharing Model
Data access for list_shares (share lists with family).
"""
from config.database import query_one, query_all, execute


def share_list(owner_id, shared_with_id, list_type, list_id=None):
    """Share a list with another user. Returns True, or False if already shared."""
    existing = query_one(
        "SELECT id FROM list_shares "
        "WHERE owner_id = ? AND shared_with_id = ? AND list_type = ? "
        "AND ((list_id = ?) OR (list_id IS NULL AND ? IS NULL))",
        (owner_id, shared_with_id, list_type, list_id, list_id),
    )
    if existing:
        return False
    execute(
        "INSERT INTO list_shares (owner_id, shared_with_id, list_type, list_id) "
        "VALUES (?, ?, ?, ?)",
        (owner_id, shared_with_id, list_type, list_id),
    )
    return True


def unshare_list(owner_id, shared_with_id, list_type, list_id=None):
    """Remove a share."""
    execute(
        "DELETE FROM list_shares "
        "WHERE owner_id = ? AND shared_with_id = ? AND list_type = ? "
        "AND ((list_id = ?) OR (list_id IS NULL AND ? IS NULL))",
        (owner_id, shared_with_id, list_type, list_id, list_id),
    )
    return True


def get_shares_for_list(owner_id, list_type, list_id=None):
    """Get users this list is shared with."""
    sql = (
        "SELECT ls.id, ls.shared_with_id, u.full_name, u.email "
        "FROM list_shares ls "
        "JOIN users u ON u.id = ls.shared_with_id "
        "WHERE ls.owner_id = ? AND ls.list_type = ? "
        "AND ((ls.list_id = ?) OR (ls.list_id IS NULL AND ? IS NULL)) "
        "ORDER BY ls.created_at ASC"
    )
    return query_all(sql, (owner_id, list_type, list_id, list_id))


def can_access_one_time_list(list_id, user_id):
    """Return the list if user is owner or it is shared with them, else None."""
    sql = (
        "SELECT l.id, l.user_id AS owner_id, l.title, l.budget, l.status, "
        "l.created_at, l.completed_at, l.archived_at "
        "FROM one_time_lists l "
        "WHERE l.id = ? AND l.deleted_at IS NULL "
        "AND (l.user_id = ? OR EXISTS ("
        "  SELECT 1 FROM list_shares ls "
        "  WHERE ls.list_type = 'one_time' AND ls.list_id = l.id "
        "  AND ls.shared_with_id = ?"
        "))"
    )
    return query_one(sql, (list_id, user_id, user_id))


def get_shared_one_time_lists(user_id):
    """Get one-time lists shared with this user."""
    sql = (
        "SELECT l.id, l.title, l.budget, l.status, l.created_at, "
        "l.completed_at, l.archived_at, u.full_name AS owner_name "
        "FROM list_shares ls "
        "JOIN one_time_lists l ON l.id = ls.list_id AND l.deleted_at IS NULL "
        "JOIN users u ON u.id = ls.owner_id "
        "WHERE ls.list_type = 'one_time' AND ls.shared_with_id = ? "
        "ORDER BY l.created_at DESC"
    )
    return query_all(sql, (user_id,))


def get_shared_weekly_owner_ids(user_id):
    """Get owner ids whose weekly list is shared with this user."""
    rows = query_all(
        "SELECT ls.owner_id, u.full_name AS owner_name "
        "FROM list_shares ls "
        "JOIN users u ON u.id = ls.owner_id "
        "WHERE ls.list_type = 'weekly' AND ls.shared_with_id = ?",
        (user_id,),
    )
    return rows


def can_access_weekly(owner_id, user_id):
    """True if user is the owner or the weekly list is shared with them."""
    if owner_id == user_id:
        return True
    row = query_one(
        "SELECT id FROM list_shares "
        "WHERE owner_id = ? AND shared_with_id = ? AND list_type = 'weekly'",
        (owner_id, user_id),
    )
    return row is not None
