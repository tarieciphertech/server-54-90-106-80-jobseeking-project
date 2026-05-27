from flask import Flask
import os
from .config import config
from .extensions import db, login_manager, migrate, mail, celery, init_app
from flask_talisman import Talisman


def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize extensions
    init_app(app)

    # Configure Celery safely
    celery.conf.update(
        broker_url=app.config['CELERY_BROKER_URL'],
        result_backend=app.config['CELERY_RESULT_BACKEND'],
        task_acks_late=True,
        worker_max_tasks_per_child=100,
        broker_connection_retry_on_startup=True,
    )

    # Beat schedule
    celery.conf.beat_schedule = app.config.get('CELERY_BEAT_SCHEDULE', {})
    celery.conf.timezone = "UTC"

    # Security headers
    csp = {
        'default-src': ["'self'"],
        'script-src': ["'self'", 'https://cdn.jsdelivr.net', 'https://cdnjs.cloudflare.com'],
        'style-src': ["'self'", 'https://fonts.googleapis.com', 'https://cdn.jsdelivr.net', "'unsafe-inline'"],
        'font-src': ["'self'", 'https://fonts.gstatic.com']
    }

    if not app.config.get('TESTING', False):
        Talisman(
            app,
            content_security_policy=csp,
            force_https=False
            #force_https=app.config['ENV'] == 'production'
        )

    # Register blueprints
    from .blueprints.main import bp as main_bp
    from .blueprints.auth import bp as auth_bp
    from .blueprints.jobs import bp as jobs_bp
    from .blueprints.employer import bp as employer_bp
    from .blueprints.seeker import bp as seeker_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(jobs_bp, url_prefix='/jobs')
    app.register_blueprint(employer_bp, url_prefix='/employer')
    app.register_blueprint(seeker_bp, url_prefix='/seeker')

    # Import models for migration discovery
    from .models import User, SeekerProfile, EmployerProfile, Job, Application, ApplicationStatusHistory, ExternalJob

    # Ensure upload folder exists
    upload_folder = os.path.join(app.root_path, app.config['UPLOAD_FOLDER'])
    os.makedirs(upload_folder, exist_ok=True)

    # CLI
    from .cli import init_cli
    init_cli(app)

    try:
        from .payments import init_stripe
        init_stripe(app)
    except Exception:
        pass

    return app
