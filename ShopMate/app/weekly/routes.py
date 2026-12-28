"""
ShopMate - Weekly Shopping Routes
"""
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.services.budget import list_total, budget_status, parse_budget

from app.weekly import bp
from app.weekly.forms import WeeklyItemForm
from app.models import weekly as weekly_model
from app.models import category as category_model
from app.models import history as history_model
from app.models import sharing as sharing_model
from app.models.user import get_user_by_id
from app.utils.translations import get_text as t


def _populate_categories(form):
    """Populate category choices with translated labels."""
    from app.utils.translations import translate_category
    cats = category_model.get_user_categories(current_user.id)
    form.category_id.choices = [(0, t("no_category"))] + [
        (c["id"], translate_category(c["name"])) for c in cats
    ]
    form.unit.choices = [
        (u, t("unit_" + u)) for u in ("pcs", "kg", "g", "L", "ml", "pack", "box")
    ]

@bp.route("/weekly")
@login_required
def index():
    week_start = weekly_model.get_week_start(start_day=current_user.week_start_day)
    sort_by = request.args.get("sort", "date")

    items = weekly_model.get_user_weekly_items(current_user.id, week_start)

    # Sorting
    if sort_by == "name":
        items.sort(key=lambda x: (x["name"] or "").lower())
    elif sort_by == "price_asc":
        items.sort(key=lambda x: x["estimated_price"] or 0)
    elif sort_by == "price_desc":
        items.sort(key=lambda x: x["estimated_price"] or 0, reverse=True)
    elif sort_by == "category":
        items.sort(key=lambda x: (x["category_name"] or "").lower())
    elif sort_by == "date":
        items.sort(key=lambda x: x["id"], reverse=True)

    # Summary
    total = len(items)
    purchased = sum(1 for i in items if i["is_purchased"])
    remaining = total - purchased

    # Budget calculation
    budget_raw = weekly_model.get_weekly_budget(current_user.id)
    money_total = list_total(items)
    budget_status_data = budget_status(money_total, budget_raw)

    return render_template(
        "weekly/index.html",
        items=items,
        week_start=week_start,
        total=total,
        purchased=purchased,
        remaining=remaining,
        sort_by=sort_by,
        budget=budget_status_data,
        shares=sharing_model.get_shares_for_list(current_user.id, "weekly", None),
        suggestions=weekly_model.get_smart_suggestions(current_user.id, week_start),
        is_owner=True,
        owner_id=current_user.id,
    )


@bp.route("/weekly/shared/<int:owner_id>")
@login_required
def shared_index(owner_id):
    """View a weekly list shared with me."""
    if not sharing_model.can_access_weekly(owner_id, current_user.id):
        flash(t("list_not_found"), "danger")
        return redirect(url_for("sharing.index"))
    owner = get_user_by_id(owner_id)
    week_start = weekly_model.get_week_start(
        start_day=owner.week_start_day if owner else current_user.week_start_day
    )
    items = weekly_model.get_user_weekly_items(owner_id, week_start)
    total = len(items)
    purchased = sum(1 for i in items if i["is_purchased"])
    budget_raw = weekly_model.get_weekly_budget(owner_id)
    budget_status_data = budget_status(list_total(items), budget_raw)
    return render_template(
        "weekly/index.html",
        items=items,
        week_start=week_start,
        total=total,
        purchased=purchased,
        remaining=total - purchased,
        sort_by="date",
        budget=budget_status_data,
        shares=[],
        suggestions=[],
        is_owner=False,
        owner_id=owner_id,
    )


@bp.route("/weekly/budget", methods=["POST"])
@login_required
def update_budget():
    raw = request.form.get("budget", "")
    value, error = parse_budget(raw)

    if error:
        flash("Invalid budget value.", "danger")
    else:
        weekly_model.set_weekly_budget(current_user.id, value)
        if value is None:
            flash("Weekly budget cleared.", "success")
        else:
            flash(f"Weekly budget set to €{value}.", "success")

    return redirect(url_for("weekly.index"))

@bp.route("/weekly/add", methods=["GET", "POST"])
@login_required
def add():
    form = WeeklyItemForm()
    _populate_categories(form)

    if form.validate_on_submit():
        data = {
            "name": form.name.data.strip(),
            "quantity": float(form.quantity.data),
            "unit": form.unit.data,
            "estimated_price": (
                float(form.estimated_price.data)
                if form.estimated_price.data is not None else None
            ),
            "category_id": (
                form.category_id.data if form.category_id.data != 0 else None
            ),
            "notes": form.notes.data.strip() if form.notes.data else None,
            "barcode": form.barcode.data.strip() if form.barcode.data else None,
        }
        item_id = weekly_model.create_weekly_item(current_user.id, data)

        # Log the action
        history_model.log_action(current_user.id, "created", weekly_item_id=item_id)

        flash(t("item_added_weekly"), "success")
        return redirect(url_for("weekly.index"))

    # Budget info for the form
    week_start = weekly_model.get_week_start(start_day=current_user.week_start_day)
    items = weekly_model.get_user_weekly_items(current_user.id, week_start)
    budget_raw = weekly_model.get_weekly_budget(current_user.id)
    money_total = list_total(items)
    budget_status_data = budget_status(money_total, budget_raw)

    return render_template("weekly/form.html", form=form, mode="add", budget=budget_status_data)

