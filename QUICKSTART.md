# AutoConnect - Quick Start Guide

## Project Overview

AutoConnect is a full-stack Django web application that provides a platform for:
- **Car Buyers**: Browse cars and find service providers
- **Car Sellers**: List and sell vehicles
- **Mechanics**: Offer repair and maintenance services
- **Spare Parts Vendors**: Sell automotive spare parts

## Quick Setup (5 minutes)

### Option 1: Automated Setup (Recommended)

#### On Linux/macOS:
```bash
cd autoconnect
chmod +x run.sh
./run.sh
```

#### On Windows:
```bash
cd autoconnect
run.bat
```

### Option 2: Manual Setup

#### Step 1: Create Virtual Environment
```bash
cd autoconnect
python3 -m venv venv

# Activate (Linux/macOS)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate
```

#### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

#### Step 3: Setup Database
```bash
python manage.py makemigrations
python manage.py migrate
```

#### Step 4: Create Admin Account
```bash
python manage.py createsuperuser
```

#### Step 5: Run Development Server
```bash
python manage.py runserver
```

## Access the Application

- **Main URL**: http://127.0.0.1:8000/
- **Admin Panel**: http://127.0.0.1:8000/admin/
- **Default Admin Credentials** (if using automated setup):
  - Username: `admin`
  - Password: `admin123`

## Create Test Accounts

### Using the Web Interface:
1. Go to http://127.0.0.1:8000/
2. Click "Register Now"
3. Fill in the registration form
4. Select your user type:
   - Car Buyer/Owner
   - Car Seller
   - Mechanic
   - Spare Parts Vendor

### Using Django Admin:
1. Go to http://127.0.0.1:8000/admin/
2. Login with admin credentials
3. Navigate to "User Profiles" to manage users
4. Create users and assign them roles

## Project Features

### For Car Sellers
1. Register as "Car Seller"
2. Go to Home → Add a Car
3. Fill in car details and upload image
4. View your listings in "My Cars"
5. Receive messages from interested buyers

### For Car Buyers
1. Register as "Car Buyer/Owner"
2. Browse cars at `/cars/`
3. View detailed car information
4. Add cars to favorites
5. Leave reviews for cars
6. Message sellers directly

### For Mechanics
1. Register as "Mechanic"
2. Go to Home → Create Mechanic Profile
3. Add your garage details and services
4. Receive inquiries from customers
5. Build reputation through reviews

### For Spare Parts Vendors
1. Register as "Spare Parts Vendor"
2. Go to Home → Add Spare Part
3. Create/manage your shop profile
4. Add products with prices and images
5. Track inventory

## Directory Structure

```
autoconnect/
├── accounts/           # User authentication (models, views, forms)
├── cars/              # Car listings module
├── mechanics/         # Mechanics directory
├── spareparts/        # Spare parts marketplace
├── messaging/         # Chat and messaging system
├── templates/         # HTML templates
├── static/            # CSS and JavaScript
├── media/             # User uploaded files (cars, profiles)
├── autoconnect/       # Main project settings
├── manage.py          # Django management tool
├── run.sh             # Linux/macOS startup script
└── run.bat            # Windows startup script
```

## Key URLs

### Accounts
- `/accounts/register/` - Register new account
- `/accounts/login/` - Login
- `/accounts/profile/` - Edit profile

### Cars
- `/cars/` - Browse all cars
- `/cars/add/` - Add new car (sellers only)
- `/cars/my-cars/` - My listings
- `/cars/favorites/` - Favorite cars

### Mechanics
- `/mechanics/` - Find mechanics
- `/mechanics/add/` - Create profile (mechanics only)

### Spare Parts
- `/spareparts/` - Browse parts
- `/spareparts/shops/` - Browse shops
- `/spareparts/add/` - Add product (vendors only)

### Messaging
- `/messages/inbox/` - Message inbox
- `/messages/chats/` - Chat conversations
- `/messages/send/` - Send new message

## Database Models

### Core Models
- **User** (Django built-in)
- **UserProfile** - Extended user info with type
- **Car** - Vehicle listings
- **Mechanic** - Mechanic profiles
- **SpareParts** - Spare parts products
- **Message** - Direct messages
- **Chat** - Conversations

## Troubleshooting

### Port Already in Use
```bash
python manage.py runserver 8001
# Then access at http://127.0.0.1:8001/
```

### Missing Media Files
```bash
mkdir -p media
python manage.py collectstatic
```

### Database Errors
```bash
python manage.py migrate --fake-initial
python manage.py migrate
```

### Static Files Not Loading
```bash
python manage.py collectstatic --noinput --clear
```

## Development Tips

1. **Use Django Shell for testing**:
   ```bash
   python manage.py shell
   ```

2. **Check logs in console** where you started the server

3. **Access database** at: `db.sqlite3`

4. **Modify settings** in: `autoconnect/settings.py`

5. **Add new features**: Create new Django app with `python manage.py startapp app_name`

## Next Steps

1. **Test all features** with different user types
2. **Customize styling** in `templates/base.html` and `static/css/`
3. **Add more fields** to models as needed
4. **Set up email** for notifications in `settings.py`
5. **Deploy** to production using Gunicorn and Nginx

## Support & Documentation

- Django Documentation: https://docs.djangoproject.com/
- Bootstrap 5 Docs: https://getbootstrap.com/docs/5.0/
- Full README: See `README.md` in project root

## Common Commands

```bash
# Create new migration
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run development server
python manage.py runserver

# Run tests
python manage.py test

# Access Django shell
python manage.py shell

# Collect static files
python manage.py collectstatic

# Flush database (warning: deletes all data)
python manage.py flush
```

---

**Happy Coding! 🚗**

For more information, see the full README.md file.
