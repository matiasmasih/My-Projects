from flask import Blueprint
bp = Blueprint('weekly', __name__)
from app.weekly import routes
