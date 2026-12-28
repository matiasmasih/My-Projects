"""
ShopMate - Settings Routes
"""
from datetime import date

from flask import render_template, flash, redirect, url_for, request, session
from flask_login import login_required, current_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from app.settings import bp
from app.settings.forms import PasswordChangeForm, PreferencesForm, DeleteAccountForm
from app.models import user as user_model
from app.models import notification as notif_model
from app.models import session as session_model
from app.models import weekly as weekly_model
from app.services.budget import parse_budget
from app.models.weekly import get_week_days
from app.utils.translations import get_text as t


@bp.route("/settings", methods=["GET", "POST"])
@login_required
def index():
    pw_form = PasswordChangeForm()
    pref_form = PreferencesForm()
    delete_form = DeleteAccountForm()

    # Language preference
    if "submit_pref" in request.form and pref_form.validate_on_submit():
        new_lang = pref_form.language.data
        user_model.update_user_language(current_user.id, new_lang)
        session["language"] = new_lang
        flash(t("language_saved"), "success")
        return redirect(url_for("settings.index"))

    # Theme preference
    if "submit_theme" in request.form:
        theme = request.form.get("theme", "auto")
        if theme in ("light", "dark", "auto"):
            user_model.update_user_theme(current_user.id, theme)
            flash(t("theme_saved"), "success")
        else:
            flash(t("generic_error"), "danger")
        return redirect(url_for("settings.index"))

    # Currency preference
    if "submit_currency" in request.form:
        currency = request.form.get("currency", "EUR")
        if currency in ("EUR", "USD", "AFN"):
            user_model.update_user_currency(current_user.id, currency)
            flash(t("currency_saved"), "success")
        else:
            flash(t("generic_error"), "danger")
        return redirect(url_for("settings.index"))

    # Default unit preference
    if "submit_unit" in request.form:
        unit = request.form.get("default_unit", "pcs")
        if unit in ("pcs", "kg", "g", "L", "ml", "pack", "box"):
            user_model.update_user_default_unit(current_user.id, unit)
            flash(t("unit_saved"), "success")
        else:
            flash(t("generic_error"), "danger")
        return redirect(url_for("settings.index"))

    # Week start preference
    if "submit_week_start" in request.form:
        week_start_day = request.form.get("week_start_day", "sunday")
        if week_start_day in ("monday", "sunday"):
            user_model.update_user_week_start_day(current_user.id, week_start_day)
            flash(t("week_start_saved"), "success")
        else:
            flash(t("generic_error"), "danger")
        return redirect(url_for("settings.index"))


    # Font size preference
    if "submit_font_size" in request.form:
        font_size = request.form.get("font_size", "medium")
        if font_size in ("small", "medium", "large"):
            user_model.update_user_font_size(current_user.id, font_size)
            flash(t("font_size_saved"), "success")
        else:
            flash(t("generic_error"), "danger")
        return redirect(url_for("settings.index"))


    # Notification preference
    if "submit_notifications" in request.form:
        email_enabled = request.form.get("email_enabled") == "on"
        try:
            reminder_day = int(request.form.get("reminder_day", 6))
        except ValueError:
            reminder_day = 6
        if reminder_day not in range(7):
            reminder_day = 6
        reminder_time = request.form.get("reminder_time", "15:00")
        parts = reminder_time.split(":")
        try:
            hh, mm = int(parts[0]), int(parts[1])
            if not (0 <= hh <= 23 and 0 <= mm <= 59):
                raise ValueError
            reminder_time = f"{hh:02d}:{mm:02d}:00"
        except (ValueError, IndexError):
            reminder_time = "15:00:00"
        notif_model.update_settings(
            current_user.id, email_enabled, reminder_day, reminder_time
        )
        flash(t("notification_saved"), "success")
        return redirect(url_for("settings.index"))


    # Default weekly budget preference
    if "submit_default_budget" in request.form:
        value, error = parse_budget(request.form.get("default_budget", ""))
        if error:
            flash(t("generic_error"), "danger")
        else:
            weekly_model.set_weekly_budget(current_user.id, value)
            flash(t("default_budget_saved"), "success")
        return redirect(url_for("settings.index"))

    # Password change
    if "submit_pw" in request.form and pw_form.validate_on_submit():
        if not check_password_hash(current_user.password_hash, pw_form.current_password.data):
            flash(t("current_password_incorrect"), "danger")
        else:
            new_hash = generate_password_hash(pw_form.new_password.data)
            user_model.update_user_password(current_user.id, new_hash)
            flash(t("password_updated"), "success")
            return redirect(url_for("settings.index"))

    # Delete account
    if "submit_delete" in request.form and delete_form.validate_on_submit():
        if not check_password_hash(current_user.password_hash, delete_form.password.data):
            flash(t("password_incorrect_delete"), "danger")
        elif delete_form.confirm.data.strip().upper() != "DELETE":
            flash(t("type_delete_error"), "danger")
        else:
            user_model.delete_user_account(current_user.id)
            lang = session.get("language")
            logout_user()
            session.clear()
            if lang:
                session["language"] = lang
            flash(t("account_deleted"), "info")
            return redirect(url_for("auth.login"))

    # Pre-fill preferences
    if not pref_form.is_submitted():
        pref_form.language.data = current_user.language or "en"

    week_start_day = current_user.week_start_day or "sunday"
    return render_template(
        "settings/index.html",
        pw_form=pw_form,
        pref_form=pref_form,
        delete_form=delete_form,
        week_start_day=week_start_day,
        week_days=get_week_days(week_start_day),
        today=date.today(),
        notif_settings=notif_model.get_settings(current_user.id),
        user_sessions=session_model.get_user_sessions(current_user.id),
        current_session_token=session.get("session_token"),
        default_budget=weekly_model.get_weekly_budget(current_user.id),
    )


