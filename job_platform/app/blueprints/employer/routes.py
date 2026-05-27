from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from . import bp
from ...models.job import Job, Application
from ...models.user import EmployerProfile
from ...extensions import db
from ...payments import create_checkout_session
from flask import current_app, url_for, redirect


@bp.route('/dashboard')
@login_required
def dashboard():
    """Employer dashboard"""
    if not current_user.is_employer_account():
        flash('You must be an employer to access this page', 'error')
        return redirect(url_for('main.index'))
    
    employer = current_user.employer_profile
    jobs = Job.query.filter_by(employer_id=employer.id).order_by(Job.created_at.desc()).all()
    
    # Get application statistics
    total_applications = sum(job.get_applications_count() for job in jobs)
    
    return render_template('employer/dashboard.html', employer=employer, jobs=jobs, 
                         total_applications=total_applications)


@bp.route('/profile')
@login_required
def profile():
    """Employer profile page"""
    if not current_user.is_employer_account():
        flash('You must be an employer to access this page', 'error')
        return redirect(url_for('main.index'))
    
    employer = current_user.employer_profile
    return render_template('employer/profile.html', employer=employer)


@bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    """Edit employer profile"""
    if not current_user.is_employer_account():
        flash('You must be an employer to access this page', 'error')
        return redirect(url_for('main.index'))
    
    employer = current_user.employer_profile
    
    if request.method == 'POST':
        employer.company_name = request.form.get('company_name')
        employer.company_description = request.form.get('company_description')
        employer.company_website = request.form.get('company_website')
        employer.company_size = request.form.get('company_size')
        employer.industry = request.form.get('industry')
        employer.location = request.form.get('location')
        employer.contact_person = request.form.get('contact_person')
        employer.contact_email = request.form.get('contact_email')
        employer.contact_phone = request.form.get('contact_phone')
        
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('employer.profile'))
    
    return render_template('employer/edit_profile.html', employer=employer)


@bp.route('/jobs')
@login_required
def jobs():
    """List employer's jobs"""
    if not current_user.is_employer_account():
        flash('You must be an employer to access this page', 'error')
        return redirect(url_for('main.index'))
    
    page = request.args.get('page', 1, type=int)
    employer = current_user.employer_profile
    
    jobs = Job.query.filter_by(employer_id=employer.id).order_by(
        Job.created_at.desc()
    ).paginate(page=page, per_page=10, error_out=False)
    
    return render_template('employer/jobs.html', jobs=jobs)


@bp.route('/jobs/create', methods=['GET', 'POST'])
@login_required
def create_job():
    """Create a new job posting"""
    if not current_user.is_employer_account():
        flash('You must be an employer to access this page', 'error')
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        requirements = request.form.get('requirements')
        location = request.form.get('location')
        job_type = request.form.get('job_type')
        experience_level = request.form.get('experience_level')
        salary_min = request.form.get('salary_min')
        salary_max = request.form.get('salary_max')
        skills_required = request.form.get('skills_required')
        expires_at = request.form.get('expires_at')
        
        job = Job(
            employer_id=current_user.employer_profile.id,
            title=title,
            description=description,
            requirements=requirements,
            location=location,
            job_type=job_type,
            experience_level=experience_level,
            salary_min=salary_min or None,
            salary_max=salary_max or None,
            skills_required=skills_required,
            expires_at=expires_at or None
        )
        
        # New job is initially set inactive until payment is completed
        job.is_active = False

        db.session.add(job)
        db.session.commit()

        # Create a Stripe Checkout session so employer can pay for the posting
        success = url_for('main.payment_success', _external=True)
        cancel = url_for('main.payment_cancel', _external=True)

        session = create_checkout_session(current_user.employer_profile, job.id, success, cancel)

        # Redirect employer to Stripe hosted checkout
        return redirect(session.url, code=303)
    
    return render_template('employer/create_job.html')


@bp.route('/jobs/<int:job_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_job(job_id):
    """Edit a job posting"""
    if not current_user.is_employer_account():
        flash('You must be an employer to access this page', 'error')
        return redirect(url_for('main.index'))
    
    job = Job.query.filter_by(id=job_id, employer_id=current_user.employer_profile.id).first_or_404()
    
    if request.method == 'POST':
        job.title = request.form.get('title')
        job.description = request.form.get('description')
        job.requirements = request.form.get('requirements')
        job.location = request.form.get('location')
        job.job_type = request.form.get('job_type')
        job.experience_level = request.form.get('experience_level')
        job.salary_min = request.form.get('salary_min')
        job.salary_max = request.form.get('salary_max')
        job.skills_required = request.form.get('skills_required')
        job.expires_at = request.form.get('expires_at')
        
        db.session.commit()
        flash('Job posting updated successfully!', 'success')
        return redirect(url_for('employer.jobs'))
    
    return render_template('employer/edit_job.html', job=job)


@bp.route('/jobs/<int:job_id>/applications')
@login_required
def job_applications(job_id):
    """View applications for a specific job"""
    if not current_user.is_employer_account():
        flash('You must be an employer to access this page', 'error')
        return redirect(url_for('main.index'))
    
    job = Job.query.filter_by(id=job_id, employer_id=current_user.employer_profile.id).first_or_404()
    
    page = request.args.get('page', 1, type=int)
    
    applications = Application.query.filter_by(job_id=job_id).order_by(
        Application.applied_at.desc()
    ).paginate(page=page, per_page=10, error_out=False)
    
    return render_template('employer/job_applications.html', job=job, applications=applications)


@bp.route('/applications/<int:application_id>')
@login_required
def application_detail(application_id):
    """View application details"""
    if not current_user.is_employer_account():
        flash('You must be an employer to access this page', 'error')
        return redirect(url_for('main.index'))
    
    application = Application.query.filter_by(id=application_id).first_or_404()
    
    # Check if employer owns this job
    if application.job.employer_id != current_user.employer_profile.id:
        abort(403)
    
    return render_template('employer/application_detail.html', application=application)


@bp.route('/applications/<int:application_id>/status', methods=['POST'])
@login_required
def update_application_status(application_id):
    """Update application status"""
    if not current_user.is_employer_account():
        flash('You must be an employer to access this page', 'error')
        return redirect(url_for('main.index'))
    
    application = Application.query.filter_by(id=application_id).first_or_404()
    
    # Check if employer owns this job
    if application.job.employer_id != current_user.employer_profile.id:
        abort(403)
    
    new_status = request.form.get('status')
    notes = request.form.get('notes', '')
    
    if new_status in ['pending', 'reviewed', 'shortlisted', 'rejected', 'hired']:
        application.update_status(new_status, notes)
        db.session.commit()
        flash('Application status updated!', 'success')
    else:
        flash('Invalid status', 'error')
    
    return redirect(url_for('employer.application_detail', application_id=application_id))


@bp.route('/jobs/<int:job_id>/toggle', methods=['POST'])
@login_required
def toggle_job_status(job_id):
    """Toggle job active/inactive status"""
    if not current_user.is_employer_account():
        flash('You must be an employer to access this page', 'error')
        return redirect(url_for('main.index'))
    
    job = Job.query.filter_by(id=job_id, employer_id=current_user.employer_profile.id).first_or_404()
    
    job.is_active = not job.is_active
    db.session.commit()
    
    status = 'activated' if job.is_active else 'deactivated'
    flash(f'Job posting {status} successfully!', 'success')
    return redirect(url_for('employer.jobs'))