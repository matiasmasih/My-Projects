"""
ShopMate - Receipt Routes
"""
import os
import secrets

from flask import current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename

from app.receipts import bp
from app.models import receipt as receipt_model
from app.utils.translations import get_text as t

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}


def _receipts_folder():
    folder = os.path.join(
        os.path.dirname(current_app.config["UPLOAD_FOLDER"]), "receipts"
    )
    os.makedirs(folder, exist_ok=True)
    return folder


@bp.route("/receipts", methods=["GET", "POST"])
@login_required
def index():
    if request.method == "POST":
        photo = request.files.get("photo")
        if not photo or not photo.filename:
            flash(t("receipt_no_photo"), "danger")
            return redirect(url_for("receipts.index"))
        ext = photo.filename.rsplit(".", 1)[-1].lower() if "." in photo.filename else ""
        if ext not in ALLOWED_EXTENSIONS:
            flash(t("receipt_bad_type"), "danger")
            return redirect(url_for("receipts.index"))
        filename = f"{current_user.id}_{secrets.token_hex(8)}_{secure_filename(photo.filename)}"
        photo.save(os.path.join(_receipts_folder(), filename))
        note = (request.form.get("note") or "").strip() or None
        receipt_model.create_receipt(current_user.id, filename, note)
        flash(t("receipt_saved"), "success")
        return redirect(url_for("receipts.index"))

    receipts = receipt_model.get_user_receipts(current_user.id)
    return render_template("receipts/index.html", receipts=receipts)


@bp.route("/receipts/<int:receipt_id>/delete", methods=["POST"])
@login_required
def delete(receipt_id):
    receipt = receipt_model.get_receipt(receipt_id, current_user.id)
    if receipt:
        path = os.path.join(_receipts_folder(), receipt["filename"])
        if os.path.exists(path):
            os.remove(path)
        receipt_model.delete_receipt(receipt_id, current_user.id)
        flash(t("receipt_deleted"), "success")
    return redirect(url_for("receipts.index"))
