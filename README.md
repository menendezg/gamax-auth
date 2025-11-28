# Gamax Auth

A multi-tenant authentication API built with Django REST Framework and JWT authentication. This project provides a secure, application-level authentication system where multiple applications can register users and issue JWT tokens.

## Features

- **Multi-Tenant Architecture**: Support for multiple applications with isolated user management
- **JWT Authentication**: Secure token-based authentication with access and refresh tokens
- **Application Security**: Client ID and Origin header validation for API requests
- **User Management**: User registration and linking to applications
- **Automatic Token Rotation**: Refresh token rotation for enhanced security (NextAuth compatible)
- **Comprehensive Test Coverage**: Unit tests for models, views, and API endpoints

## Tech Stack

- **Django 5.2.8**: Web framework
- **Django REST Framework**: REST API development
- **djangorestframework-simplejwt**: JWT authentication
- **SQLite3**: Database (development)
- **Python 3.x**: Programming language

## Project Structure

```
gamax-auth/
├── core/                          # Main application
│   ├── models.py                  # Database models (Application, User)
│   ├── views.py                   # API views
│   ├── serializers.py             # DRF serializers
│   ├── middleware.py              # Custom security middleware
│   ├── tests.py                   # Comprehensive test suite
│   └── migrations/                # Database migrations
├── platform_api/                  # Project configuration
│   ├── settings.py                # Django settings
│   ├── urls.py                    # URL routing
│   ├── wsgi.py                    # WSGI application
│   └── asgi.py                    # ASGI application
├── manage.py                      # Django management script
├── db.sqlite3                     # SQLite database
└── README.md                      # This file
```

## Models

### Application
Represents a registered application/client with the following fields:
- `name`: Application name
- `client_id`: Unique UUID identifier (sent by frontend in headers)
- `api_key`: Secret key for server-to-server authentication
- `allowed_origins`: Comma-separated list of allowed domains
- `is_active`: Whether the application is active
- `users`: Many-to-many relationship with User model

### User
Extended Django User model with:
- `country_id`: Optional country identifier
- `apps`: Many-to-many relationship linking users to applications

## API Endpoints

### Debug Endpoint
```
GET /api/debug/
```
Returns application information if valid credentials are provided.

**Headers Required:**
- `X-Client-ID`: Application's UUID client ID
- `Origin`: Requesting origin

**Response (200):**
```json
{
  "message": "Connection successful!",
  "app_name": "Test App",
  "app_id": "uuid-here"
}
```

### User Registration
```
POST /api/register/
```
Register a new user and link them to the application making the request.

**Headers Required:**
- `X-Client-ID`: Application's UUID client ID
- `Origin`: Requesting origin

**Request Body:**
```json
{
  "username": "testuser",
  "email": "user@example.com",
  "password": "secure-password",
  "first_name": "John",
  "last_name": "Doe",
  "country_id": "US"
}
```

**Response (201):**
```json
{
  "message": "User registered successfully.",
  "user": {
    "username": "testuser",
    "id": 1
  },
  "linked_app": "Test App",
  "username": "testuser"
}
```

### JWT Login
```
POST /api/auth/login/
```
Authenticate user and obtain JWT tokens.

**Headers Required:**
- `X-Client-ID`: Application's UUID client ID
- `Origin`: Requesting origin

**Request Body:**
```json
{
  "username": "testuser",
  "password": "secure-password"
}
```

**Response (200):**
```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user_id": 1,
  "user_name": "testuser",
  "app_name": "Test App"
}
```

### Token Refresh
```
POST /api/auth/refresh/
```
Obtain a new access token using a refresh token.

**Headers Required:**
- `X-Client-ID`: Application's UUID client ID
- `Origin`: Requesting origin

**Request Body:**
```json
{
  "refresh": "refresh-token-here"
}
```

**Response (200):**
```json
{
  "access": "new-access-token",
  "refresh": "new-refresh-token"
}
```

## Security Features

