import logging
from .extensions import celery, mail
from flask_mail import Message

logger = logging.getLogger(__name__)


@celery.task(name='app.tasks.run_scrapers')
def run_scrapers():
    """Celery task to run default scrapers."""
    try:
        from .services.scrapers import run_default_feeds
        return run_default_feeds()
    except Exception as e:
        logger.error("Error running scrapers task: %s", e)
        return 0


@celery.task(name='app.tasks.send_email_async')
def send_email_async(subject, sender, recipients, text_body, html_body):
    """Send email asynchronously via Celery."""
    msg = Message(subject, sender=sender, recipients=recipients)
    msg.body = text_body
    msg.html = html_body

    try:
        mail.send(msg)
        logger.info("Email sent successfully to %s", recipients)
        return True
    except Exception as e:
        logger.error("Failed to send email to %s: %s", recipients, e)
        return False


@celery.task(name='app.tasks.process_resume_upload')
def process_resume_upload(file_path, user_id):
    """Process uploaded resume file."""
    try:
        logger.info("Resume uploaded for user %s: %s", user_id, file_path)
        # Add resume processing logic here
        return True
    except Exception as e:
        logger.error("Failed to process resume for user %s: %s", user_id, e)
        return False


@celery.task(name='app.tasks.notify_job_application')
def notify_job_application(application_id):
    """Send notification when a job application is submitted."""
    try:
        logger.info("Job application notification sent for application %s", application_id)
        return True
    except Exception as e:
        logger.error("Failed to send job application notification for %s: %s", application_id, e)
        return False
