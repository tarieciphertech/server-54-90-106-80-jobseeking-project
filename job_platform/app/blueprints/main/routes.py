from flask import render_template, redirect, url_for
from flask_login import current_user
from . import bp
from flask import request, jsonify
from ...payments import construct_event
from ...extensions import csrf, db
from ...models.job import Job, Application
import json


@bp.route('/')
def index():
    """Landing page"""
    if current_user.is_authenticated:
        if current_user.is_employer_account():
            return redirect(url_for('employer.dashboard'))
        else:
            return redirect(url_for('jobs.search'))
    
    return render_template('main/index.html')


@bp.route('/about')
def about():
    """About page"""
    return render_template('main/about.html')


@bp.route('/contact')
def contact():
    """Contact page"""
    return render_template('main/contact.html')


@bp.route('/payments/success')
def payment_success():
    return render_template('main/payment_success.html')


@bp.route('/payments/cancel')
def payment_cancel():
    return render_template('main/payment_cancel.html')


@bp.route('/stripe/webhook', methods=['POST'])
@csrf.exempt
def stripe_webhook():
    # Read payload and signature
    payload = request.get_data()
    sig_header = request.headers.get('Stripe-Signature')

    try:
        event = construct_event(payload, sig_header)
    except Exception as e:
        return jsonify({'error': str(e)}), 400

    # Handle the checkout.session.completed event
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        metadata = session.get('metadata', {}) or {}
        job_id = metadata.get('job_id')

        # Employer job posting payment: activate job
        if job_id and not metadata.get('applicant_id'):
            job = Job.query.filter_by(id=job_id).first()
            if job:
                job.is_active = True
                db.session.commit()

        # Seeker application payment: create application record from metadata
        applicant_id = metadata.get('applicant_id')
        if applicant_id:
            try:
                job = Job.query.filter_by(id=job_id).first()
                if not job:
                    # If job doesn't exist, ignore
                    return jsonify({'status': 'received'})

                # Check if application already exists
                existing = Application.query.filter_by(job_id=job.id, applicant_id=int(applicant_id)).first()
                if existing:
                    return jsonify({'status': 'received'})

                resume_file = metadata.get('resume_filename') or ''
                cover_letter = metadata.get('cover_letter') or ''

                application = Application(
                    job_id=job.id,
                    applicant_id=int(applicant_id),
                    resume_file=resume_file,
                    cover_letter=cover_letter
                )
                db.session.add(application)
                db.session.commit()
            except Exception:
                # If creating the application fails, still acknowledge webhook
                pass

    return jsonify({'status': 'received'})