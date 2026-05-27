#!/usr/bin/env python3
"""
Production entrypoint for Job Platform
Compatible with Gunicorn + Celery
"""

from app import create_app, db, celery

# Explicitly load production config
app = create_app("production")

# Expose celery app for worker
celery_app = celery


@app.shell_context_processor
def make_shell_context():
    """Expose models and db in flask shell"""
    from app.models.user import User, SeekerProfile, EmployerProfile
    from app.models.job import Job, Application, ApplicationStatusHistory

    return {
        "db": db,
        "User": User,
        "SeekerProfile": SeekerProfile,
        "EmployerProfile": EmployerProfile,
        "Job": Job,
        "Application": Application,
        "ApplicationStatusHistory": ApplicationStatusHistory,
    }


# Only used for LOCAL development
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
