from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from sqlalchemy import or_, desc, func
from . import bp
from ...models.job import Job, Application
from ...models.external_job import ExternalJob
from ...models.user import SeekerProfile
from ...extensions import db
from ...services.upload import save_resume
from ...payments import create_checkout_session


@bp.route('/')
def search():
    """Job search page"""
    from datetime import datetime
    page = request.args.get('page', 1, type=int)
    query = request.args.get('q', '')
    location = request.args.get('location', '')
    job_type = request.args.get('job_type', '')
    experience_level = request.args.get('experience_level', '')
    
    # Filter for active and non-expired jobs
    jobs_query = Job.query.filter(
        Job.is_active == True,
        (Job.expires_at.is_(None) | (Job.expires_at > datetime.utcnow()))
    )
    
    if query:
        jobs_query = jobs_query.filter(
            or_(
                Job.title.contains(query),
                Job.description.contains(query),
                Job.requirements.contains(query)
            )
        )
    
    if location:
        jobs_query = jobs_query.filter(Job.location.contains(location))
    
    if job_type:
        jobs_query = jobs_query.filter(Job.job_type == job_type)
    
    if experience_level:
        jobs_query = jobs_query.filter(Job.experience_level == experience_level)
    
    jobs = jobs_query.order_by(Job.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('jobs/search.html', jobs=jobs, query=query, location=location, 
                         job_type=job_type, experience_level=experience_level)


@bp.route('/<int:job_id>')
def detail(job_id):
    """Job detail page"""
    job = Job.query.get_or_404(job_id)
    
    if not job.is_active or job.is_expired():
        abort(404)
    
    applied = False
    if current_user.is_authenticated and current_user.is_seeker_account():
        applied = Application.query.filter_by(
            job_id=job_id, 
            applicant_id=current_user.id
        ).first() is not None
    
    return render_template('jobs/detail.html', job=job, applied=applied)


@bp.route('/<int:job_id>/apply', methods=['GET', 'POST'])
@login_required
def apply(job_id):
    """Apply for a job"""
    if not current_user.is_seeker_account():
        flash('You must be a job seeker to apply for jobs', 'error')
        return redirect(url_for('jobs.detail', job_id=job_id))
    
    job = Job.query.get_or_404(job_id)
    
    if not job.is_active or job.is_expired():
        flash('This job posting is no longer active', 'error')
        return redirect(url_for('jobs.detail', job_id=job_id))
    
    # Check if already applied
    existing_application = Application.query.filter_by(
        job_id=job_id, 
        applicant_id=current_user.id
    ).first()
    
    if existing_application:
        flash('You have already applied for this job', 'info')
        return redirect(url_for('jobs.detail', job_id=job_id))
    
    if request.method == 'POST':
        resume = request.files.get('resume')
        cover_letter = request.form.get('cover_letter', '')
        
        if not resume:
            flash('Please upload your resume', 'error')
            return redirect(url_for('jobs.apply', job_id=job_id))
        
        # Save resume first so we can include filename in payment metadata
        try:
            resume_filename = save_resume(resume, current_user.id)
        except Exception as e:
            flash(f'Error uploading resume: {str(e)}', 'error')
            return redirect(url_for('jobs.apply', job_id=job_id))

        # Create a Stripe Checkout session so applicant can pay the application fee
        success = url_for('main.payment_success', _external=True)
        cancel = url_for('main.payment_cancel', _external=True)

        # Truncate cover letter for metadata safety
        cover_snippet = (cover_letter or '')[:400]

        extra_meta = {
            'applicant_id': str(current_user.id),
            'job_id': str(job_id),
            'resume_filename': resume_filename,
            'cover_letter': cover_snippet,
        }

        session = create_checkout_session(
            current_user,
            job_id,
            success,
            cancel,
            price_id_key='STRIPE_SEEKER_PRICE_ID',
            price_cents_config_key='APPLY_FEE_CENTS',
            product_name='Job application fee',
            extra_metadata=extra_meta
        )

        return redirect(session.url, code=303)
    
    return render_template('jobs/apply.html', job=job)


@bp.route('/my-applications')
@login_required
def my_applications():
    """View user's job applications"""
    if not current_user.is_seeker_account():
        flash('You must be a job seeker to view applications', 'error')
        return redirect(url_for('main.index'))
    
    page = request.args.get('page', 1, type=int)
    
    applications = Application.query.filter_by(applicant_id=current_user.id).order_by(
        Application.applied_at.desc()
    ).paginate(page=page, per_page=10, error_out=False)
    
    return render_template('jobs/my_applications.html', applications=applications)


@bp.route('/search/skills')
def search_by_skills():
    """Search jobs by skills"""
    from datetime import datetime
    skills_query = request.args.get('skills', '')
    page = request.args.get('page', 1, type=int)
    
    if not skills_query:
        return redirect(url_for('jobs.search'))
    
    skills_list = [skill.strip().lower() for skill in skills_query.split(',')]
    
    # Search jobs that have any of the requested skills
    jobs_query = Job.query.filter(
        Job.is_active == True,
        (Job.expires_at.is_(None) | (Job.expires_at > datetime.utcnow()))
    )
    jobs_query = jobs_query.filter(
        or_(*[Job.skills_required.contains(skill) for skill in skills_list])
    )
    
    jobs = jobs_query.order_by(Job.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('jobs/search.html', jobs=jobs, skills_query=skills_query)


@bp.route('/external')
def external_jobs():
    """View scraped external job postings"""
    page = request.args.get('page', 1, type=int)
    query = request.args.get('q', '')
    source = request.args.get('source', '')
    sort_by = request.args.get('sort', 'recent')
    
    # Start with active jobs
    jobs_query = ExternalJob.query.filter_by(is_active=True)
    
    # Filter by search query
    if query:
        jobs_query = jobs_query.filter(
            or_(
                ExternalJob.title.ilike(f'%{query}%'),
                ExternalJob.description.ilike(f'%{query}%'),
                ExternalJob.company.ilike(f'%{query}%')
            )
        )
    
    # Filter by source
    if source:
        jobs_query = jobs_query.filter_by(source=source)
    
    # Sort
    if sort_by == 'oldest':
        jobs_query = jobs_query.order_by(ExternalJob.posted_at.asc())
    else:  # 'recent' is default
        jobs_query = jobs_query.order_by(ExternalJob.posted_at.desc())

    # Server-side proximity filtering: accept `nearby=1&lat=&lon=&radius=` params
    nearby = request.args.get('nearby')
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    radius_km = request.args.get('radius', 50, type=float)
    if nearby and lat is not None and lon is not None:
        # Haversine formula via SQL functions (Earth radius in km)
        earth_km = 6371.0
        distance_expr = earth_km * func.acos(
            func.cos(func.radians(lat)) * func.cos(func.radians(ExternalJob.latitude)) * func.cos(func.radians(ExternalJob.longitude) - func.radians(lon)) +
            func.sin(func.radians(lat)) * func.sin(func.radians(ExternalJob.latitude))
        )
        jobs_query = jobs_query.filter(ExternalJob.latitude.isnot(None), ExternalJob.longitude.isnot(None)).filter(distance_expr <= radius_km)
    
    jobs = jobs_query.paginate(page=page, per_page=15, error_out=False)
    
    # Get list of available sources
    sources = db.session.query(ExternalJob.source).distinct().filter(
        ExternalJob.is_active == True
    ).all()
    available_sources = [s[0] for s in sources if s[0]]
    
    return render_template(
        'jobs/external_jobs.html',
        jobs=jobs,
        query=query,
        source=source,
        sort_by=sort_by,
        available_sources=available_sources
    )