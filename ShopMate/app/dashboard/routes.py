"""
ShopMate - Dashboard Routes
"""
from flask import render_template
from flask_login import login_required, current_user

from app.dashboard import bp
from app.models.dashboard import (
    get_dashboard_stats,
    get_weekly_trend,
    get_category_spending,
)


@bp.route("/dashboard")
@login_required
def index():
    stats = get_dashboard_stats(current_user.id, current_user.week_start_day)
    trend = get_weekly_trend(current_user.id, weeks=8)
    category_spending = get_category_spending(current_user.id, limit=6)

    return render_template(
        "dashboard/index.html",
        stats=stats,
        trend=trend,
        category_spending=category_spending,
    )
