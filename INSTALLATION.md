# AutoConnect Installation & Configuration Guide

## ✅ Project Status

Your AutoConnect application has been successfully created and configured!

**Database**: ✓ Initialized  
**Migrations**: ✓ Applied  
**Static Files**: Ready  
**Admin Account**: ✓ Created (admin/admin123)  

## 📁 What Has Been Created

### Main Application Structure
```
autoconnect/
├── autoconnect/              # Project configuration
│   ├── settings.py           # Django settings
│   ├── urls.py              # Main URL routing
│   ├── wsgi.py              # WSGI application
│   └── __init__.py
├── accounts/                 # User Management
│   ├── models.py            # UserProfile model
│   ├── views.py             # Auth views
│   ├── forms.py             # Registration/Profile forms
│   ├── urls.py              # Account URLs
│   └── templates/accounts/  # Auth templates
├── cars/                     # Car Listings
│   ├── models.py            # Car, CarReview, FavoriteCar
│   ├── views.py             # Car management views
│   ├── forms.py             # Car forms
│   ├── urls.py              # Car URLs
│   └── templates/cars/      # Car templates
├── mechanics/               # Mechanics Directory
│   ├── models.py            # Mechanic profiles
│   ├── views.py             # Mechanic views
│   ├── forms.py             # Forms
│   ├── urls.py              # URLs
│   └── templates/mechanics/ # Templates
├── spareparts/             # Spare Parts Module
│   ├── models.py           # SpareParts, Shop models
│   ├── views.py            # Views
│   ├── forms.py            # Forms
│   ├── urls.py             # URLs
│   └── templates/spareparts/
├── messaging/              # Chat System
│   ├── models.py           # Message, Conversation, ChatMessage
│   ├── views.py            # Messaging views
│   ├── forms.py            # Message forms
│   ├── urls.py             # URLs
│   └── templates/messaging/
├── templates/              # Global templates
│   ├── base.html          # Base template
│   └── home.html          # Home page
├── static/css/            # CSS files
├── media/                 # User uploads
├── venv/                  # Python virtual environment
├── db.sqlite3             # SQLite database
├── manage.py              # Django management tool
├── requirements.txt       # Python dependencies
├── run.sh                 # Linux/macOS startup script
├── run.bat                # Windows startup script
├── README.md              # Full documentation
├── QUICKSTART.md          # Quick start guide
└── .gitignore             # Git ignore file
```

## 🚀 Quick Start

### Starting the Server (Fastest Way)

#### Linux/macOS:
```bash
cd autoconnect
chmod +x run.sh
./run.sh
```

#### Windows:
```bash
cd autoconnect
run.bat
```

#### Manual Start:
```bash
cd autoconnect
source venv/bin/activate  # or venv\Scripts\activate on Windows
python manage.py runserver
```

### Access Points
- **Application**: http://127.0.0.1:8000/
- **Admin Panel**: http://127.0.0.1:8000/admin/
- **Username**: admin
- **Password**: admin123

## 📦 Installed Packages

- **Django 5.0.1** - Web framework
- **django-crispy-forms 2.3** - Form rendering
- **crispy-bootstrap5 2024.10** - Bootstrap 5 integration
- **Pillow 10.1.0** - Image handling
- **python-dotenv 1.0.0** - Environment variables

## 🗄️ Database Schema

### User-Related
- `auth_user` - Django built-in user model
- `accounts_userprofile` - Extended user info

### Cars
- `cars_car` - Car listings
- `cars_carreview` - Car reviews
- `cars_favoritecar` - Favorite cars list

### Mechanics
- `mechanics_mechanic` - Mechanic profiles
- `mechanics_mechanicreview` - Mechanic reviews

### Spare Parts
- `spareparts_spareparts` - Spare parts listings
- `spareparts_spareparts_shop` - Vendor shops

### Messaging
- `messaging_message` - Direct messages
- `messaging_conversation` - Chat conversations
- `messaging_chatmessage` - Chat messages

## 🔧 Configuration

### Settings Location
`autoconnect/settings.py`

### Key Settings
```python
# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Static files
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Forms
CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"
```

### Change Database to MySQL
To use MySQL in production:

1. Install MySQL driver:
```bash
pip install mysqlclient
```

2. Update settings.py:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'autoconnect_db',
        'USER': 'your_username',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

3. Create database:
```sql
CREATE DATABASE autoconnect_db;
```

4. Run migrations:
```bash
python manage.py migrate
```

## 👥 User Types

