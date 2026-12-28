"""
ShopMate - Dashboard Model
Data access for dashboard statistics.
"""
from config.database import query_one, query_all
from app.models.weekly import get_week_start


def get_dashboard_stats(user_id, week_start_day="sunday"):
    """Get real statistics for the dashboard."""
    week_start = get_week_start(start_day=week_start_day)

    # 1. Weekly Items Stats
    weekly_stats = query_one(
        "SELECT "
        "COUNT(wi.id) AS total, "
        "COALESCE(SUM(CASE WHEN ws.is_purchased = TRUE THEN 1 ELSE 0 END), 0) AS purchased "
        "FROM weekly_items wi "
        "LEFT JOIN weekly_item_status ws "
        "  ON ws.weekly_item_id = wi.id AND ws.week_start_date = ? "
        "WHERE wi.user_id = ? AND wi.deleted_at IS NULL",
        (week_start, user_id)
    )

    total = int(weekly_stats["total"]) if weekly_stats and weekly_stats["total"] is not None else 0
    purchased = int(weekly_stats["purchased"]) if weekly_stats and weekly_stats["purchased"] is not None else 0
    remaining = total - purchased
    progress = int((purchased / total * 100)) if total > 0 else 0

    # 2. Active One-Time Lists
    active_lists = query_one(
        "SELECT COUNT(id) AS active_count "
        "FROM one_time_lists "
        "WHERE user_id = ? AND status = 'active' AND deleted_at IS NULL",
        (user_id,)
    )
    active_count = int(active_lists["active_count"]) if active_lists and active_lists["active_count"] is not None else 0

    # 3. Top Categories (for weekly items)
    top_categories = query_all(
        "SELECT c.name, c.icon, COUNT(wi.id) AS item_count "
        "FROM weekly_items wi "
        "JOIN categories c ON wi.category_id = c.id "
        "WHERE wi.user_id = ? AND wi.deleted_at IS NULL AND c.deleted_at IS NULL "
        "GROUP BY c.id, c.name, c.icon "
        "ORDER BY item_count DESC LIMIT 3",
        (user_id,)
    )

    # 4. Recent Weekly Items (to show on dashboard)
    recent_weekly_items = query_all(
        "SELECT wi.name, wi.quantity, wi.unit, "
        "COALESCE(ws.is_purchased, FALSE) AS is_purchased "
        "FROM weekly_items wi "
        "LEFT JOIN weekly_item_status ws "
        "  ON ws.weekly_item_id = wi.id AND ws.week_start_date = ? "
        "WHERE wi.user_id = ? AND wi.deleted_at IS NULL "
        "ORDER BY wi.created_at DESC LIMIT 4",
        (week_start, user_id)
    )

    # 5. Recent Activity (Last 5)
    recent_activity = query_all(
        "SELECT sh.action, sh.created_at, "
        "wi.name AS weekly_name, oti.name AS onetime_name "
        "FROM shopping_history sh "
        "LEFT JOIN weekly_items wi ON sh.weekly_item_id = wi.id "
        "LEFT JOIN one_time_items oti ON sh.one_time_item_id = oti.id "
        "WHERE sh.user_id = ? "
        "ORDER BY sh.created_at DESC LIMIT 5",
        (user_id,)
    )

    return {
        "total": total,
        "purchased": purchased,
        "remaining": remaining,
        "progress": progress,
        "active_lists": active_count,
        "top_categories": top_categories,
        "recent_weekly_items": recent_weekly_items,
        "recent_activity": recent_activity,
        "week_start": week_start,
    }

def get_weekly_trend(user_id, weeks=8):
    """Get purchased item count per week for the last N weeks."""
    from datetime import date, timedelta
    from app.models.weekly import get_week_start

    # Get user's week start day
    from config.database import query_one
    user_row = query_one("SELECT week_start_day FROM users WHERE id = ?", (user_id,))
    start_day = (user_row or {}).get("week_start_day", "sunday") or "sunday"

    # Build list of week start dates (newest first)
    today = date.today()
    current_week = get_week_start(today, start_day)
    week_dates = [current_week - timedelta(days=7 * i) for i in range(weeks)]

    # Query purchased count per week
    placeholders = ",".join(["?"] * len(week_dates))
    sql = (
        "SELECT ws.week_start_date, COUNT(*) as purchased_count "
        "FROM weekly_item_status ws "
        "JOIN weekly_items wi ON wi.id = ws.weekly_item_id "
        "WHERE wi.user_id = ? AND ws.is_purchased = TRUE "
        "  AND ws.week_start_date IN (" + placeholders + ") "
        "GROUP BY ws.week_start_date"
    )
    rows = query_all(sql, tuple([user_id] + [d.isoformat() for d in week_dates]))
    by_date = {str(r["week_start_date"]): r["purchased_count"] for r in rows}

    # Build ordered result (oldest first for chart)
    result = []
    for d in reversed(week_dates):
        result.append({
            "week": d.isoformat(),
            "count": by_date.get(d.isoformat(), 0),
        })
    return result


def get_category_spending(user_id, limit=6):
    """Get total spending per category for weekly + one-time items."""
    sql = (
        "SELECT COALESCE(c.name, '—') AS category, "
        "       COALESCE(c.icon, '📁') AS icon, "
        "       SUM(wi.quantity * wi.estimated_price) AS total "
        "FROM weekly_items wi "
        "LEFT JOIN categories c ON c.id = wi.category_id AND c.deleted_at IS NULL "
        "WHERE wi.user_id = ? AND wi.deleted_at IS NULL "
        "  AND wi.estimated_price IS NOT NULL AND wi.estimated_price > 0 "
        "GROUP BY c.id, c.name, c.icon "
        "ORDER BY total DESC "
        "LIMIT ?"
    )
    return query_all(sql, (user_id, limit))