@bp.route("/settings/export/weekly.csv")
@login_required
def export_weekly_csv():
    """Download the weekly list as CSV."""
    import csv
    import io
    from flask import Response
    from app.models import weekly as weekly_model

    week_start = weekly_model.get_week_start(start_day=current_user.week_start_day)
    items = weekly_model.get_user_weekly_items(current_user.id, week_start)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["name", "quantity", "unit", "estimated_price", "category", "purchased", "barcode", "notes"])
    for item in items:
        writer.writerow([
            item.get("name"),
            item.get("quantity"),
            item.get("unit"),
            item.get("estimated_price"),
            item.get("category_name"),
            "yes" if item.get("is_purchased") else "no",
            item.get("barcode"),
            item.get("notes"),
        ])
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=shopmate-weekly.csv"},
    )


@bp.route("/settings/export/one-time.csv")
@login_required
def export_one_time_csv():
    """Download all one-time lists as CSV."""
    import csv
    import io
    from flask import Response
    from app.models import one_time as one_time_model

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["list", "name", "quantity", "unit", "estimated_price", "category", "purchased", "barcode"])
    for lst in one_time_model.get_user_lists(current_user.id):
        for item in one_time_model.get_list_items(lst["id"]):
            writer.writerow([
                lst.get("title"),
                item.get("name"),
                item.get("quantity"),
                item.get("unit"),
                item.get("estimated_price"),
                item.get("category_name"),
                "yes" if item.get("is_purchased") else "no",
                item.get("barcode"),
            ])
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=shopmate-one-time.csv"},
    )



@bp.route("/settings/sessions/<int:session_id>/delete", methods=["POST"])
@login_required
def delete_session(session_id):
    """Log out one device."""
    session_model.delete_session(current_user.id, session_id)
    flash(t("session_removed"), "success")
    return redirect(url_for("settings.index"))


@bp.route("/settings/sessions/delete-others", methods=["POST"])
@login_required
def delete_other_sessions():
    """Log out all other devices."""
    session_model.delete_other_sessions(current_user.id, session.get("session_token"))
    flash(t("other_sessions_removed"), "success")
    return redirect(url_for("settings.index"))
