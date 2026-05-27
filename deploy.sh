#!/bin/bash

set -e  # Stop on error

echo "🚀 Starting Production Deployment..."

PROJECT_NAME="job_platform"
APP_MODULE="run:app"
PROJECT_DIR=$(pwd)
VENV_DIR="$PROJECT_DIR/venv"
UPLOADS_DIR="$PROJECT_DIR/uploads"

echo "🧹 Cleaning unsafe files..."

# Remove development artifacts
rm -rf __pycache__
rm -rf tests
rm -rf hs
rm -rf instance/*.db 2>/dev/null || true
find . -name "*.pyc" -delete
find . -name "__pycache__" -type d -exec rm -rf {} +

echo "📦 Creating fresh virtual environment..."

rm -rf $VENV_DIR
python3 -m venv $VENV_DIR
source $VENV_DIR/bin/activate

echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn

echo "📁 Preparing uploads directory..."
mkdir -p $UPLOADS_DIR
chmod -R 755 $UPLOADS_DIR

echo "🔐 Setting environment variables..."

export FLASK_ENV=production
export SECRET_KEY=$(openssl rand -hex 32)

# ⚠ CHANGE THIS FOR PRODUCTION DATABASE
# Example for PostgreSQL:
# export DATABASE_URL="postgresql://user:password@localhost/job_platform"

if [ -z "$DATABASE_URL" ]; then
    echo "⚠ WARNING: DATABASE_URL not set."
    echo "Using SQLite (NOT recommended for production)."
    export DATABASE_URL="sqlite:///prod.db"
fi

echo "🗄 Running database migrations..."
flask db upgrade

echo "🔥 Starting Gunicorn..."

gunicorn -w 4 -b 0.0.0.0:8000 $APP_MODULE --daemon

echo "✅ Deployment Complete!"
echo "🌍 App running on: http://your-server-ip:8000"
