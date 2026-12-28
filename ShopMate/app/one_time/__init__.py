from flask import Blueprint
bp = Blueprint('one_time', __name__)
from app.one_time import routes
