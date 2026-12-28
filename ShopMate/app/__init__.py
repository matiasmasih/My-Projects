"""
ShopMate - Application Factory
"""
import os
from urllib.parse import urlparse

from flask import Flask, flash, redirect, render_template, request, session, url_for
from flask_login import current_user

from config.settings import config_by_name
from config.database import init_app as init_db
from app.extensions import login_manager, csrf, scheduler as bg_scheduler
from app.utils.urls import safe_next_url as _safe_next_url
from app.utils.translations import (
    SUPPORTED_LANGUAGES,
    current_language,
    get_text,
    normalize_language,
    translate_category,
    translate_error,
    translate_item,
    translate_title,
)


def create_app(config_name=None):
    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(config_by_name.get(config_name, config_by_name["default"]))

    if config_name == "production" and app.config["SECRET_KEY"] == "dev-fallback-key-change-me":
        app.logger.warning(
            "FLASK_SECRET_KEY is not set; using the development fallback key. "
            "Set a strong FLASK_SECRET_KEY in .env before deploying."
        )

    # Translation helpers for every template. They resolve the active
    # language themselves (session choice > user preference > English),
    # so templates simply call t('dashboard').
    app.jinja_env.globals["t"] = get_text
    app.jinja_env.globals["te"] = translate_error
    app.jinja_env.globals["translate_title"] = translate_title
    app.jinja_env.globals["translate_category"] = translate_category
    app.jinja_env.globals["translate_item"] = translate_item
    from app.utils.format import format_price
    app.jinja_env.globals["format_price"] = format_price

    @app.template_filter("qty")
    def qty_filter(value):
        """Format a quantity without trailing zeros (2.00 -> 2, 1.50 -> 1.5)."""
        try:
            number = float(value)
        except (TypeError, ValueError):
            return value
        return ("%f" % number).rstrip("0").rstrip(".") or "0"

    @app.context_processor
    def inject_language():
        lang = current_language()
        return {"lang": lang, "dir": "rtl" if lang == "fa" else "ltr"}

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    login_manager.init_app(app)
    csrf.init_app(app)
    init_db(app)

    from app.models.user import get_user_by_id

    @login_manager.user_loader
    def load_user(user_id):
        try:
            return get_user_by_id(int(user_id))
        except (TypeError, ValueError):
            return None


    @app.before_request
    def check_session_token():
        from flask import session as flask_session
        from flask_login import current_user, logout_user
        from app.models import session as session_model

        if current_user.is_authenticated:
            token = flask_session.get("session_token")
            if token and not session_model.is_session_valid(current_user.id, token):
                logout_user()
                flask_session.clear()
                flash(get_text("login_required"), "warning")
                return redirect(url_for("auth.login"))
            if token:
                session_model.touch_session(token)

    @login_manager.unauthorized_handler
    def unauthorized():
        flash(get_text("login_required"), "warning")
        return redirect(url_for("auth.login", next=request.path))

    from app.auth import bp as auth_bp
    from app.dashboard import bp as dashboard_bp
    from app.weekly import bp as weekly_bp
    from app.one_time import bp as one_time_bp
    from app.categories import bp as categories_bp
    from app.history import bp as history_bp
    from app.notifications import bp as notifications_bp
    from app.profile import bp as profile_bp
    from app.settings import bp as settings_bp
    from app.sharing import bp as sharing_bp
    from app.receipts import bp as receipts_bp

    for bp in [auth_bp, dashboard_bp, weekly_bp, one_time_bp, categories_bp,
               history_bp, notifications_bp, profile_bp, settings_bp, sharing_bp, receipts_bp]:
        app.register_blueprint(bp)

    @app.route("/")
    def index():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard.index"))
        return redirect(url_for("auth.login"))

    @app.route("/language/<code>")
    def set_language(code):
        """Switch UI language (works logged in and on the auth pages)."""
        if code in SUPPORTED_LANGUAGES:
            session["language"] = code
            if current_user.is_authenticated:
                from app.models import user as user_model
                try:
                    user_model.update_user_language(current_user.id, code)
                except Exception:
                    app.logger.exception("Could not save language preference")
        target = _safe_next_url(request.args.get("next"))
        if target is None and request.referrer:
            ref = urlparse(request.referrer)
            if ref.netloc == urlparse(request.host_url).netloc:
                target = _safe_next_url(ref.path)
        return redirect(target or url_for("index"))


    @app.route("/sw.js")
    def service_worker():
        return app.send_static_file("sw.js")

    @app.route("/health")
    def health():
        from config.database import query_one
        try:
            query_one("SELECT 1 AS ok")
            return {"status": "ok", "db": "ok"}, 200
        except Exception:
            app.logger.exception("Health check: database unavailable")
            return {"status": "error", "db": "unavailable"}, 500

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("error.html", code=404,
                               title_key="not_found_title",
                               text_key="not_found_text"), 404

    @app.errorhandler(413)
    def too_large(_error):
        flash(get_text("image_too_large"), "danger")
        if current_user.is_authenticated:
            return redirect(url_for("profile.index"))
        return redirect(url_for("auth.login"))

    @app.errorhandler(500)
    def server_error(_error):
        return render_template("error.html", code=500,
                               title_key="server_error_title",
                               text_key="server_error_text"), 500

    if app.config.get("SCHEDULER_ENABLED", True) and not app.config.get("TESTING"):
        _start_scheduler(app)

    return app


def _start_scheduler(app):
    """Start APScheduler once, avoiding duplicate instances."""
    from app.extensions import scheduler as bg_scheduler
    from app.scheduler.jobs import register_jobs

    try:
        register_jobs(bg_scheduler, app)
        if not bg_scheduler.running:
            bg_scheduler.start()
            print("✅✅✅ SCHEDULER IS RUNNING ✅✅✅")
    except Exception as e:
        print(f"❌ Scheduler failed: {e}")
