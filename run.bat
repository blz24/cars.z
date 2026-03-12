@echo off
REM AutoConnect Development Server Setup and Launch Script for Windows

echo ==================================
echo AutoConnect Project Setup
echo ==================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing/Updating dependencies...
pip install -q -r requirements.txt

REM Create necessary directories
if not exist "media" mkdir media
if not exist "staticfiles" mkdir staticfiles

REM Run migrations
echo Running database migrations...
python manage.py migrate --noinput

REM Collect static files
echo Collecting static files...
python manage.py collectstatic --noinput --clear

REM Create superuser
echo Ensuring superuser exists...
python -c "
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'autoconnect.settings')
import django
django.setup()
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@autoconnect.com', 'admin123')
    print('Superuser created: admin / admin123')
else:
    print('Superuser already exists')
"

echo.
echo ==================================
echo Setup Complete!
echo ==================================
echo.
echo Starting development server...
echo Access the application at: http://127.0.0.1:8000/
echo Admin panel at: http://127.0.0.1:8000/admin/
echo Username: admin
echo Password: admin123
echo.
echo Press Ctrl+C to stop the server
echo.

REM Start development server
python manage.py runserver
pause
