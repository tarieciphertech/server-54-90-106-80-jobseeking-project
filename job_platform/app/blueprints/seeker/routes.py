from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from . import bp
from ...models.user import SeekerProfile
from ...models.job import Application
from ...extensions import db
from ...services.upload import save_resume


@bp.route('/profile')
@login_required
def profile():
    """Job seeker profile page"""
    if not current_user.is_seeker_account():
        flash('You must be a job seeker to access this page', 'error')
        return redirect(url_for('main.index'))
    
    seeker = current_user.seeker_profile
    return render_template('seeker/profile.html', seeker=seeker)


@bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    """Edit seeker profile"""
    if not current_user.is_seeker_account():
        flash('You must be a job seeker to access this page', 'error')
        return redirect(url_for('main.index'))
    
    seeker = current_user.seeker_profile
    
    if request.method == 'POST':
        seeker.current_position = request.form.get('current_position')
        seeker.current_company = request.form.get('current_company')
        seeker.experience_level = request.form.get('experience_level')
        seeker.summary = request.form.get('summary')
        seeker.skills = request.form.get('skills')
        seeker.education = request.form.get('education')
        seeker.work_experience = request.form.get('work_experience')
        seeker.portfolio_url = request.form.get('portfolio_url')
        seeker.linkedin_url = request.form.get('linkedin_url')
        seeker.github_url = request.form.get('github_url')
        seeker.location = request.form.get('location')
        seeker.preferred_job_types = request.form.get('preferred_job_types')
        seeker.salary_expectation = request.form.get('salary_expectation')
        
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('seeker.profile'))
    
    return render_template('seeker/edit_profile.html', seeker=seeker)


@bp.route('/resume/upload', methods=['GET', 'POST'])
@login_required
def upload_resume():
    """Upload resume"""
    if not current_user.is_seeker_account():
        flash('You must be a job seeker to access this page', 'error')
        return redirect(url_for('main.index'))
    
    seeker = current_user.seeker_profile
    
    if request.method == 'POST':
        resume = request.files.get('resume')
        
        if not resume:
            flash('Please select a file to upload', 'error')
            return redirect(url_for('seeker.upload_resume'))
        
        try:
            resume_filename = save_resume(resume, current_user.id)
            seeker.resume_file = resume_filename
            db.session.commit()
            flash('Resume uploaded successfully!', 'success')
        except Exception as e:
            flash(f'Error uploading resume: {str(e)}', 'error')
        
        return redirect(url_for('seeker.profile'))
    
    return render_template('seeker/upload_resume.html', seeker=seeker)


@bp.route('/applications')
@login_required
def applications():
    """View seeker's job applications"""
    if not current_user.is_seeker_account():
        flash('You must be a job seeker to access this page', 'error')
        return redirect(url_for('main.index'))
    
    page = request.args.get('page', 1, type=int)
    
    applications = Application.query.filter_by(applicant_id=current_user.id).order_by(
        Application.applied_at.desc()
    ).paginate(page=page, per_page=10, error_out=False)
    
    return render_template('seeker/applications.html', applications=applications)


@bp.route('/applications/<int:application_id>')
@login_required
def application_detail(application_id):
    """View application details"""
    if not current_user.is_seeker_account():
        flash('You must be a job seeker to access this page', 'error')
        return redirect(url_for('main.index'))
    
    application = Application.query.filter_by(
        id=application_id, 
        applicant_id=current_user.id
    ).first_or_404()
    
    return render_template('seeker/application_detail.html', application=application)


@bp.route('/resume/download')
@login_required
def download_resume():
    """Download seeker's resume"""
    if not current_user.is_seeker_account():
        flash('You must be a job seeker to access this page', 'error')
        return redirect(url_for('main.index'))
    
    seeker = current_user.seeker_profile
    
    if not seeker.resume_file:
        flash('No resume uploaded', 'error')
        return redirect(url_for('seeker.profile'))
    
    # This would typically serve the file from the upload directory
    # For now, we'll just redirect to profile
    flash('Resume download would be implemented here', 'info')
    return redirect(url_for('seeker.profile'))


@bp.route('/skills/add', methods=['POST'])
@login_required
def add_skill():
    """Add a skill to seeker profile"""
    if not current_user.is_seeker_account():
        flash('You must be a job seeker to access this page', 'error')
        return redirect(url_for('main.index'))
    
    seeker = current_user.seeker_profile
    skill = request.form.get('skill', '').strip()
    
    if skill:
        current_skills = seeker.get_skills_list()
        if skill not in current_skills:
            current_skills.append(skill)
            seeker.skills = ', '.join(current_skills)
            db.session.commit()
            flash(f'Skill "{skill}" added successfully!', 'success')
        else:
            flash(f'Skill "{skill}" already exists', 'info')
    
    return redirect(url_for('seeker.edit_profile'))


@bp.route('/skills/remove/<skill>')
@login_required
def remove_skill(skill):
    """Remove a skill from seeker profile"""
    if not current_user.is_seeker_account():
        flash('You must be a job seeker to access this page', 'error')
        return redirect(url_for('main.index'))
    
    seeker = current_user.seeker_profile
    current_skills = seeker.get_skills_list()
    
    if skill in current_skills:
        current_skills.remove(skill)
        seeker.skills = ', '.join(current_skills)
        db.session.commit()
        flash(f'Skill "{skill}" removed successfully!', 'success')
    
    return redirect(url_for('seeker.edit_profile'))