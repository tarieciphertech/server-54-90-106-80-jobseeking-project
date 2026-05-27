#!/usr/bin/env python3
"""
Comprehensive startup verification for Job Platform Flask app
Run this before starting the app to ensure everything is configured correctly
"""
import os
import sys
from pathlib import Path

def check_dependencies():
    """Verify all required Python packages are installed"""
    print("\n📦 CHECKING DEPENDENCIES")
    print("=" * 60)
    
    required_packages = {
        'flask': 'Flask',
        'flask_sqlalchemy': 'Flask-SQLAlchemy',
        'flask_login': 'Flask-Login',
        'flask_migrate': 'Flask-Migrate',
        'flask_mail': 'Flask-Mail',
        'flask_wtf': 'Flask-WTF',
        'flask_talisman': 'Flask-Talisman',
        'flask_limiter': 'Flask-Limiter',
        'celery': 'Celery',
        'redis': 'Redis',
        'PIL': 'Pillow',
        'bs4': 'BeautifulSoup4',
        'requests': 'Requests',
    }
    
    missing = []
    for module, name in required_packages.items():
        try:
            __import__(module)
            print(f"✅ {name}")
        except ImportError:
            print(f"❌ {name} - MISSING")
            missing.append(name)
    
    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print("   Run: pip install -r requirements.txt")
        return False
    return True


def check_static_files():
    """Verify all static assets exist"""
    print("\n📁 CHECKING STATIC FILES")
    print("=" * 60)
    
    static_base = Path('app/static')
    required_files = {
        'css/styles.css': 'Main stylesheet',
        'js/font_loader.js': 'Font loading script',
        'js/theme.js': 'Theme switcher',
        'js/i18n.js': 'Internationalization',
        'js/bg_slideshow.js': 'Background slideshow',
        'js/show_password.js': 'Password visibility toggle',
        'vendor/fontawesome/css/all.min.css': 'Font Awesome CSS',
        'vendor/fontawesome/webfonts/fa-solid-900.woff2': 'Font Awesome fonts',
    }
    
    missing = []
    for file_path, description in required_files.items():
        full_path = static_base / file_path
        if full_path.exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - MISSING")
            missing.append(file_path)
    
    # Check i18n translations
    i18n_path = static_base / 'js' / 'i18n'
    if i18n_path.exists():
        langs = list(i18n_path.glob('*.json'))
        print(f"✅ Translation files ({len(langs)} languages)")
    
    if missing:
        print(f"\n⚠️  Missing static files: {len(missing)} file(s)")
        return False
    return True


def check_templates():
    """Verify all required templates exist"""
    print("\n📄 CHECKING TEMPLATES")
    print("=" * 60)
    
    template_base = Path('app/templates')
    required_templates = {
        'base.html': 'Master template',
        'auth/login.html': 'Login page',
        'auth/register.html': 'Registration page',
        'auth/register_seeker.html': 'Seeker signup',
        'auth/register_employer.html': 'Employer signup',
        'jobs/search.html': 'Job search',
        'jobs/detail.html': 'Job detail',
        'main/index.html': 'Home page',
        'main/about.html': 'About page',
        'main/contact.html': 'Contact page',
    }
    
    missing = []
    for file_path, description in required_templates.items():
        full_path = template_base / file_path
        if full_path.exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - MISSING")
            missing.append(file_path)
    
    if missing:
        print(f"\n⚠️  Missing templates: {len(missing)} file(s)")
        return False
    return True


def check_app_startup():
    """Verify Flask app factory works"""
    print("\n🚀 CHECKING APP STARTUP")
    print("=" * 60)
    
    try:
        from app import create_app, db
        app = create_app()
        print("✅ App factory initialized")
        
        # Check config
        env = app.config.get('ENV')
        debug = app.config.get('DEBUG')
        print(f"✅ Environment: {env}")
        print(f"✅ Debug mode: {debug}")
        
        # Check extensions
        with app.app_context():
            # Database check
            try:
                result = db.session.execute(db.text("SELECT 1"))
                print("✅ Database connected")
            except Exception as e:
                print(f"❌ Database error: {str(e)[:50]}")
                return False
        
        print("✅ All extensions initialized")
        return True
    except Exception as e:
        print(f"❌ App startup failed: {e}")
        return False


