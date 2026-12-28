"""
ShopMate - Notification Routes
"""
from datetime import time, timedelta
from flask import render_template, flash, redirect, url_for
from flask_login import login_required, current_user

from app.notifications import bp
from app.notifications.forms import NotificationForm
from app.models import notification as notif_model
from app.utils.translations import get_text as t


def _td_to_str(td):
    """Convert timedelta / time / string to 'HH:MM' string."""
    if td is None:
        return "15:00"
    if isinstance(td, str):
        return td[:5]
    if isinstance(td, time):
        return td.strftime("%H:%M")
    if isinstance(td, timedelta):
        total = int(td.total_seconds())
        h = total // 3600
        m = (total % 3600) // 60
        return f"{h:02d}:{m:02d}"
    return "15:00"


def _parse_time(input_str):
    """Parse 'HH:MM' or 'H:MM AM/PM' into 'HH:MM:SS' string."""
    s = input_str.strip().upper()
    ampm = None
    if s.endswith("AM") or s.endswith("PM"):
        ampm = s[-2:]
        s = s[:-2].strip()

    try:
        h, m = s.split(":")
        h = int(h)
        m = int(m)
    except ValueError:
        return "15:00:00"

    if ampm == "PM" and h < 12:
        h += 12
    if ampm == "AM" and h == 12:
        h = 0

    h = max(0, min(23, h))
    m = max(0, min(59, m))
    return f"{h:02d}:{m:02d}:00"


@bp.route("/notifications", methods=["GET", "POST"])
@login_required
def index():
    settings = notif_model.get_settings(current_user.id)
    form = NotificationForm()

    day_keys = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
    form.reminder_day.choices = [(i, t(day_keys[i])) for i in range(7)]

    if form.validate_on_submit():
        time_str = _parse_time(form.reminder_time.data)
        notif_model.update_settings(
            current_user.id,
            form.email_enabled.data,
            form.reminder_day.data,
            time_str
        )
        flash(t("notification_saved"), "success")
        return redirect(url_for("notifications.index"))

    if not form.is_submitted():
        form.email_enabled.data = bool(settings["email_enabled"])
        form.reminder_day.data = settings["reminder_day"]
        form.reminder_time.data = _td_to_str(settings["reminder_time"])

    return render_template("notifications/index.html", form=form, settings=settings)
