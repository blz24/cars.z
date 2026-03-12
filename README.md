# AutoConnect - Full-Stack Django Web Application

AutoConnect is a comprehensive web platform that serves as an interface where users can access information about cars, find spare parts, communicate with mechanics, and connect with car sellers.

## Features

### 1. User Authentication
- User registration with different account types
- Secure login/logout system
- User profile management
- Support for 4 user types:
  - Car Buyers/Owners
  - Car Sellers
  - Mechanics
  - Spare Parts Vendors

### 2. Car Listings
- Browse available cars
- Detailed car information (brand, model, year, price, condition, location)
- Image upload support
- Car search and filtering by brand, price, year, and condition
- Leave reviews and ratings for cars
- Favorite cars system
- Sellers can manage their car listings

### 3. Spare Parts Directory
- Browse spare parts from various vendors
- Search and filter parts by category, price
- Vendor profiles with contact information
- Spare parts vendors can add and manage products
- Shop profiles for spare parts vendors
- Track inventory/stock levels

### 4. Mechanic Directory
- Browse verified mechanics
- Filter mechanics by location and rating
- View services offered and experience
- Leave reviews and ratings for mechanics
- Contact mechanic directly
- Mechanics can manage their profiles

### 5. Messaging System
- Send direct messages to other users
- Chat system for real-time conversations
- Conversation history
- Message notifications
- Message read status

### 6. Search and Filter
- Advanced search for all entities
- Filter cars by brand, price, year, condition, location
- Filter mechanics by location and rating
- Filter spare parts by category, price, brand

### 7. Admin Dashboard
- Django Admin interface with custom admin pages
- Manage users, cars, mechanics, spare parts, messages
- View detailed statistics

## Technology Stack

- **Backend**: Django 5.0.1
- **Frontend**: HTML5, CSS3, Bootstrap 5.3
- **Database**: SQLite (Development) / MySQL (Production)
- **Authentication**: Django built-in auth system
- **Form Handling**: Django Crispy Forms with Bootstrap 5
- **Image Handling**: Django ImageField with Pillow

## Project Structure

```
autoconnect/
├── autoconnect/          # Main project configuration
│   ├── settings.py       # Django settings
│   ├── urls.py          # Main URL configuration
│   └── wsgi.py          # WSGI configuration
├── accounts/            # User authentication & profiles
├── cars/                # Car listings module
├── mechanics/           # Mechanics directory module
├── spareparts/         # Spare parts module
├── messaging/          # Messaging system
├── templates/          # Global templates
├── static/             # Static files (CSS, JS)
├── media/              # User uploaded files
├── manage.py           # Django management script
└── requirements.txt    # Python dependencies
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)
- Virtual environment (recommended)

### Step 1: Create and Activate Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### Step 2: Install Dependencies

```bash
cd autoconnect
pip install -r requirements.txt
```

### Step 3: Setup Database

```bash
# Create database migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate
```

### Step 4: Create Superuser

```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin account.

### Step 5: Run Development Server

```bash
python manage.py runserver
```

The application will be available at `http://127.0.0.1:8000/`

## Usage Guide

### For Different User Types

#### Car Buyers/Owners
1. Register as a Car Buyer
2. Browse available cars
3. View car details and reviews
4. Add cars to favorites
5. Message sellers directly
6. Leave reviews for cars

#### Car Sellers
1. Register as a Car Seller
2. Add new cars (Go to My Cars)
3. Upload car images
4. Manage your listings
5. Receive and respond to inquiries
6. View visitor feedback

#### Mechanics
1. Register as a Mechanic
2. Create a mechanic profile with services
3. View incoming inquiries
4. Manage your profile and services
5. Build your reputation through reviews

#### Spare Parts Vendors
1. Register as a Spare Parts Vendor
2. Create your shop profile
3. Add spare parts products
4. Manage inventory and pricing
5. Respond to customer inquiries

## Admin Access

1. Navigate to `http://127.0.0.1:8000/admin/`
2. Login with your superuser credentials
3. Manage:
   - Users and profiles
   - Car listings
   - Mechanics and reviews
   - Spare parts and shops
   - Messages and conversations

## URLs and Routes

