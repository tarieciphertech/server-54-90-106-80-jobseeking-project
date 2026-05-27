from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_mail import Mail
from celery import Celery
from flask_wtf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# Core extensions
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()
mail = Mail()

# Celery instance (configured later in create_app)
celery = Celery(__name__)

# Security extensions
csrf = CSRFProtect()
limiter = Limiter(key_func=get_remote_address)

# ✅ Configure login view (optional but recommended)
login_manager.login_view = "auth.login"  # adjust if your login route differs


def init_app(app):
    """Initialize all Flask extensions with the app"""
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    mail.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)
    return app


# ✅ REQUIRED: Flask-Login user loader
from job_platform.app.models import User  # make sure this import path is correct

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
