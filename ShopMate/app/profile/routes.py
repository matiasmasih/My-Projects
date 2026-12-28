"""
ShopMate - Profile Routes
"""
import os
import uuid
from datetime import date

from flask import render_template, flash, redirect, url_for, current_app
from flask_login import login_required, current_user
from PIL import Image, UnidentifiedImageError

from app.profile import bp
from app.profile.forms import ProfileForm
from app.models import user as user_model
from app.utils.translations import get_text as t


def allowed_file(filename):
    """Check if the uploaded file has an allowed extension."""
    return "." in filename and \
        filename.rsplit(".", 1)[1].lower() in current_app.config["ALLOWED_IMAGE_EXTENSIONS"]


def _clean(value):
    value = (value or "").strip()
    return value or None


@bp.route("/profile", methods=["GET", "POST"])
@login_required
def index():
    form = ProfileForm()

    if form.validate_on_submit():
        # 1. Date of birth must not be in the future
        if form.date_of_birth.data and form.date_of_birth.data > date.today():
            flash(t("dob_future"), "danger")
            return render_template("profile/index.html", form=form)

        # 2. Check if email is already used by another user
        new_email = form.email.data.lower().strip()
        if new_email != current_user.email:
            existing = user_model.get_user_by_email(new_email)
            if existing:
                flash(t("email_in_use"), "danger")
                return render_template("profile/index.html", form=form)

        # 3. Handle the image first so a bad upload changes nothing
        file = form.profile_image.data
        new_filename = None
        if file and file.filename:
            if not allowed_file(file.filename):
                flash(t("err_images_only"), "danger")
                return render_template("profile/index.html", form=form)
            ext = file.filename.rsplit(".", 1)[1].lower()
            if ext == "jpg":
                ext = "jpeg"
            new_filename = f"{uuid.uuid4().hex}.{ext}"
            upload_path = os.path.join(current_app.config["UPLOAD_FOLDER"], new_filename)
            try:
                img = Image.open(file)
                img.verify()
                file.seek(0)
                img = Image.open(file)
                img.thumbnail((300, 300))
                if ext == "jpeg" and img.mode not in ("RGB", "L"):
                    img = img.convert("RGB")
                img.save(upload_path)
            except (UnidentifiedImageError, OSError, ValueError):
                flash(t("image_invalid"), "danger")
                return render_template("profile/index.html", form=form)

        # 4. Update profile fields (including email) in one query
        data = {
            "full_name": form.full_name.data.strip(),
            "email": new_email,
            "phone": _clean(form.phone.data),
            "date_of_birth": form.date_of_birth.data,
            "country": _clean(form.country.data),
            "city": _clean(form.city.data),
            "address": _clean(form.address.data),
        }
        user_model.update_user_profile(current_user.id, data)

        # 5. Point the user at the new avatar and remove the old file
        if new_filename:
            old_filename = current_user.profile_image
            user_model.update_user_avatar(current_user.id, new_filename)
            if old_filename and old_filename != new_filename:
                old_path = os.path.join(
                    current_app.config["UPLOAD_FOLDER"], os.path.basename(old_filename)
                )
                try:
                    os.remove(old_path)
                except OSError:
                    pass

        flash(t("profile_updated"), "success")
        return redirect(url_for("profile.index"))

    # Pre-fill form on GET
    if not form.is_submitted():
        form.full_name.data = current_user.full_name
        form.email.data = current_user.email
        form.phone.data = current_user.phone
        form.date_of_birth.data = current_user.date_of_birth
        form.country.data = current_user.country
        form.city.data = current_user.city
        form.address.data = current_user.address

    return render_template("profile/index.html", form=form)
