# Import all models for Flask-Migrate to discover them
from .user import User, SeekerProfile, EmployerProfile
from .job import Job, Application
from .application import ApplicationStatusHistory
from .external_job import ExternalJob

__all__ = [
    'User',
    'SeekerProfile',
    'EmployerProfile',
    'Job',
    'Application',
    'ApplicationStatusHistory',
    'ExternalJob',
]
