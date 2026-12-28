"""
ShopMate - Auth Routes
Register, login, logout, change password.
"""
from flask import render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

from app.auth import bp
from app.auth.forms import RegisterForm, LoginForm, ChangePasswordForm
from app.models import user as user_model
from app.models import session as session_model
from app.utils.translations import current_language, get_text as t


@bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    form = RegisterForm()
    if form.validate_on_submit():
        if user_model.get_user_by_email(form.email.data.lower().strip()):
            flash(t("email_already_registered"), "danger")
            return render_template("auth/register.html", form=form)

        pw_hash = generate_password_hash(form.password.data)
        try:
            user_model.create_user(
                full_name=form.full_name.data.strip(),
                email=form.email.data.lower().strip(),
                password_hash=pw_hash,
                language=current_language(),
            )
        except Exception:
            # Unique-email race: someone registered the same email first.
            flash(t("email_already_registered"), "danger")
            return render_template("auth/register.html", form=form)
        flash(t("account_created"), "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html", form=form)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    form = LoginForm()
    if form.validate_on_submit():
        user = user_model.get_user_by_email(form.email.data.lower().strip())
        if user and check_password_hash(user.password_hash, form.password.data):
            lang = session.get("language") or user.language or "en"
            session.clear()
            session["language"] = lang
            login_user(user, remember=form.remember.data)
            session["session_token"] = session_model.create_session(
                user.id, request.headers.get("User-Agent", ""), request.remote_addr
            )
            from app.utils.urls import safe_next_url
            next_page = safe_next_url(request.args.get("next"))
            if next_page:
                return redirect(next_page)
            return redirect(url_for("dashboard.index"))
        flash(t("invalid_credentials"), "danger")

    return render_template("auth/login.html", form=form)


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    lang = session.get("language")
    logout_user()
    session.clear()
    if lang:
        session["language"] = lang
    flash(t("logged_out"), "info")
    return redirect(url_for("auth.login"))


@bp.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if not check_password_hash(current_user.password_hash, form.current_password.data):
            flash(t("current_password_incorrect"), "danger")
            return render_template("auth/change_password.html", form=form)

        new_hash = generate_password_hash(form.new_password.data)
        user_model.update_user_password(current_user.id, new_hash)
        flash(t("password_updated"), "success")
        return redirect(url_for("dashboard.index"))

    return render_template("auth/change_password.html", form=form)

