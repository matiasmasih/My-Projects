"""
ShopMate - Sharing Routes
Share weekly and one-time lists with family members.
"""
from flask import flash, redirect, render_template, request, url_for, abort
from flask_login import current_user, login_required

from app.sharing import bp
from app.models import sharing as sharing_model
from app.models import one_time as one_time_model
from app.models.user import get_user_by_email
from app.utils.translations import get_text as t


@bp.route("/shared")
@login_required
def index():
    """Lists shared with me."""
    shared_lists = sharing_model.get_shared_one_time_lists(current_user.id)
    shared_weekly = sharing_model.get_shared_weekly_owner_ids(current_user.id)
    return render_template(
        "sharing/index.html",
        shared_lists=shared_lists,
        shared_weekly=shared_weekly,
    )


def _find_family_user(email):
    """Find the user to share with. Returns user or None, flashes errors."""
    email = (email or "").strip().lower()
    if not email:
        flash(t("share_email_required"), "warning")
        return None
    if email == current_user.email.lower():
        flash(t("share_with_yourself"), "warning")
        return None
    user = get_user_by_email(email)
    if not user:
        flash(t("share_user_not_found"), "danger")
        return None
    return user


@bp.route("/one-time/<int:list_id>/share", methods=["POST"])
@login_required
def share_one_time(list_id):
    """Share my one-time list with a family member by email."""
    lst = one_time_model.get_list(list_id, current_user.id)
    if not lst:
        abort(404)
    user = _find_family_user(request.form.get("email"))
    if user:
        if sharing_model.share_list(current_user.id, user.id, "one_time", list_id):
            flash(t("share_success"), "success")
        else:
            flash(t("share_already"), "warning")
    return redirect(url_for("one_time.view_list", list_id=list_id))


@bp.route("/one-time/<int:list_id>/unshare/<int:user_id>", methods=["POST"])
@login_required
def unshare_one_time(list_id, user_id):
    """Stop sharing my one-time list with a user."""
    lst = one_time_model.get_list(list_id, current_user.id)
    if not lst:
        abort(404)
    sharing_model.unshare_list(current_user.id, user_id, "one_time", list_id)
    flash(t("share_removed"), "success")
    return redirect(url_for("one_time.view_list", list_id=list_id))


@bp.route("/weekly/share", methods=["POST"])
@login_required
def share_weekly():
    """Share my weekly list with a family member by email."""
    user = _find_family_user(request.form.get("email"))
    if user:
        if sharing_model.share_list(current_user.id, user.id, "weekly", None):
            flash(t("share_success"), "success")
        else:
            flash(t("share_already"), "warning")
    return redirect(url_for("weekly.index"))


@bp.route("/weekly/unshare/<int:user_id>", methods=["POST"])
@login_required
def unshare_weekly(user_id):
    """Stop sharing my weekly list with a user."""
    sharing_model.unshare_list(current_user.id, user_id, "weekly", None)
    flash(t("share_removed"), "success")
    return redirect(url_for("weekly.index"))