1. **Car Buyer/Owner**
   - Browse cars
   - Leave reviews
   - Add favorites
   - Message sellers

2. **Car Seller**
   - List cars for sale
   - Upload images
   - Manage listings
   - Respond to inquiries

3. **Mechanic**
   - Create profile
   - List services
   - Receive bookings
   - Build reputation

4. **Spare Parts Vendor**
   - Create shop
   - Add products
   - Manage inventory
   - Sell parts

## 📝 Important Files

### Templates to Customize
- `templates/base.html` - Main layout (customize colors, logo)
- `templates/home.html` - Homepage
- `static/css/style.css` - Global styles

### Models to Extend (if needed)
- `accounts/models.py` - Add more user fields
- `cars/models.py` - Add car specifications
- `mechanics/models.py` - Add qualifications
- `spareparts/models.py` - Add categories

### Views to Customize
- `cars/views.py` - Car listing logic
- `mechanics/views.py` - Mechanic listing
- `messaging/views.py` - Chat system

## 🔐 Security Features Included

✓ CSRF Protection  
✓ SQL Injection Prevention  
✓ XSS Protection  
✓ User Authentication  
✓ Permission Checks  
✓ Input Validation  
✓ Secure Password Storage  

## 🚀 Production Deployment

### Using Gunicorn + Nginx

1. **Install Gunicorn**:
```bash
pip install gunicorn
```

2. **Run with Gunicorn**:
```bash
gunicorn autoconnect.wsgi:application --bind 0.0.0.0:8000
```

3. **Configure Nginx**:
```nginx
server {
    listen 80;
    server_name your_domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
    }
    
    location /static/ {
        alias /path/to/autoconnect/staticfiles/;
    }
    
    location /media/ {
        alias /path/to/autoconnect/media/;
    }
}
```

### Environment Variables for Production
Create `.env` file:
```
DEBUG=False
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DATABASE_URL=mysql://user:password@localhost/autoconnect
```

## 📊 Admin Panel Features

Access at `/admin/` with superuser credentials:

- **User Management**: Create, edit, delete users
- **User Profiles**: Manage user types and verification
- **Cars**: View and manage all car listings
- **Reviews**: Monitor car and mechanic reviews
- **Mechanics**: Manage mechanic profiles
- **Spare Parts**: Manage parts inventory
- **Messages**: View messaging conversations
- **Conversations**: Monitor chat activity

## 🐛 Troubleshooting

### Problem: Port 8000 already in use
```bash
python manage.py runserver 8001
```

### Problem: Static files not loading
```bash
python manage.py collectstatic --noinput --clear
```

### Problem: Database locked
```bash
rm db.sqlite3
python manage.py migrate
```

### Problem: Import errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Problem: Permission denied on media
```bash
chmod -R 755 media/
```

## 📚 Learn More

- **Django Docs**: https://docs.djangoproject.com/
- **Bootstrap 5**: https://getbootstrap.com/
- **Pillow (Image handling)**: https://pillow.readthedocs.io/
- **Crispy Forms**: https://django-crispy-forms.readthedocs.io/

## 🎯 Next Steps

1. **Customize the theme** by editing `templates/base.html`
2. **Add your logo** in the navbar
3. **Create test accounts** for each user type
4. **Test all features** with different user roles
5. **Deploy to production** when ready
6. **Set up email notifications** (optional)
7. **Add payment integration** (for future)

## 📞 Support Resources

- **README.md** - Comprehensive documentation
- **QUICKSTART.md** - Quick start guide
- **Admin Panel** - Manage all content
- **Django Shell** - Debug with `python manage.py shell`

## ✨ Features Included

✓ User authentication (registration, login, logout)  
✓ Car listings with search & filter  
✓ Car reviews and ratings  
✓ Favorite cars system  
✓ Mechanics directory with reviews  
✓ Spare parts marketplace  
✓ Vendor shop profiles  
✓ Direct messaging system  
✓ Chat conversations  
✓ Admin dashboard  
✓ Responsive Bootstrap design  
✓ Image upload support  
✓ Unit tests ready  
✓ Production-ready code  

## 🔄 Git Integration

The project includes `.gitignore` for common Python/Django files:
```bash
git init
git add .
git commit -m "Initial Django AutoConnect project"
git remote add origin <your-repo-url>
git push -u origin main
```

---

**Congratulations!** 🎉 Your AutoConnect application is ready to use!

Start the server and begin developing!

Last Updated: March 2024  
Django Version: 5.0.1  
Python Version: 3.8+
