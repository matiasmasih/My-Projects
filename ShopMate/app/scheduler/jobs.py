"""
ShopMate - Scheduled Jobs

The weekly-reminder job runs every 5 minutes and sends a reminder when
the user's chosen day/time falls inside the last 5-minute window
(so a 15:03 reminder is not missed just because checks run at
:00/:05/:10...). Times are evaluated in Europe/Helsinki, and the
email_delivery_log is checked so a reminder is never sent twice for
the same day.
"""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from config.database import query_all, query_one
from app.models.weekly import get_week_start
from app.services.email_service import send_email, build_reminder_email
from app.utils.translations import get_text as t, normalize_language

TIMEZONE = ZoneInfo("Europe/Helsinki")
CHECK_INTERVAL_MINUTES = 5


def _stored_hhmm(value):
    """Normalize a MariaDB TIME value (timedelta/str/time) to 'HH:MM'."""
    if value is None:
        return None
    if hasattr(value, "total_seconds"):
        total = int(value.total_seconds()) % (24 * 3600)
        return f"{total // 3600:02d}:{(total % 3600) // 60:02d}"
    return str(value)[:5]


def _already_sent_today(user_id, subject, today):
    row = query_one(
        "SELECT id FROM email_delivery_log "
        "WHERE user_id = ? AND subject = ? AND DATE(sent_at) = ? "
        "AND status = 'sent' LIMIT 1",
        (user_id, subject, today),
    )
    return row is not None


def register_jobs(scheduler, app):
    """Register all scheduled jobs with APScheduler."""

    def weekly_reminder_job():
        """Send due weekly reminders (checked every 5 minutes)."""
        with app.app_context():
            now = datetime.now(TIMEZONE)
            window_start = now - timedelta(minutes=CHECK_INTERVAL_MINUTES)

            settings_rows = query_all(
                "SELECT ns.user_id, ns.reminder_day, ns.reminder_time, "
                "u.full_name, u.email, u.language, u.week_start_day "
                "FROM notification_settings ns "
                "JOIN users u ON u.id = ns.user_id "
                "WHERE ns.email_enabled = TRUE"
            )

            for s in settings_rows:
                try:
                    week_start = get_week_start(now.date(), s.get("week_start_day") or "sunday")
                    hhmm = _stored_hhmm(s["reminder_time"])
                    if hhmm is None:
                        continue
                    hour, minute = (int(part) for part in hhmm.split(":"))
                    # The reminder moment for the matching weekday this week.
                    due = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
                    due += timedelta(days=(s["reminder_day"] - now.weekday()) % 7)
                    if due > now:
                        due -= timedelta(days=7)
                    if not (window_start < due <= now):
                        continue

                    lang = normalize_language(s.get("language"))
                    subject = "🛒 " + t("email_subject_reminder", lang)
                    if _already_sent_today(s["user_id"], subject, now.date()):
                        continue

                    items = query_all(
                        "SELECT wi.name, wi.quantity, wi.unit "
                        "FROM weekly_items wi "
                        "LEFT JOIN weekly_item_status ws "
                        "  ON ws.weekly_item_id = wi.id AND ws.week_start_date = ? "
                        "WHERE wi.user_id = ? AND wi.deleted_at IS NULL "
                        "  AND COALESCE(ws.is_purchased, FALSE) = FALSE",
                        (week_start, s["user_id"]),
                    )
                    html = build_reminder_email(s["full_name"], items, lang)
                    send_email(s["user_id"], s["email"], subject, html)
                except Exception:
                    app.logger.exception(
                        "Weekly reminder failed for user %s", s.get("user_id")
                    )

    scheduler.add_job(
        id="weekly_reminder",
        func=weekly_reminder_job,
        trigger="interval",
        minutes=CHECK_INTERVAL_MINUTES,
        replace_existing=True,
    )
    app.logger.info("Scheduled weekly_reminder job (every 5 min check).")

