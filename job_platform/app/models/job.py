from datetime import datetime
from ..extensions import db
from .application import ApplicationStatusHistory


class Job(db.Model):
    """Job posting model"""
    __tablename__ = 'jobs'
    
    id = db.Column(db.Integer, primary_key=True)
    employer_id = db.Column(db.Integer, db.ForeignKey('employer_profiles.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    requirements = db.Column(db.Text, nullable=False)
    location = db.Column(db.String(100), nullable=False)
    job_type = db.Column(db.String(50), nullable=False)  # Full-time, Part-time, Contract, Remote, etc.
    experience_level = db.Column(db.String(50))  # Entry, Mid, Senior, Lead, etc.
    salary_min = db.Column(db.Numeric(10, 2))
    salary_max = db.Column(db.Numeric(10, 2))
    skills_required = db.Column(db.Text)  # Comma-separated required skills
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_featured = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    expires_at = db.Column(db.DateTime)
    
    # Relationships
    applications = db.relationship('Application', backref='job', lazy='dynamic', cascade='all, delete-orphan')
    
    def get_skills_required_list(self):
        """Get required skills as a list"""
        if self.skills_required:
            return [skill.strip() for skill in self.skills_required.split(',')]
        return []
    
    def is_expired(self):
        """Check if job posting has expired"""
        if self.expires_at:
            return datetime.utcnow() > self.expires_at
        return False
    
    def get_applications_count(self):
        """Get number of applications for this job"""
        return self.applications.count()
    
    def __repr__(self):
        return f'<Job {self.title} at {self.employer.company_name}>'


class Application(db.Model):
    """Job application model"""
    __tablename__ = 'applications'
    
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('jobs.id'), nullable=False)
    applicant_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    resume_file = db.Column(db.String(200), nullable=False)  # Path to uploaded resume
    cover_letter = db.Column(db.Text)
    status = db.Column(db.String(50), default='pending', nullable=False)  # pending, reviewed, shortlisted, rejected, hired
    applied_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    status_history = db.relationship('ApplicationStatusHistory', backref='application', lazy='dynamic', cascade='all, delete-orphan')
    
    def update_status(self, new_status, notes=None):
        """Update application status and create history record"""
        old_status = self.status
        self.status = new_status
        
        # Create status history record
        status_history = ApplicationStatusHistory(
            application_id=self.id,
            old_status=old_status,
            new_status=new_status,
            notes=notes
        )
        db.session.add(status_history)
    
    def get_status_history(self):
        """Get status change history"""
        return self.status_history.order_by(ApplicationStatusHistory.changed_at.desc()).all()
    
    def __repr__(self):
        return f'<Application {self.applicant.get_full_name()} for {self.job.title}>'


