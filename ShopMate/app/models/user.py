"""
ShopMate - User Model
Data access for the users table.
"""
from flask_login import UserMixin
from config.database import query_one, execute


class User(UserMixin):
    """User object compatible with Flask-Login."""

    def __init__(self, row):
        self.id = row["id"]
        self.full_name = row["full_name"]
        self.email = row["email"]
        self.password_hash = row["password_hash"]
        self.phone = row.get("phone")
        self.date_of_birth = row.get("date_of_birth")
        self.country = row.get("country")
        self.city = row.get("city")
        self.address = row.get("address")
        self.profile_image = row.get("profile_image")
        self.created_at = row.get("created_at")
        self.language = row.get("language", "en")  # <-- Added
        self.theme = row.get("theme", "auto")  # ← ADD THIS LINE
        self.currency = row.get("currency", "EUR")
        self.default_unit = row.get("default_unit", "pcs")
        self.week_start_day = row.get("week_start_day", "sunday")
        self.font_size = row.get("font_size", "medium")

    def get_id(self):
        return str(self.id)


def get_user_by_id(user_id):
    """Fetch a user by ID. Returns a User or None."""
    row = query_one(
        "SELECT id, full_name, email, password_hash, phone, date_of_birth, "
        "country, city, address, profile_image, language, theme, currency, default_unit, week_start_day, font_size, created_at "
        "FROM users WHERE id = ?",
        (user_id,),
    )

    return User(row) if row else None


def get_user_by_email(email):
    """Fetch a user by email. Returns a User or None."""
    row = query_one(
        "SELECT id, full_name, email, password_hash, phone, date_of_birth, "
        "country, city, address, profile_image, language, theme, created_at "
        "FROM users WHERE email = ?",
        (email,),
    )
    return User(row) if row else None


def create_user(full_name, email, password_hash, language="en"):
    """Create a new user and return their ID."""
    return execute(
        "INSERT INTO users (full_name, email, password_hash, language) "
        "VALUES (?, ?, ?, ?)",
        (full_name, email, password_hash, language),
    )


def update_user_profile(user_id, data):
    """Update editable profile fields."""
    execute(
        "UPDATE users SET full_name=?, email=?, phone=?, date_of_birth=?, "
        "country=?, city=?, address=? WHERE id=?",
        (
            data["full_name"],
            data["email"],
            data.get("phone"),
            data.get("date_of_birth"),
            data.get("country"),
            data.get("city"),
            data.get("address"),
            user_id,
        ),
    )
    return True


def update_user_password(user_id, password_hash):
    """Update a user's password hash."""
    execute(
        "UPDATE users SET password_hash=? WHERE id=?",
        (password_hash, user_id),
    )


def update_user_avatar(user_id, filename):
    """Set profile image filename."""
    execute(
        "UPDATE users SET profile_image=? WHERE id=?",
        (filename, user_id),
    )


def update_user_language(user_id, language):
    """Update user's preferred language."""
    execute(
        "UPDATE users SET language=? WHERE id=?",
        (language, user_id),
    )
    return True

def delete_user_account(user_id):
    """Delete a user account. Cascade will remove all related data."""
    execute(
        "DELETE FROM users WHERE id = ?",
        (user_id,)
    )
    return True

def update_user_theme(user_id, theme):
    """Update user's preferred theme (light/dark/auto)."""
    execute(
        "UPDATE users SET theme=? WHERE id=?",
        (theme, user_id),
    )
    return True

def update_user_currency(user_id, currency):
    """Update user's preferred currency."""
    execute(
        "UPDATE users SET currency=? WHERE id=?",
        (currency, user_id),
    )
    return True

def update_user_default_unit(user_id, unit):
    """Update user's preferred default unit."""
    execute(
        "UPDATE users SET default_unit=? WHERE id=?",
        (unit, user_id),
    )
    return True

def update_user_week_start_day(user_id, week_start_day):
    """Update user's preferred first day of the week (monday/sunday)."""
    execute(
        "UPDATE users SET week_start_day=? WHERE id=?",
        (week_start_day, user_id),
    )
    return True


def update_user_font_size(user_id, font_size):
    """Update the user's font size (small, medium, large)."""
    if font_size not in ("small", "medium", "large"):
        font_size = "medium"
    execute(
        "UPDATE users SET font_size=? WHERE id=?",
        (font_size, user_id),
    )
    return True
