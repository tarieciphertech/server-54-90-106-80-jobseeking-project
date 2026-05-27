from flask import Blueprint

bp = Blueprint('seeker', __name__)


from . import routes