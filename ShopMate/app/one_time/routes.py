"""
ShopMate - One-Time Shopping Routes
"""
from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.services.budget import list_total, budget_status, parse_budget
from app.one_time import bp
from app.one_time.forms import ListForm, ItemForm
from app.models import one_time as ot_model
from app.models import category as cat_model
from app.models import history as history_model
from app.models import sharing as sharing_model
from app.utils.translations import get_text as t


def _populate_categories(form):
    """Populate category choices for the current user with translated labels."""
    from app.utils.translations import translate_category
    cats = cat_model.get_user_categories(current_user.id)
    form.category_id.choices = [(0, t("no_category"))] + [
        (c["id"], translate_category(c["name"])) for c in cats
    ]
    form.unit.choices = [
        (u, t("unit_" + u)) for u in ("pcs", "kg", "g", "L", "ml", "pack", "box")
    ]


@bp.route("/one-time")
@login_required
def index():
    lists = ot_model.get_user_lists(current_user.id)
    active = [l for l in lists if l["status"] == "active"]
    completed = [l for l in lists if l["status"] != "active"]
    return render_template("one_time/index.html", active=active, completed=completed)


@bp.route("/one-time/add", methods=["GET", "POST"])
@login_required
def add_list():
    form = ListForm()
    if form.validate_on_submit():
        budget_value, budget_error = parse_budget(
            form.budget.data if hasattr(form, "budget") else None
        )
        if budget_error:
            flash("Invalid budget value.", "danger")
            return render_template("one_time/form_list.html", form=form)

        list_id = ot_model.create_list(current_user.id, form.title.data.strip())
        if budget_value is not None:
            ot_model.update_list_budget(list_id, current_user.id, budget_value)

        history_model.log_action(current_user.id, "created_list")
        flash("List created successfully.", "success")
        return redirect(url_for("one_time.index"))
    return render_template("one_time/form_list.html", form=form)

@bp.route("/one-time/<int:list_id>")
@login_required
def view_list(list_id):
    lst = sharing_model.can_access_one_time_list(list_id, current_user.id)
    if not lst:
        flash("List not found.", "danger")
        return redirect(url_for("one_time.index"))

    sort_by = request.args.get("sort", "date")
    items = ot_model.get_list_items(list_id)

    if sort_by == "name":
        items.sort(key=lambda x: (x["name"] or "").lower())
    elif sort_by == "price_asc":
        items.sort(key=lambda x: (x.get("estimated_price") or 0))
    elif sort_by == "price_desc":
        items.sort(key=lambda x: (x.get("estimated_price") or 0), reverse=True)
    elif sort_by == "category":
        items.sort(key=lambda x: (x["category_name"] or "").lower())
    elif sort_by == "date":
        items.sort(key=lambda x: x["id"], reverse=True)

    # Budget calculation
    total = list_total(items)
    status = budget_status(total, lst.get("budget"))

    form = ItemForm()
    _populate_categories(form)

    is_owner = lst["owner_id"] == current_user.id
    shares = (
        sharing_model.get_shares_for_list(current_user.id, "one_time", list_id)
        if is_owner else []
    )

    return render_template(
        "one_time/view.html",
        lst=lst,
        items=items,
        form=form,
        sort_by=sort_by,
        total=total,
        budget=status,
        is_owner=is_owner,
        shares=shares,
    )

@bp.route("/one-time/<int:list_id>/add", methods=["POST"])
@login_required
def add_item(list_id):
    lst = sharing_model.can_access_one_time_list(list_id, current_user.id)
    if not lst:
        flash(t("list_not_found"), "danger")
        return redirect(url_for("one_time.index"))
    if lst["status"] != "active":
        flash(t("list_already_completed"), "warning")
        return redirect(url_for("one_time.view_list", list_id=list_id))

    form = ItemForm()
    _populate_categories(form)

    if form.validate_on_submit():
        data = {
            "name": form.name.data.strip(),
            "quantity": float(form.quantity.data),
            "unit": form.unit.data,
            "category_id": form.category_id.data if form.category_id.data != 0 else None,
            "estimated_price": (
                float(form.estimated_price.data)
                if form.estimated_price.data is not None else None
            ),
            "barcode": form.barcode.data.strip() if form.barcode.data else None,
        }
        item_id = ot_model.create_item(list_id, data)
        history_model.log_action(current_user.id, "created", one_time_item_id=item_id)
        flash(t("item_added"), "success")
    else:
        flash(t("form_error"), "danger")

    return redirect(url_for("one_time.view_list", list_id=list_id))


@bp.route("/one-time/<int:list_id>/toggle/<int:item_id>", methods=["POST"])
@login_required
def toggle_item(list_id, item_id):
    lst = sharing_model.can_access_one_time_list(list_id, current_user.id)
    if not lst:
        return jsonify({"error": "not found"}), 404

    if lst["status"] != "active":
        return jsonify({"error": "list completed"}), 409
    new_status = ot_model.toggle_item(item_id, list_id)
    if new_status is None:
        return jsonify({"error": "not found"}), 404
    action_name = "purchased" if new_status else "unpurchased"
    history_model.log_action(current_user.id, action_name, one_time_item_id=item_id)
    return jsonify({"ok": True, "is_purchased": new_status})


@bp.route("/one-time/<int:list_id>/delete/<int:item_id>", methods=["POST"])
@login_required
def delete_item(list_id, item_id):
    lst = sharing_model.can_access_one_time_list(list_id, current_user.id)
    if not lst:
        flash(t("list_not_found"), "danger")
        return redirect(url_for("one_time.index"))
    if lst["status"] != "active":
        flash(t("list_already_completed"), "warning")
    else:
        ot_model.delete_item(item_id, list_id)
        flash(t("item_deleted"), "info")
    return redirect(url_for("one_time.view_list", list_id=list_id))


@bp.route("/one-time/<int:list_id>/complete", methods=["POST"])
@login_required
def complete_list(list_id):
    lst = ot_model.get_list(list_id, current_user.id)
    if not lst:
        flash(t("list_not_found"), "danger")
        return redirect(url_for("one_time.index"))
    if lst["status"] != "active":
        flash(t("list_already_completed"), "warning")
        return redirect(url_for("one_time.index"))
    ot_model.update_list_status(list_id, current_user.id, "completed")
    history_model.log_action(current_user.id, "completed_list")
    flash(t("list_completed"), "success")
    return redirect(url_for("one_time.index"))


@bp.route("/one-time/<int:list_id>/delete", methods=["POST"])
@login_required
def delete_list(list_id):
    if not ot_model.get_list(list_id, current_user.id):
        flash(t("list_not_found"), "danger")
        return redirect(url_for("one_time.index"))
    ot_model.delete_list(list_id, current_user.id)
    flash(t("list_deleted"), "info")
    return redirect(url_for("one_time.index"))

@bp.route("/one-time/<int:list_id>/budget", methods=["POST"])
@login_required
def update_budget(list_id):
    lst = ot_model.get_list(list_id, current_user.id)
    if not lst:
        flash("List not found.", "danger")
        return redirect(url_for("one_time.index"))

    raw = request.form.get("budget", "")
    value, error = parse_budget(raw)

    if error:
        flash("Invalid budget value.", "danger")
    else:
        ot_model.update_list_budget(list_id, current_user.id, value)
        if value is None:
            flash("Budget cleared.", "success")
        else:
            flash(f"Budget set to €{value}.", "success")

    return redirect(url_for("one_time.view_list", list_id=list_id))
