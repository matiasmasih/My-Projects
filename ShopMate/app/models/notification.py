"""
ShopMate - Notification Model
Data access for notification_settings table.
"""
from config.database import query_one, execute


def get_settings(user_id):
    """Get notification settings, creating default if missing."""
    sql = (
        "SELECT id, email_enabled, reminder_day, reminder_time, timezone "
        "FROM notification_settings WHERE user_id = ?"
    )
    row = query_one(sql, (user_id,))

    if not row:
        execute(
            "INSERT INTO notification_settings (user_id, email_enabled, reminder_day, reminder_time, timezone) "
            "VALUES (?, TRUE, 6, '15:00:00', 'Europe/Helsinki')",
            (user_id,)
        )
        row = query_one(sql, (user_id,))

    return row


def update_settings(user_id, email_enabled, reminder_day, reminder_time):
    """Update notification settings."""
    execute(
        "INSERT INTO notification_settings "
        "(user_id, email_enabled, reminder_day, reminder_time, timezone) "
        "VALUES (?, ?, ?, ?, 'Europe/Helsinki') "
        "ON DUPLICATE KEY UPDATE email_enabled = VALUES(email_enabled), "
        "reminder_day = VALUES(reminder_day), "
        "reminder_time = VALUES(reminder_time)",
        (user_id, email_enabled, reminder_day, reminder_time)
    )
    return True
