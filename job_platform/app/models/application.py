from datetime import datetime
from ..extensions import db


class ApplicationStatusHistory(db.Model):
    """Track application status changes"""
    __tablename__ = 'application_status_history'
    
    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey('applications.id'), nullable=False)
    old_status = db.Column(db.String(50), nullable=False)
    new_status = db.Column(db.String(50), nullable=False)
    notes = db.Column(db.Text)
    changed_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    changed_by = db.Column(db.Integer)  # ID of user who made the change (admin/employer)
    
    def __repr__(self):
        return f'<StatusChange {self.old_status} -> {self.new_status} at {self.changed_at}>'