### Application Security Middleware
- Validates `X-Client-ID` and `Origin` headers on all requests (except `/admin/`)
- Returns `401` if headers are missing
- Returns `403` if application doesn't exist or is inactive

### JWT Configuration
- **Access Token Lifetime**: 60 minutes
- **Refresh Token Lifetime**: 7 days
- **Refresh Token Rotation**: Enabled (new token on each refresh)
- **Blacklist After Rotation**: Enabled (old tokens are blacklisted)

## Getting Started

### Prerequisites
- Python 3.8+
- pip or poetry

### Installation

1. Clone the repository:
```bash
git clone https://github.com/menendezg/gamax-auth.git
cd gamax-auth
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install django djangorestframework djangorestframework-simplejwt
```

4. Run migrations:
```bash
python manage.py migrate
```

5. Create a superuser (optional):
```bash
python manage.py createsuperuser
```

6. Start the development server:
```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/`

## Testing

Run the comprehensive test suite:

```bash
# Run all tests
python manage.py test

# Run specific test class
python manage.py test core.tests.ApplicationModelTest

# Run specific test with verbose output
python manage.py test core.tests.LoginJWTAPITest.test_login_success_and_get_jwt -v 2

# Run with coverage
coverage run --source='.' manage.py test
coverage report
```

### Test Coverage
- **ApplicationModelTest**: Model creation, updates, deletion, and uniqueness constraints
- **ApplicationAPITest**: Debug endpoint security and validation
- **LoginJWTAPITest**: User authentication, JWT token generation, refresh, and access

## Usage Example

### Frontend Integration (JavaScript/Fetch)

```javascript
// 1. Register a user
const registerResponse = await fetch('http://localhost:8000/api/register/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'X-Client-ID': 'your-client-id-uuid',
    'Origin': 'http://localhost:3000'
  },
  body: JSON.stringify({
    username: 'newuser',
    email: 'user@example.com',
    password: 'secure-password',
    first_name: 'John',
    last_name: 'Doe'
  })
});

// 2. Login and get tokens
const loginResponse = await fetch('http://localhost:8000/api/auth/login/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'X-Client-ID': 'your-client-id-uuid',
    'Origin': 'http://localhost:3000'
  },
  body: JSON.stringify({
    username: 'newuser',
    password: 'secure-password'
  })
});

const tokens = await loginResponse.json();
const accessToken = tokens.access;

// 3. Use access token for protected requests
const protectedResponse = await fetch('http://localhost:8000/api/debug/', {
  headers: {
    'Authorization': `Bearer ${accessToken}`,
    'X-Client-ID': 'your-client-id-uuid',
    'Origin': 'http://localhost:3000'
  }
});

// 4. Refresh token when access token expires
const refreshResponse = await fetch('http://localhost:8000/api/auth/refresh/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'X-Client-ID': 'your-client-id-uuid',
    'Origin': 'http://localhost:3000'
  },
  body: JSON.stringify({
    refresh: tokens.refresh
  })
});

const newTokens = await refreshResponse.json();
```

## Admin Interface

Access the Django admin interface at `http://localhost:8000/admin/`

Create an admin user:
```bash
python manage.py createsuperuser
```

From the admin, you can:
- Create and manage applications
- Create and manage users
- Link users to applications

## Environment Variables (Production)

Create a `.env` file for sensitive settings:

```env
SECRET_KEY=your-secret-key-here
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DATABASE_URL=postgresql://user:password@localhost:5432/gamax_auth
```

## Production Deployment

For production deployment:

1. Set `DEBUG = False` in settings
2. Update `ALLOWED_HOSTS` with your domain
3. Change database from SQLite to PostgreSQL
4. Use a production WSGI server (Gunicorn, uWSGI)
5. Enable HTTPS/SSL
6. Set environment variables for sensitive data
7. Use a reverse proxy (Nginx)
8. Enable CORS if needed

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is open source and available under the MIT License.

## Support

For questions or issues, please open a GitHub issue or contact the maintainers.