### Accounts
- `/accounts/register/` - User registration
- `/accounts/login/` - User login
- `/accounts/logout/` - User logout
- `/accounts/profile/` - User profile management

### Cars
- `/cars/` - Car listings
- `/cars/car/<id>/` - Car detail view
- `/cars/add/` - Add new car
- `/cars/edit/<id>/` - Edit car
- `/cars/delete/<id>/` - Delete car
- `/cars/favorite/<id>/` - Add to favorites
- `/cars/favorites/` - View favorite cars
- `/cars/my-cars/` - My car listings

### Mechanics
- `/mechanics/` - Mechanics directory
- `/mechanics/mechanic/<id>/` - Mechanic profile
- `/mechanics/add/` - Create mechanic profile
- `/mechanics/edit/` - Edit mechanic profile

### Spare Parts
- `/spareparts/` - Spare parts listings
- `/spareparts/part/<id>/` - Spare part detail
- `/spareparts/add/` - Add spare part
- `/spareparts/edit/<id>/` - Edit spare part
- `/spareparts/delete/<id>/` - Delete spare part
- `/spareparts/shops/` - View shops
- `/spareparts/shop/<id>/` - Shop detail
- `/spareparts/manage-shop/` - Manage your shop
- `/spareparts/my-parts/` - My spare parts

### Messaging
- `/messages/inbox/` - Message inbox
- `/messages/send/` - Send message
- `/messages/message/<id>/` - View message
- `/messages/chats/` - Chat conversations
- `/messages/chat/<id>/` - Chat detail

## Database Models

### Accounts App
- `UserProfile` - Extended user information with user type

### Cars App
- `Car` - Car listings
- `CarReview` - Reviews for cars
- `FavoriteCar` - User's favorite cars

### Mechanics App
- `Mechanic` - Mechanic profiles
- `MechanicReview` - Reviews for mechanics

### Spare Parts App
- `SpareParts` - Spare parts listings
- `SpareParts_Shop` - Shop profiles for vendors

### Messaging App
- `Message` - Direct messages
- `Conversation` - Chat conversations
- `ChatMessage` - Chat messages in conversations

## Features In Detail

### Search & Filter
- **Cars**: Advanced filtering by brand, price range, year, condition
- **Mechanics**: Filter by location and minimum rating
- **Spare Parts**: Filter by category, price range, and search by name/brand

### Reviews & Ratings
- Users can leave reviews for cars and mechanics
- Rating system (1-5 stars)
- Average ratings displayed on profiles
- Only verified purchases can review

### Messaging
- One-to-one messaging system
- Chat conversations with history
- Real-time message notifications
- Read/unread status tracking

### User Profiles
- Profile pictures
- Contact information
- Bio/description
- Account type badge
- Verification status

## Performance Considerations

- Database indexing on frequently searched fields
- Query optimization with select_related/prefetch_related
- Pagination on list views (12 items per page)
- Static file caching
- Image optimization with Pillow

## Security Features

- CSRF protection
- SQL injection prevention
- User authentication required for sensitive operations
- Permission checks for content ownership
- XSS protection

## Future Enhancements

- [ ] Map integration for mechanic/shop locations
- [ ] Real-time notifications
- [ ] Email notifications for new messages
- [ ] Payment integration
- [ ] Advanced analytics for sellers
- [ ] Mobile app
- [ ] Car comparison tool
- [ ] Service history tracking
- [ ] Appointment booking system
- [ ] Advanced search with autocomplete

## Contributing

To contribute to this project:
1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For issues, questions, or suggestions, please contact:
- Email: support@autoconnect.com
- Website: www.autoconnect.com

## Troubleshooting

### Static Files Not Loading
```bash
python manage.py collectstatic
```

### Database Errors
```bash
# Reset migrations (development only)
python manage.py migrate --fake
python manage.py migrate
```

### Permission Denied on Media Files
Ensure the media directory has proper permissions:
```bash
chmod 755 media/
```

## Performance Tips

1. Use database query optimization
2. Enable caching for frequently accessed data
3. Optimize images before upload
4. Regular database cleanup
5. Monitor slow queries

---

**Version**: 1.0.0  
**Last Updated**: March 2024  
**Created**: March 2024
