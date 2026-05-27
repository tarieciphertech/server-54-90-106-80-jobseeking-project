import os
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import current_app
import logging


def save_resume(file, user_id):
    """Save uploaded resume file"""
    if not file or file.filename == '':
        raise ValueError('No file selected')
    
    # Validate file type
    allowed_extensions = {'pdf', 'doc', 'docx'}
    filename = secure_filename(file.filename)
    
    if not filename:
        raise ValueError('Invalid filename')
    
    if '.' not in filename or filename.rsplit('.', 1)[1].lower() not in allowed_extensions:
        raise ValueError('Invalid file type. Only PDF, DOC, and DOCX files are allowed.')

    # Basic MIME type check (best-effort) to reduce accidental mismatches
    mimetype = getattr(file, 'mimetype', '') or file.content_type if hasattr(file, 'content_type') else ''
    allowed_mimetypes = {
        'application/pdf',
        'application/msword',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    }
    if mimetype and mimetype not in allowed_mimetypes:
        # don't fail hard if mimetype is missing/unreliable, but warn via exception for clearly wrong types
        raise ValueError('Uploaded file MIME type is not allowed.')
    
    # Create user-specific directory
    user_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], f'user_{user_id}')
    os.makedirs(user_dir, exist_ok=True)
    
    # Generate unique filename
    file_extension = filename.rsplit('.', 1)[1].lower()
    unique_filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}.{file_extension}"
    
    file_path = os.path.join(user_dir, unique_filename)
    
    # Save file (ensure atomic write)
    try:
        file.save(file_path)
        # tighten permissions on saved file
        try:
            os.chmod(file_path, 0o600)
        except OSError as e:
            current_app.logger.debug('Could not chmod saved file %s: %s', file_path, e)
    except Exception as e:
        # cleanup if partially written
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except OSError as cleanup_err:
                current_app.logger.warning('Failed to remove partially written file %s: %s', file_path, cleanup_err)
        current_app.logger.exception('Error saving uploaded file for user %s: %s', user_id, e)
        raise
    
    # Return relative path for database storage
    return os.path.join(f'user_{user_id}', unique_filename)


def delete_resume(file_path):
    """Delete resume file"""
    if file_path and os.path.exists(os.path.join(current_app.config['UPLOAD_FOLDER'], file_path)):
        os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], file_path))
        return True
    return False


def get_resume_path(file_path):
    """Get full path to resume file"""
    if file_path:
        return os.path.join(current_app.config['UPLOAD_FOLDER'], file_path)
    return None


def allowed_file(filename):
    """Check if file extension is allowed"""
    allowed_extensions = {'pdf', 'doc', 'docx'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions