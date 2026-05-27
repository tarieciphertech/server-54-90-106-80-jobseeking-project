from datetime import datetime
from ..extensions import db


class ExternalJob(db.Model):
    """Stores job postings scraped from external sources"""
    __tablename__ = 'external_jobs'

    id = db.Column(db.Integer, primary_key=True)
    source = db.Column(db.String(80), nullable=False)
    external_id = db.Column(db.String(200), nullable=True, index=True)
    title = db.Column(db.String(300), nullable=False)
    company = db.Column(db.String(200))
    location = db.Column(db.String(200))
    description = db.Column(db.Text)
    url = db.Column(db.String(1000), nullable=False, unique=True)
    posted_at = db.Column(db.DateTime)
    latitude = db.Column(db.Float, nullable=True, index=True)
    longitude = db.Column(db.Float, nullable=True, index=True)
    scraped_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    raw = db.Column(db.Text)  # store raw snippet or JSON for debugging
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    def __repr__(self):
        return f'<ExternalJob {self.title} @ {self.company} ({self.source})>'
