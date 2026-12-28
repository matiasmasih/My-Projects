"""
ShopMate - User Session Model
Data access for user_sessions table.
"""
import secrets

from config.database import query_one, query_all, execute


def create_session(user_id, device, ip_address):
    """Create a session record and return its token."""
    token = secrets.token_hex(32)
    execute(
        "INSERT INTO user_sessions (user_id, session_token, device, ip_address) "
        "VALUES (?, ?, ?, ?)",
        (user_id, token, (device or "")[:255], ip_address),
    )
    return token


def get_user_sessions(user_id):
    """All active sessions for a user, newest first."""
    return query_all(
        "SELECT id, session_token, device, ip_address, created_at, last_seen "
        "FROM user_sessions WHERE user_id = ? ORDER BY last_seen DESC",
        (user_id,),
    )


def is_session_valid(user_id, token):
    """True if this session token still exists for the user."""
    if not token:
        return False
    row = query_one(
        "SELECT id FROM user_sessions WHERE user_id = ? AND session_token = ?",
        (user_id, token),
    )
    return row is not None


def touch_session(token):
    """Update last_seen for a session."""
    execute(
        "UPDATE user_sessions SET last_seen = CURRENT_TIMESTAMP "
        "WHERE session_token = ?",
        (token,),
    )


def delete_session(user_id, session_id):
    """Delete one session belonging to the user."""
    execute(
        "DELETE FROM user_sessions WHERE id = ? AND user_id = ?",
        (session_id, user_id),
    )
    return True


def delete_other_sessions(user_id, current_token):
    """Delete all sessions except the current one."""
    execute(
        "DELETE FROM user_sessions WHERE user_id = ? AND session_token != ?",
        (user_id, current_token or ""),
    )
    return True
