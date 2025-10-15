# Convention Hall Management System - Backend

This is the Python Flask backend for the Convention Hall Management System.

## Features

- **User Authentication**: Registration, login, logout, password reset
- **Profile Management**: Update profile, change password
- **Hall Management**: Create, view, and manage convention halls
- **Booking System**: Create bookings, approve/reject requests, cancel bookings
- **Statistics**: Login history, booking statistics, revenue tracking
- **Notifications**: Real-time notifications for booking updates
- **Database**: SQLite database with comprehensive schema

## Database Schema

### Tables

1. **users** - User accounts and profiles
2. **halls** - Convention hall information
3. **bookings** - Hall reservations and booking requests
4. **login_history** - User login tracking
5. **password_reset_tokens** - Password reset functionality
6. **notifications** - User notifications

### Key Features

- **Unique email-password pairs**: Each user has a unique email with their own password
- **Role-based access**: Users can be 'user' or 'owner'
- **Booking status tracking**: waiting_list, confirmed, cancelled, rejected
- **Login history**: Track all login attempts with IP and user agent
- **Password reset**: Secure token-based password reset
- **Notifications**: Real-time updates for booking status changes

## Setup Instructions

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Initialize Database

```bash
python init_db.py
```

This will create the database with sample data including:
- 5 sample users (owners and regular users)
- 6 sample halls with different locations and amenities
- 8 sample bookings with various statuses
- Login history and notifications

### 3. Run the Server

```bash
python app.py
```

The server will start on `http://localhost:5000`

## API Endpoints

### Authentication
- `POST /api/register` - User registration
- `POST /api/login` - User login
- `POST /api/logout` - User logout
- `POST /api/forgot-password` - Request password reset
- `POST /api/reset-password` - Reset password with token

### Profile Management
- `GET /api/profile` - Get user profile
- `PUT /api/profile` - Update user profile
- `POST /api/change-password` - Change password

### Hall Management
- `GET /api/halls` - Get all halls
- `POST /api/halls` - Create new hall (owner only)

### Booking Management
- `GET /api/bookings` - Get user's bookings or owner's hall bookings
- `POST /api/bookings` - Create new booking request
- `PUT /api/bookings/<id>/status` - Update booking status (owner only)
- `DELETE /api/bookings/<id>` - Cancel booking

### Statistics
- `GET /api/stats/login-history` - Get user's login history
- `GET /api/stats/bookings` - Get booking statistics

### Notifications
- `GET /api/notifications` - Get user notifications
- `PUT /api/notifications/<id>/read` - Mark notification as read

## Sample Data

The database comes with sample data:

### Users
- **deepika@owner.com** / password123 (Owner)
- **john@user.com** / password123 (User)
- **admin@admin.com** / password123 (Owner)
- **sarah@user.com** / password123 (User)
- **mike@owner.com** / password123 (Owner)

### Halls
- Grand Palace (Hyderabad) - 500 capacity, ₹5000/hr
- Royal Banquet (Bangalore) - 400 capacity, ₹4000/hr
- Elite Convention (Chennai) - 600 capacity, ₹6000/hr
- City View Hall (Mumbai) - 300 capacity, ₹3500/hr
- Garden Pavilion (Delhi) - 350 capacity, ₹4500/hr
- Crystal Ballroom (Pune) - 450 capacity, ₹5500/hr

### Booking Statuses
- **waiting_list**: New booking requests awaiting owner approval
- **confirmed**: Approved bookings
- **cancelled**: Cancelled bookings
- **rejected**: Rejected by owner

## Security Features

- Password hashing using Werkzeug
- Session-based authentication
- Token-based password reset
- Input validation and sanitization
- CORS enabled for frontend integration

## Database Queries

### Get all bookings with status counts:
```sql
SELECT 
    status,
    COUNT(*) as count
FROM bookings 
GROUP BY status;
```

### Get user login history:
```sql
SELECT 
    u.name,
    lh.login_time,
    lh.ip_address,
    lh.success
FROM login_history lh
JOIN users u ON lh.user_id = u.id
WHERE u.id = ?
ORDER BY lh.login_time DESC;
```

### Get owner's revenue:
```sql
SELECT 
    SUM(amount) as total_revenue
FROM bookings b
JOIN halls h ON b.hall_id = h.id
WHERE h.owner_id = ? AND b.status = 'confirmed';
```

## Development

To add new features:

1. Update the database models in `app.py`
2. Add new API endpoints
3. Update the database schema in `init_db.py`
4. Test with the frontend

## Production Deployment

For production deployment:

1. Change the secret key in `app.py`
2. Use a production database (PostgreSQL/MySQL)
3. Set up proper environment variables
4. Use a production WSGI server (Gunicorn)
5. Set up SSL/HTTPS
6. Implement proper logging and monitoring