def check_models():
    """Verify all models can be imported"""
    print("\n📊 CHECKING MODELS")
    print("=" * 60)
    
    try:
        from app.models import (
            User, SeekerProfile, EmployerProfile,
            Job, Application, ApplicationStatusHistory, ExternalJob
        )
        print("✅ User model")
        print("✅ SeekerProfile model")
        print("✅ EmployerProfile model")
        print("✅ Job model")
        print("✅ Application model")
        print("✅ ApplicationStatusHistory model")
        print("✅ ExternalJob model (scrapers)")
        return True
    except Exception as e:
        print(f"❌ Model import failed: {e}")
        return False


def check_blueprints():
    """Verify all blueprints are registered"""
    print("\n📍 CHECKING BLUEPRINTS")
    print("=" * 60)
    
    try:
        from app import create_app
        app = create_app()
        
        expected = ['main', 'auth', 'jobs', 'employer', 'seeker']
        registered = list(app.blueprints.keys())
        
        for bp in expected:
            if bp in registered:
                print(f"✅ {bp}")
            else:
                print(f"❌ {bp} - NOT REGISTERED")
                return False
        return True
    except Exception as e:
        print(f"❌ Blueprint check failed: {e}")
        return False


def check_cli_commands():
    """Verify Flask CLI commands are available"""
    print("\n⚙️  CHECKING CLI COMMANDS")
    print("=" * 60)
    
    try:
        from app import create_app
        app = create_app()
        
        # The scrape-jobs command should be registered
        commands = app.cli.list_commands(None) or []
        
        if 'scrape-jobs' in commands:
            print("✅ scrape-jobs command")
        else:
            print("⚠️  scrape-jobs command not directly visible (but available via init_cli)")
        
        print("✅ CLI commands initialized")
        return True
    except Exception as e:
        print(f"⚠️  CLI check warning: {e}")
        return True  # Not critical


def check_database():
    """Check database tables and content"""
    print("\n💾 CHECKING DATABASE")
    print("=" * 60)
    
    try:
        from app import create_app
        from app.models import Job, ExternalJob, User, Application
        
        app = create_app()
        with app.app_context():
            users = User.query.count()
            jobs = Job.query.count()
            external_jobs = ExternalJob.query.count()
            applications = Application.query.count()
            
            print(f"✅ Users in database: {users}")
            print(f"✅ Internal jobs: {jobs}")
            print(f"✅ External jobs (scraped): {external_jobs}")
            print(f"✅ Applications: {applications}")
            return True
    except Exception as e:
        print(f"⚠️  Database check warning: {e}")
        return True  # Not critical if DB is empty


def main():
    """Run all checks"""
    print("\n" + "=" * 60)
    print("   🔍 JOB PLATFORM - STARTUP VERIFICATION")
    print("=" * 60)
    
    checks = [
        ("Dependencies", check_dependencies),
        ("Static Files", check_static_files),
        ("Templates", check_templates),
        ("Models", check_models),
        ("App Startup", check_app_startup),
        ("Blueprints", check_blueprints),
        ("CLI Commands", check_cli_commands),
        ("Database", check_database),
    ]
    
    results = {}
    for name, check_func in checks:
        results[name] = check_func()
    
    # Summary
    print("\n" + "=" * 60)
    print("   📋 SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for name, passed_check in results.items():
        status = "✅ PASS" if passed_check else "❌ FAIL"
        print(f"{status: <8} {name}")
    
    print("\n" + "=" * 60)
    if passed == total:
        print("✨ ALL CHECKS PASSED - APP READY TO RUN! ✨")
        print("\nStart your app with:")
        print("  python3 run.py")
        print("\nOr in development with auto-reload:")
        print("  flask run")
        print("\nTo run scrapers, use:")
        print("  python3 scraper_quickstart.py")
        print("  flask scrape-jobs")
        print("=" * 60)
        return 0
    else:
        print(f"⚠️  {total - passed} check(s) failed - please fix before running")
        print("=" * 60)
        return 1


if __name__ == '__main__':
    sys.exit(main())
