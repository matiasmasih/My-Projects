"""
ShopMate - Categories Routes
"""
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from app.categories import bp
from app.categories.forms import CategoryForm
from app.models import category as category_model
from app.utils.translations import get_text as t


@bp.route("/categories")
@login_required
def index():
    cats = category_model.get_user_categories(current_user.id)
    return render_template("categories/index.html", categories=cats)


@bp.route("/categories/add", methods=["GET", "POST"])
@login_required
def add():
    form = CategoryForm()
    if form.validate_on_submit():
        name = form.name.data.strip()
        icon = form.icon.data.strip() if form.icon.data else None
        existing = category_model.get_category_by_name(current_user.id, name)
        if existing and existing["deleted_at"] is None:
            flash(t("category_exists"), "danger")
        elif existing:
            # Same name was soft-deleted before: revive it instead of
            # hitting the UNIQUE(user_id, name) constraint.
            category_model.restore_category(existing["id"], current_user.id, icon)
            flash(t("category_created"), "success")
            return redirect(url_for("categories.index"))
        else:
            category_model.create_category(current_user.id, name, icon)
            flash(t("category_created"), "success")
            return redirect(url_for("categories.index"))
    return render_template("categories/form.html", form=form, mode="add")


@bp.route("/categories/<int:cat_id>/edit", methods=["GET", "POST"])
@login_required
def edit(cat_id):
    cat = category_model.get_category(cat_id, current_user.id)
    if not cat:
        flash(t("category_not_found"), "danger")
        return redirect(url_for("categories.index"))

    form = CategoryForm()
    if form.validate_on_submit():
        name = form.name.data.strip()
        clash = category_model.get_category_by_name(current_user.id, name)
        if clash and clash["id"] != cat_id and clash["deleted_at"] is None:
            flash(t("category_exists"), "danger")
            return render_template("categories/form.html", form=form, mode="edit", cat=cat)
        if clash and clash["id"] != cat_id:
            # Renaming onto a soft-deleted category would break the
            # UNIQUE(user_id, name) constraint.
            flash(t("category_exists"), "danger")
            return render_template("categories/form.html", form=form, mode="edit", cat=cat)
        category_model.update_category(
            cat_id,
            current_user.id,
            name,
            form.icon.data.strip() if form.icon.data else None,
        )
        flash(t("category_updated"), "success")
        return redirect(url_for("categories.index"))

    if request.method == "GET":
        form.name.data = cat["name"]
        form.icon.data = cat["icon"]

    return render_template("categories/form.html", form=form, mode="edit", cat=cat)


@bp.route("/categories/<int:cat_id>/delete", methods=["POST"])
@login_required
def delete(cat_id):
    if not category_model.get_category(cat_id, current_user.id):
        flash(t("category_not_found"), "danger")
        return redirect(url_for("categories.index"))
    category_model.soft_delete_category(cat_id, current_user.id)
    flash(t("category_deleted"), "info")
    return redirect(url_for("categories.index"))
