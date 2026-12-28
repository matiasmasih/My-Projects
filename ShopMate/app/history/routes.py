"""
ShopMate - History Routes
"""
from flask import render_template, redirect, url_for, flash
from flask_login import login_required, current_user

from app.history import bp
from app.models import history as history_model
from app.utils.translations import get_text as t


@bp.route("/history")
@login_required
def index():
    history_items = history_model.get_user_history(current_user.id, limit=100)
    return render_template("history/index.html", history=history_items)


@bp.route("/history/delete/<int:history_id>", methods=["POST"])
@login_required
def delete(history_id):
    history_model.delete_history_item(history_id, current_user.id)
    flash(t("history_deleted"), "info")
    return redirect(url_for("history.index"))
