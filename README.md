# Spiral Engineering & Educational Consultancy Pvt. Ltd.

A Django-based web application for Spiral Engineering & Educational Consultancy Pvt. Ltd. featuring user authentication, valuation services, and company information pages.

## Features

- **User Authentication**: Login, registration, and password reset with email verification
- **Navigation**: Home, About Us, Our Team, and Valuation pages
- **Protected Valuation**: Access to valuation services requires user login
- **Email Integration**: Gmail SMTP for password reset emails
- **Responsive Design**: Modern, mobile-friendly interface with Bootstrap 5

## Project Structure

```
spiral_engineering/
├── spiral_consultancy/          # Main Django project
│   ├── settings.py              # Project settings
│   ├── urls.py                  # Main URL configuration
│   └── wsgi.py                  # WSGI configuration
├── accounts/                    # User authentication app
│   ├── forms.py                 # Custom forms
│   ├── views.py                 # Authentication views
│   ├── urls.py                  # Authentication URLs
│   └── templates/accounts/      # Authentication templates
├── core/                        # Main application
│   ├── views.py                 # Core views
│   ├── urls.py                  # Core URLs
│   └── templates/core/          # Core templates
├── static/                      # Static files
├── media/                       # Media files
├── venv/                        # Virtual environment
├── requirements.txt             # Python dependencies
└── .env                         # Environment variables
```

## Setup Instructions

### 1. Clone and Setup Environment

```bash
# Navigate to project directory
cd spiral_engineering

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate  # On Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration

Create a `.env` file in the project root with your Gmail credentials:

```env
EMAIL_HOST_USER=your-gmail-address@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

**Important**: For Gmail, you need to:
1. Enable 2-factor authentication on your Gmail account
2. Generate an App Password from Google Account settings
3. Use the App Password (not your regular password) in the `.env` file

### 3. Database Setup

```bash
# Run migrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser
```

### 4. Run the Development Server

```bash
python manage.py runserver
```

The application will be available at `http://127.0.0.1:8000/`

## URL Structure

- `/` - Home page
- `/about/` - About Us page
- `/team/` - Our Team page
- `/valuation/` - Valuation services (requires login)
- `/accounts/login/` - User login
- `/accounts/signup/` - User registration
- `/accounts/logout/` - User logout
- `/accounts/password_reset/` - Password reset
- `/admin/` - Django admin panel

## Key Features Explained

### Authentication System
- Custom registration form with email validation
- Password reset with email verification
- Login/logout functionality
- Protected pages requiring authentication

### Valuation Services
- Access restricted to authenticated users
- Multiple valuation types (Real Estate, Machinery, Business, Land)
- Request form for valuation services
- Pricing information display

### Responsive Design
- Bootstrap 5 for responsive layout
- Custom CSS with gradient styling
- Mobile-friendly navigation
- Professional appearance

## Development Notes

### Custom Components
- **Custom User Creation Form**: Includes email validation
- **Password Reset**: Custom email templates and validation
- **Protected Views**: Valuation page requires login using `LoginRequiredMixin`

### Styling
- Modern gradient design with purple/blue theme
- Bootstrap 5 components
- Font Awesome icons
- Responsive card layouts

### Email Configuration
- Gmail SMTP integration
- Environment variable configuration
- Custom email templates for password reset

## Testing

1. Register a new user account
2. Test login/logout functionality
3. Try accessing valuation page without login (should redirect)
4. Test password reset functionality
5. Verify email sending (requires proper Gmail configuration)

## Production Deployment

For production deployment, consider:

1. Set `DEBUG = False` in settings.py
2. Configure `ALLOWED_HOSTS`
3. Use environment variables for sensitive data
4. Set up proper static files serving
5. Configure production database (PostgreSQL recommended)
6. Set up HTTPS
7. Configure proper email backend

## Dependencies

- Django 5.2.8
- django-crispy-forms 2.3
- crispy-bootstrap5 0.7
- python-decouple 3.8

## Support

For any issues or questions, please contact the development team.

---

**Spiral Engineering & Educational Consultancy Pvt. Ltd.**
*Engineering Excellence, Educational Innovation*
