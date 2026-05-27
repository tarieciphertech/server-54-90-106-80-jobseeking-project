from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.urls import url_parse
from . import bp
from ...models.user import User, SeekerProfile, EmployerProfile
from ...extensions import db, limiter


@bp.route('/login', methods=['GET', 'POST'])
@limiter.limit('6 per minute')
def login():
    """User login"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        remember_me = bool(request.form.get('remember_me'))
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user, remember=remember_me)
            next_page = request.args.get('next')
            if not next_page or url_parse(next_page).netloc != '':
                next_page = url_for('main.index')
            return redirect(next_page)
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('auth/login.html')


@bp.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    return redirect(url_for('main.index'))


@bp.route('/register', methods=['GET', 'POST'])
@limiter.limit('10 per minute')
def register():
    """User registration"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        password2 = request.form.get('password2')
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        user_type = request.form.get('user_type')  # 'seeker' or 'employer'
        
        if password != password2:
            flash('Passwords must match', 'error')
            return render_template('auth/register.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return render_template('auth/register.html')

        # If registering as an employer, redirect to the dedicated employer
        # registration form which collects company details. Creating a bare
        # EmployerProfile here can violate DB constraints (company_name
        # is required), so handle employers via the employer-specific flow.
        if user_type == 'employer':
            flash('Please complete the employer registration form', 'info')
            return redirect(url_for('auth.register_employer'))

        # Create user (seeker or generic user)
        user = User(
            email=email,
            first_name=first_name,
            last_name=last_name,
            is_employer=False
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        # Create profile only for seekers here. Employer profiles require
        # additional company details and must be created via the
        # `/auth/register/employer` flow to satisfy DB constraints.
        if user_type == 'seeker':
            seeker_profile = SeekerProfile(user_id=user.id)
            db.session.add(seeker_profile)
            db.session.commit()
        
        flash('Registration successful!', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register.html')


@bp.route('/register/seeker', methods=['GET', 'POST'])
def register_seeker():
    """Job seeker registration"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        password2 = request.form.get('password2')
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        phone = request.form.get('phone')
        location = request.form.get('location')
        
        if password != password2:
            flash('Passwords must match', 'error')
            return render_template('auth/register_seeker.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return render_template('auth/register_seeker.html')
        
        # Create user
        user = User(
            email=email,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            is_employer=False
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        # Create seeker profile
        seeker_profile = SeekerProfile(
            user_id=user.id,
            location=location
        )
        db.session.add(seeker_profile)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register_seeker.html')


@bp.route('/register/employer', methods=['GET', 'POST'])
def register_employer():
    """Employer registration"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        password2 = request.form.get('password2')
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        company_name = request.form.get('company_name')
        company_description = request.form.get('company_description')
        company_website = request.form.get('company_website')
        location = request.form.get('location')
        
        if password != password2:
            flash('Passwords must match', 'error')
            return render_template('auth/register_employer.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return render_template('auth/register_employer.html')

        # Validate required employer fields
        if not company_name or company_name.strip() == '':
            flash('Company name is required for employer accounts', 'error')
            return render_template('auth/register_employer.html')
        
        # Create user
        user = User(
            email=email,
            first_name=first_name,
            last_name=last_name,
            is_employer=True
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        # Create employer profile
        employer_profile = EmployerProfile(
            user_id=user.id,
            company_name=company_name,
            company_description=company_description,
            company_website=company_website,
            location=location,
            contact_person=f"{first_name} {last_name}",
            contact_email=email
        )
        db.session.add(employer_profile)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register_employer.html')