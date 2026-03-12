#!/bin/bash
# AutoConnect Development Server Setup and Launch Script

echo "=================================="
echo "AutoConnect Project Setup"
echo "=================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies if needed
echo "Installing/Updating dependencies..."
pip install -q -r requirements.txt

# Create necessary directories
mkdir -p media
mkdir -p staticfiles

# Run migrations
echo "Running database migrations..."
python manage.py migrate --noinput

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput --clear

# Create superuser if needed
echo "Ensuring superuser exists..."
python -c "
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'autoconnect.settings')
import django
django.setup()
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@autoconnect.com', 'admin123')
    print('✓ Superuser created: admin / admin123')
else:
    print('✓ Superuser already exists')
"

echo ""
echo "=================================="
echo "Setup Complete!"
echo "=================================="
echo ""
echo "Starting development server..."
echo "Access the application at: http://127.0.0.1:8000/"
echo "Admin panel at: http://127.0.0.1:8000/admin/"
echo "Username: admin"
echo "Password: admin123"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start development server
python manage.py runserver
