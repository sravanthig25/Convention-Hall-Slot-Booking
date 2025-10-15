-- Convention Hall Management System Database Schema

-- Users table for authentication and profile management
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL, -- In production, this should be hashed
    role ENUM('user', 'owner') DEFAULT 'user',
    phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Halls table for convention hall information
CREATE TABLE IF NOT EXISTS halls (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    location VARCHAR(100) NOT NULL,
    capacity INTEGER NOT NULL,
    price_per_hour DECIMAL(10,2) NOT NULL,
    rating DECIMAL(3,2) DEFAULT 0.0,
    owner_id INTEGER NOT NULL,
    image_url TEXT,
    description TEXT,
    amenities TEXT, -- JSON string of amenities
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Bookings table for hall reservations
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    hall_id INTEGER NOT NULL,
    booking_date DATE NOT NULL,
    start_time TIME,
    end_time TIME,
    status ENUM('waiting_list', 'confirmed', 'cancelled', 'rejected') DEFAULT 'waiting_list',
    amount DECIMAL(10,2) NOT NULL,
    special_requirements TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (hall_id) REFERENCES halls(id) ON DELETE CASCADE
);

-- Login history table for tracking user logins
CREATE TABLE IF NOT EXISTS login_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ip_address VARCHAR(45),
    user_agent TEXT,
    success BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Password reset tokens table
CREATE TABLE IF NOT EXISTS password_reset_tokens (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    token VARCHAR(255) UNIQUE NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    used BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Notifications table for user notifications
CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    type ENUM('info', 'success', 'warning', 'error') DEFAULT 'info',
    read_status BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Insert sample data
INSERT INTO users (name, email, password, role, phone) VALUES
('Deepika Owner', 'deepika@owner.com', 'password123', 'owner', '9876543210'),
('John User', 'john@user.com', 'password123', 'user', '9876543211'),
('Admin User', 'admin@admin.com', 'admin123', 'owner', '9876543212');

INSERT INTO halls (name, location, capacity, price_per_hour, rating, owner_id, image_url, description) VALUES
('Grand Palace', 'Hyderabad', 500, 5000.00, 4.5, 1, 'https://images.unsplash.com/photo-1519167758481-687dd57d44a4?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80', 'Luxurious convention hall with modern amenities'),
('Royal Banquet', 'Bangalore', 400, 4000.00, 4.8, 1, 'https://images.unsplash.com/photo-1560439514-40e5e837f554?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80', 'Elegant banquet hall perfect for weddings'),
('Elite Convention', 'Chennai', 600, 6000.00, 4.2, 2, 'https://images.unsplash.com/photo-1497366216548-37526070297c?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80', 'State-of-the-art convention center'),
('City View Hall', 'Mumbai', 300, 3500.00, 4.0, 2, 'https://images.unsplash.com/photo-1517457373958-b7f452f1933e?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80', 'Modern hall with city skyline view');

INSERT INTO bookings (user_id, hall_id, booking_date, status, amount, special_requirements) VALUES
(2, 1, '2025-09-15', 'confirmed', 5000.00, 'Need sound system'),
(2, 2, '2025-10-05', 'confirmed', 4000.00, 'Vegetarian catering required'),
(2, 1, '2025-11-20', 'cancelled', 5000.00, 'Event postponed'),
(2, 3, '2025-12-01', 'confirmed', 6000.00, 'Corporate event'),
(2, 2, '2025-12-10', 'waiting_list', 4000.00, 'Wedding ceremony');

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_halls_owner ON halls(owner_id);
CREATE INDEX IF NOT EXISTS idx_bookings_user ON bookings(user_id);
CREATE INDEX IF NOT EXISTS idx_bookings_hall ON bookings(hall_id);
CREATE INDEX IF NOT EXISTS idx_bookings_date ON bookings(booking_date);
CREATE INDEX IF NOT EXISTS idx_bookings_status ON bookings(status);
CREATE INDEX IF NOT EXISTS idx_login_history_user ON login_history(user_id);
CREATE INDEX IF NOT EXISTS idx_notifications_user ON notifications(user_id);