@bp.route("/weekly/<int:item_id>/edit", methods=["GET", "POST"])
@login_required
def edit(item_id):
    item = weekly_model.get_weekly_item(item_id, current_user.id)
    if not item:
        flash(t("item_not_found"), "danger")
        return redirect(url_for("weekly.index"))

    form = WeeklyItemForm()
    _populate_categories(form)

    if form.validate_on_submit():
        data = {
            "name": form.name.data.strip(),
            "quantity": float(form.quantity.data),
            "unit": form.unit.data,
            "estimated_price": (
                float(form.estimated_price.data)
                if form.estimated_price.data is not None else None
            ),
            "category_id": (
                form.category_id.data if form.category_id.data != 0 else None
            ),
            "notes": form.notes.data.strip() if form.notes.data else None,
            "barcode": form.barcode.data.strip() if form.barcode.data else None,
        }
        weekly_model.update_weekly_item(item_id, current_user.id, data)
        flash(t("item_updated"), "success")
        return redirect(url_for("weekly.index"))

    if request.method == "GET":
        form.name.data = item["name"]
        form.quantity.data = item["quantity"]
        form.unit.data = item["unit"]
        form.estimated_price.data = item["estimated_price"]
        form.category_id.data = item["category_id"] or 0
        form.notes.data = item["notes"]
        form.barcode.data = item.get("barcode")

    # Budget info for the form
    week_start = weekly_model.get_week_start(start_day=current_user.week_start_day)
    items = weekly_model.get_user_weekly_items(current_user.id, week_start)
    budget_raw = weekly_model.get_weekly_budget(current_user.id)
    money_total = list_total(items)
    budget_status_data = budget_status(money_total, budget_raw)

    return render_template("weekly/form.html", form=form, mode="edit", item=item, budget=budget_status_data)

@bp.route("/weekly/<int:item_id>/delete", methods=["POST"])
@login_required
def delete(item_id):
    if not weekly_model.get_weekly_item(item_id, current_user.id):
        flash(t("item_not_found"), "danger")
        return redirect(url_for("weekly.index"))
    weekly_model.soft_delete_weekly_item(item_id, current_user.id)
    flash(t("item_deleted"), "info")
    return redirect(url_for("weekly.index"))


@bp.route("/weekly/<int:item_id>/toggle", methods=["POST"])
@login_required
def toggle(item_id):
    """Toggle purchased status for current week."""
    owner_id = request.form.get("owner_id", type=int) or current_user.id
    if not sharing_model.can_access_weekly(owner_id, current_user.id):
        return {"error": "not found"}, 404
    item = weekly_model.get_weekly_item(item_id, owner_id)
    if not item:
        return {"error": "not found"}, 404

    owner = get_user_by_id(owner_id)
    week_start = weekly_model.get_week_start(
        start_day=owner.week_start_day if owner else current_user.week_start_day
    )
    new_status = request.form.get("is_purchased", "false").lower() == "true"
    weekly_model.set_purchase_status(item_id, week_start, new_status)

    # Log the action
    action_name = "purchased" if new_status else "unpurchased"
    history_model.log_action(current_user.id, action_name, weekly_item_id=item_id)

    return {"ok": True, "is_purchased": new_status}


@bp.route("/weekly/barcode/lookup", methods=["POST"])
@login_required
def barcode_lookup():
    """Look up a barcode in the user's own items first."""
    code = (request.form.get("barcode") or "").strip()
    if not code:
        return {"found": False}, 400
    item = weekly_model.find_weekly_item_by_barcode(current_user.id, code)
    if not item:
        return {"found": False}
    return {
        "found": True,
        "name": item["name"],
        "quantity": float(item["quantity"]) if item["quantity"] is not None else 1,
        "unit": item["unit"],
        "estimated_price": (
            float(item["estimated_price"])
            if item["estimated_price"] is not None else None
        ),
        "category_id": item["category_id"] or 0,
        "notes": item["notes"],
        "barcode": item["barcode"],
    }



@bp.route("/weekly/suggestion/add", methods=["POST"])
@login_required
def add_suggestion():
    """Add a smart suggestion to the weekly list."""
    name = (request.form.get("name") or "").strip()
    if name:
        def _float(value):
            try:
                return float(value) if value not in (None, "") else None
            except ValueError:
                return None

        def _int(value):
            try:
                return int(value) if value not in (None, "") else None
            except ValueError:
                return None

        data = {
            "name": name,
            "quantity": _float(request.form.get("quantity")) or 1,
            "unit": request.form.get("unit") or current_user.default_unit,
            "estimated_price": _float(request.form.get("estimated_price")),
            "category_id": _int(request.form.get("category_id")),
            "notes": None,
            "barcode": request.form.get("barcode") or None,
        }
        item_id = weekly_model.create_weekly_item(current_user.id, data)
        history_model.log_action(current_user.id, "created", weekly_item_id=item_id)
        flash(t("item_added_weekly"), "success")
    return redirect(url_for("weekly.index"))
