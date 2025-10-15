# Database Checking Guide

This guide shows you multiple ways to check and interact with the Convention Hall Management System database.

## 🗄️ Database Location

The database file is located at: `convention_hall/backend/convention_hall.db`

## 📋 Methods to Check the Database

### 1. **Command Line Tool** (Recommended)

Use the comprehensive database manager script:

```bash
cd backend
python check_database.py
```

#### Available Commands:

```bash
# Show database statistics and enter interactive mode
python check_database.py

# View specific data
python check_database.py users
python check_database.py halls
python check_database.py bookings
python check_database.py bookings waiting_list
python check_database.py logins
python check_database.py notifications
python check_database.py stats

# Interactive mode
python check_database.py interactive
```

#### Interactive Mode Commands:
- `users` - View all users
- `halls` - View all halls  
- `bookings` - View all bookings
- `bookings <status>` - View bookings by status
- `logins` - View login history
- `notifications` - View notifications
- `stats` - View database statistics
- `query <sql>` - Run custom SQL query
- `exit` - Exit interactive mode

### 2. **Web Browser Interface**

Launch the web-based database browser:

```bash
cd backend
python db_browser.py
```

Then open your browser and go to: `http://localhost:5001`

#### Features:
- 📊 Database overview with statistics
- 👥 View users table
- 🏛️ View halls table
- 📅 View bookings table
- 🔐 View login history
- 🔔 View notifications
- 🔍 Execute custom SELECT queries
- 📈 Detailed statistics

### 3. **SQLite Command Line**

Direct SQLite access:

```bash
cd backend
sqlite3 convention_hall.db
```

#### Useful SQLite Commands:
```sql
-- Show all tables
.tables

-- Show table structure
.schema users
.schema halls
.schema bookings

-- View data
SELECT * FROM users;
SELECT * FROM halls;
SELECT * FROM bookings;

-- Count records
SELECT COUNT(*) FROM users;
SELECT COUNT(*) FROM halls;
SELECT COUNT(*) FROM bookings;

-- Exit SQLite
.quit
```

### 4. **Python Script**

Create your own Python script:

```python
import sqlite3
import os

# Connect to database
db_path = os.path.join('backend', 'convention_hall.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Execute queries
cursor.execute("SELECT * FROM users")
users = cursor.fetchall()
print(users)

# Close connection
conn.close()
```

## 📊 Common Database Queries

### User Queries
```sql
-- Get all users
SELECT * FROM users;

-- Get users by role
SELECT * FROM users WHERE role = 'owner';
SELECT * FROM users WHERE role = 'user';

-- Get user login count
SELECT u.name, COUNT(lh.id) as login_count
FROM users u
LEFT JOIN login_history lh ON u.id = lh.user_id
GROUP BY u.id, u.name;
```

### Hall Queries
```sql
-- Get all halls with owner names
SELECT h.*, u.name as owner_name
FROM halls h
JOIN users u ON h.owner_id = u.id;

-- Get halls by location
SELECT * FROM halls WHERE location = 'Hyderabad';

-- Get average rating by location
SELECT location, AVG(rating) as avg_rating
FROM halls
GROUP BY location;
```

### Booking Queries
```sql
-- Get all bookings with user and hall names
SELECT b.*, u.name as user_name, h.name as hall_name
FROM bookings b
JOIN users u ON b.user_id = u.id
JOIN halls h ON b.hall_id = h.id;

-- Get bookings by status
SELECT status, COUNT(*) as count
FROM bookings
GROUP BY status;

-- Get revenue by hall
SELECT h.name, SUM(b.amount) as total_revenue
FROM bookings b
JOIN halls h ON b.hall_id = h.id
WHERE b.status = 'confirmed'
GROUP BY h.id, h.name
ORDER BY total_revenue DESC;

-- Get bookings for a specific date
SELECT * FROM bookings WHERE booking_date = '2025-09-15';
```

### Statistics Queries
```sql
-- Overall statistics
SELECT 
    (SELECT COUNT(*) FROM users) as total_users,
    (SELECT COUNT(*) FROM halls) as total_halls,
    (SELECT COUNT(*) FROM bookings) as total_bookings,
    (SELECT SUM(amount) FROM bookings WHERE status = 'confirmed') as total_revenue;

-- Monthly booking trends
SELECT 
    strftime('%Y-%m', booking_date) as month,
    COUNT(*) as booking_count,
    SUM(amount) as revenue
FROM bookings
WHERE status = 'confirmed'
GROUP BY month
ORDER BY month;
```

## 🔍 Database Schema Overview

### Tables and Relationships

```
users (1) -----> (many) halls
users (1) -----> (many) bookings
users (1) -----> (many) login_history
users (1) -----> (many) notifications
users (1) -----> (many) password_reset_tokens

halls (1) -----> (many) bookings
```

### Key Fields

**users table:**
- `id` - Primary key
- `email` - Unique email address
- `role` - 'user' or 'owner'
- `password` - Hashed password

**halls table:**
- `id` - Primary key
- `owner_id` - Foreign key to users
- `price_per_hour` - Hall rental rate
- `rating` - Average rating

**bookings table:**
- `id` - Primary key
- `user_id` - Foreign key to users
- `hall_id` - Foreign key to halls
- `status` - 'waiting_list', 'confirmed', 'cancelled', 'rejected'
- `amount` - Booking amount

## 🚨 Troubleshooting

### Database Not Found
```bash
# Initialize database
python init_db.py
```

### Permission Errors
```bash
# Make scripts executable (Linux/Mac)
chmod +x check_database.py
chmod +x db_browser.py
```

### Port Already in Use
```bash
# Kill process using port 5001
lsof -ti:5001 | xargs kill -9
```

### SQLite Not Installed
```bash
# Install SQLite (Ubuntu/Debian)
sudo apt-get install sqlite3

# Install SQLite (macOS)
brew install sqlite3

# Install SQLite (Windows)
# Download from https://sqlite.org/download.html
```

## 📱 Sample Data

The database comes with sample data:

### Users
- **deepika@owner.com** / password123 (Owner)
- **john@user.com** / password123 (User)
- **admin@admin.com** / password123 (Owner)

### Halls
- Grand Palace (Hyderabad) - ₹5000/hr
- Royal Banquet (Bangalore) - ₹4000/hr
- Elite Convention (Chennai) - ₹6000/hr

### Bookings
- Various statuses: confirmed, waiting_list, cancelled
- Different dates and amounts
- Associated with users and halls

## 🔧 Maintenance

### Backup Database
```bash
cp convention_hall.db convention_hall_backup_$(date +%Y%m%d).db
```

### Reset Database
```bash
rm convention_hall.db
python init_db.py
```

### Update Database Schema
1. Modify `database_schema.sql`
2. Update `init_db.py`
3. Recreate database: `python init_db.py`

## 📞 Support

If you encounter issues:
1. Check the error messages
2. Verify database file exists
3. Ensure all dependencies are installed
4. Check file permissions
5. Review the logs for detailed error information
