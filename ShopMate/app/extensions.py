"""
ShopMate - Flask Extensions
Kept separate to avoid circular imports.
"""
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from apscheduler.schedulers.background import BackgroundScheduler

# Authentication
login_manager = LoginManager()
login_manager.login_view = "auth.login"
# The "please log in" flash is localized in the unauthorized handler
# registered in the app factory, so no static login_message here.

# CSRF protection
csrf = CSRFProtect()

# Background scheduler (started in app factory)
scheduler = BackgroundScheduler(timezone="Europe/Helsinki")

