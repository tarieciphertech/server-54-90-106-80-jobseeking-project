from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from ..extensions import db


class User(UserMixin, db.Model):
    """Base User model"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(20))
    date_of_birth = db.Column(db.Date)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_employer = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    seeker_profile = db.relationship('SeekerProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    employer_profile = db.relationship('EmployerProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    applications = db.relationship('Application', backref='applicant', lazy='dynamic')
    
    def set_password(self, password):
        """Set password hash"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        return check_password_hash(self.password_hash, password)
    
    def get_full_name(self):
        """Get full name of user"""
        return f"{self.first_name} {self.last_name}"
    
    def is_employer_account(self):
        """Check if user has employer account"""
        return self.is_employer and self.employer_profile is not None
    
    def is_seeker_account(self):
        """Check if user has seeker account"""
        return not self.is_employer and self.seeker_profile is not None
    
    def __repr__(self):
        return f'<User {self.email}>'


class SeekerProfile(db.Model):
    """Job seeker profile"""
    __tablename__ = 'seeker_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    current_position = db.Column(db.String(100))
    current_company = db.Column(db.String(100))
    experience_level = db.Column(db.String(50))  # Entry, Mid, Senior, Lead, etc.
    resume_file = db.Column(db.String(200))  # Path to uploaded resume
    summary = db.Column(db.Text)
    skills = db.Column(db.Text)  # Comma-separated skills
    education = db.Column(db.Text)  # JSON or text format for education history
    work_experience = db.Column(db.Text)  # JSON or text format for work history
    portfolio_url = db.Column(db.String(200))
    linkedin_url = db.Column(db.String(200))
    github_url = db.Column(db.String(200))
    location = db.Column(db.String(100))
    preferred_job_types = db.Column(db.String(200))  # Full-time, Part-time, Contract, etc.
    salary_expectation = db.Column(db.String(50))
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    def get_skills_list(self):
        """Get skills as a list"""
        if self.skills:
            return [skill.strip() for skill in self.skills.split(',')]
        return []
    
    def get_preferred_job_types_list(self):
        """Get preferred job types as a list"""
        if self.preferred_job_types:
            return [job_type.strip() for job_type in self.preferred_job_types.split(',')]
        return []
    
    def __repr__(self):
        return f'<SeekerProfile {self.user.get_full_name()}>'


class EmployerProfile(db.Model):
    """Employer profile"""
    __tablename__ = 'employer_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    company_name = db.Column(db.String(100), nullable=False)
    company_description = db.Column(db.Text)
    company_website = db.Column(db.String(200))
    company_size = db.Column(db.String(50))  # Small, Medium, Large, Enterprise
    industry = db.Column(db.String(100))
    company_logo = db.Column(db.String(200))  # Path to company logo
    contact_person = db.Column(db.String(100))
    contact_email = db.Column(db.String(120))
    contact_phone = db.Column(db.String(20))
    location = db.Column(db.String(100))
    is_verified = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    jobs = db.relationship('Job', backref='employer', lazy='dynamic')
    
    def __repr__(self):
        return f'<EmployerProfile {self.company_name}>'