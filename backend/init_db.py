#!/usr/bin/env python3
"""
Database initialization script for Convention Hall Management System
Run this script to create the database and populate it with sample data
"""

import sqlite3
import os
from datetime import datetime, timedelta

def init_database():
    """Initialize the database with schema and sample data"""
    
    # Create database directory if it doesn't exist
    db_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(db_dir, 'convention_hall.db')
    
    # Remove existing database if it exists
    if os.path.exists(db_path):
        os.remove(db_path)
        print("Removed existing database")
    
    # Connect to database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Create tables
        print("Creating database tables...")
        
        # Users table
        cursor.execute('''
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                role VARCHAR(20) DEFAULT 'user',
                phone VARCHAR(20),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Halls table
        cursor.execute('''
            CREATE TABLE halls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name VARCHAR(100) NOT NULL,
                location VARCHAR(100) NOT NULL,
                capacity INTEGER NOT NULL,
                price_per_hour DECIMAL(10,2) NOT NULL,
                rating DECIMAL(3,2) DEFAULT 0.0,
                owner_id INTEGER NOT NULL,
                image_url TEXT,
                description TEXT,
                amenities TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # Bookings table
        cursor.execute('''
            CREATE TABLE bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                hall_id INTEGER NOT NULL,
                booking_date DATE NOT NULL,
                start_time TIME,
                end_time TIME,
                status VARCHAR(20) DEFAULT 'waiting_list',
                amount DECIMAL(10,2) NOT NULL,
                special_requirements TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (hall_id) REFERENCES halls(id) ON DELETE CASCADE
            )
        ''')
        
        # Login history table
        cursor.execute('''
            CREATE TABLE login_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ip_address VARCHAR(45),
                user_agent TEXT,
                success BOOLEAN DEFAULT TRUE,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # Password reset tokens table
        cursor.execute('''
            CREATE TABLE password_reset_tokens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                token VARCHAR(255) UNIQUE NOT NULL,
                expires_at TIMESTAMP NOT NULL,
                used BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # Notifications table
        cursor.execute('''
            CREATE TABLE notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title VARCHAR(200) NOT NULL,
                message TEXT NOT NULL,
                type VARCHAR(20) DEFAULT 'info',
                read_status BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # Create indexes
        print("Creating indexes...")
        indexes = [
            "CREATE INDEX idx_users_email ON users(email)",
            "CREATE INDEX idx_halls_owner ON halls(owner_id)",
            "CREATE INDEX idx_bookings_user ON bookings(user_id)",
            "CREATE INDEX idx_bookings_hall ON bookings(hall_id)",
            "CREATE INDEX idx_bookings_date ON bookings(booking_date)",
            "CREATE INDEX idx_bookings_status ON bookings(status)",
            "CREATE INDEX idx_login_history_user ON login_history(user_id)",
            "CREATE INDEX idx_notifications_user ON notifications(user_id)"
        ]
        
        for index in indexes:
            cursor.execute(index)
        
        # Insert sample data
        print("Inserting sample data...")
        
        # Sample users (passwords are hashed versions of 'password123')
        users_data = [
            ('Deepika Owner', 'deepika@owner.com', 'scrypt:32768:8:1$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4/LewdBPj4', 'owner', '9876543210'),
            ('John User', 'john@user.com', 'scrypt:32768:8:1$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4/LewdBPj4', 'user', '9876543211'),
            ('Admin User', 'admin@admin.com', 'scrypt:32768:8:1$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4/LewdBPj4', 'owner', '9876543212'),
            ('Sarah Johnson', 'sarah@user.com', 'scrypt:32768:8:1$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4/LewdBPj4', 'user', '9876543213'),
            ('Mike Wilson', 'mike@owner.com', 'scrypt:32768:8:1$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4/LewdBPj4', 'owner', '9876543214')
        ]
        
        cursor.executemany('''
            INSERT INTO users (name, email, password, role, phone)
            VALUES (?, ?, ?, ?, ?)
        ''', users_data)
        
        # Sample halls
        halls_data = [
            ('Grand Palace', 'Hyderabad', 500, 5000.00, 4.5, 1, 
             'https://images.unsplash.com/photo-1519167758481-687dd57d44a4?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80', 
             'Luxurious convention hall with modern amenities', 
             '["AC", "Sound System", "Projector", "Parking", "Catering"]'),
            ('Royal Banquet', 'Bangalore', 400, 4000.00, 4.8, 1, 
             'https://images.unsplash.com/photo-1560439514-40e5e837f554?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80', 
             'Elegant banquet hall perfect for weddings', 
             '["AC", "Sound System", "Dance Floor", "Parking", "Catering", "Decoration"]'),
            ('Elite Convention', 'Chennai', 600, 6000.00, 4.2, 2, 
             'https://images.unsplash.com/photo-1497366216548-37526070297c?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80', 
             'State-of-the-art convention center', 
             '["AC", "Sound System", "Projector", "WiFi", "Parking", "Catering"]'),
            ('City View Hall', 'Mumbai', 300, 3500.00, 4.0, 2, 
             'https://images.unsplash.com/photo-1517457373958-b7f452f1933e?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80', 
             'Modern hall with city skyline view', 
             '["AC", "Sound System", "Parking", "Catering"]'),
            ('Garden Pavilion', 'Delhi', 350, 4500.00, 4.3, 5, 
             'https://images.unsplash.com/photo-1566073771259-6a8506099945?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80', 
             'Beautiful outdoor pavilion with garden setting', 
             '["Garden View", "Sound System", "Parking", "Catering", "Decoration"]'),
            ('Crystal Ballroom', 'Pune', 450, 5500.00, 4.6, 5, 
             'https://images.unsplash.com/photo-1511795409834-ef04bbd61622?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80', 
             'Elegant ballroom with crystal chandeliers', 
             '["AC", "Sound System", "Dance Floor", "Parking", "Catering", "Lighting"]')
        ]
        
        cursor.executemany('''
            INSERT INTO halls (name, location, capacity, price_per_hour, rating, owner_id, image_url, description, amenities)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', halls_data)
        
        # Sample bookings
        bookings_data = [
            (2, 1, '2025-09-15', '10:00', '18:00', 'confirmed', 5000.00, 'Need sound system and projector'),
            (2, 2, '2025-10-05', '09:00', '22:00', 'confirmed', 4000.00, 'Wedding ceremony - vegetarian catering required'),
            (2, 1, '2025-11-20', '14:00', '20:00', 'cancelled', 5000.00, 'Event postponed to next month'),
            (2, 3, '2025-12-01', '09:00', '17:00', 'confirmed', 6000.00, 'Corporate annual meeting'),
            (2, 2, '2025-12-10', '10:00', '23:00', 'waiting_list', 4000.00, 'Wedding reception'),
            (4, 1, '2025-12-25', '11:00', '19:00', 'waiting_list', 5000.00, 'Christmas party'),
            (4, 5, '2025-11-30', '16:00', '22:00', 'confirmed', 4500.00, 'Birthday celebration'),
            (2, 6, '2025-10-20', '18:00', '23:00', 'confirmed', 5500.00, 'Anniversary dinner')
        ]
        
        cursor.executemany('''
            INSERT INTO bookings (user_id, hall_id, booking_date, start_time, end_time, status, amount, special_requirements)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', bookings_data)
        
        # Sample login history
        login_history_data = [
            (1, '2025-01-15 09:30:00', '192.168.1.100', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36', True),
            (2, '2025-01-15 10:15:00', '192.168.1.101', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36', True),
            (2, '2025-01-14 14:20:00', '192.168.1.101', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36', True),
            (3, '2025-01-15 11:00:00', '192.168.1.102', 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36', True),
            (4, '2025-01-15 12:30:00', '192.168.1.103', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36', True),
            (5, '2025-01-15 13:45:00', '192.168.1.104', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36', True)
        ]
        
        cursor.executemany('''
            INSERT INTO login_history (user_id, login_time, ip_address, user_agent, success)
            VALUES (?, ?, ?, ?, ?)
        ''', login_history_data)
        
        # Sample notifications
        notifications_data = [
            (1, 'New Booking Request', 'New booking request for Grand Palace on 2025-12-25', 'info'),
            (2, 'Booking Confirmed', 'Your booking for Royal Banquet on 2025-10-05 has been confirmed', 'success'),
            (2, 'Booking Status Update', 'Your booking for Grand Palace on 2025-11-20 has been cancelled', 'warning'),
            (1, 'Payment Reminder', 'Payment due for Grand Palace booking on 2025-09-15', 'warning'),
            (4, 'Booking Confirmed', 'Your booking for Garden Pavilion on 2025-11-30 has been confirmed', 'success'),
            (5, 'New Booking Request', 'New booking request for Crystal Ballroom on 2025-10-20', 'info')
        ]
        
        cursor.executemany('''
            INSERT INTO notifications (user_id, title, message, type)
            VALUES (?, ?, ?, ?)
        ''', notifications_data)
        
        # Commit all changes
        conn.commit()
        print("Database initialized successfully!")
        print(f"Database file created at: {db_path}")
        
        # Print summary
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM halls")
        hall_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM bookings")
        booking_count = cursor.fetchone()[0]
        
        print(f"\nSummary:")
        print(f"- Users: {user_count}")
        print(f"- Halls: {hall_count}")
        print(f"- Bookings: {booking_count}")
        
        print(f"\nSample login credentials:")
        print(f"- Owner: deepika@owner.com / password123")
        print(f"- User: john@user.com / password123")
        print(f"- Admin: admin@admin.com / password123")
        
    except Exception as e:
        print(f"Error initializing database: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    init_database()
