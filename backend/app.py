from flask import Flask, request, jsonify, session
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import sqlite3
import os
import secrets
import hashlib
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///convention_hall.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
CORS(app)

# Database Models
class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='user')
    phone = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    halls = db.relationship('Hall', backref='owner', lazy=True)
    bookings = db.relationship('Booking', backref='user', lazy=True)
    login_history = db.relationship('LoginHistory', backref='user', lazy=True)
    notifications = db.relationship('Notification', backref='user', lazy=True)

class Hall(db.Model):
    __tablename__ = 'halls'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    price_per_hour = db.Column(db.Numeric(10, 2), nullable=False)
    rating = db.Column(db.Numeric(3, 2), default=0.0)
    owner_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    image_url = db.Column(db.Text)
    description = db.Column(db.Text)
    amenities = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    bookings = db.relationship('Booking', backref='hall', lazy=True)

class Booking(db.Model):
    __tablename__ = 'bookings'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    hall_id = db.Column(db.Integer, db.ForeignKey('halls.id'), nullable=False)
    booking_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time)
    end_time = db.Column(db.Time)
    status = db.Column(db.String(20), default='waiting_list')
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    special_requirements = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class LoginHistory(db.Model):
    __tablename__ = 'login_history'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    login_time = db.Column(db.DateTime, default=datetime.utcnow)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    success = db.Column(db.Boolean, default=True)

class PasswordResetToken(db.Model):
    __tablename__ = 'password_reset_tokens'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    token = db.Column(db.String(255), unique=True, nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    used = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Notification(db.Model):
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    type = db.Column(db.String(20), default='info')
    read_status = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Authentication decorator
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
        
        try:
            # In a real app, you'd verify the JWT token here
            # For now, we'll use session-based auth
            if 'user_id' not in session:
                return jsonify({'message': 'Invalid token'}), 401
        except:
            return jsonify({'message': 'Invalid token'}), 401
        
        return f(*args, **kwargs)
    return decorated

# Helper functions
def log_login_attempt(user_id, ip_address, user_agent, success=True):
    login_log = LoginHistory(
        user_id=user_id,
        ip_address=ip_address,
        user_agent=user_agent,
        success=success
    )
    db.session.add(login_log)
    db.session.commit()

def create_notification(user_id, title, message, type='info'):
    notification = Notification(
        user_id=user_id,
        title=title,
        message=message,
        type=type
    )
    db.session.add(notification)
    db.session.commit()

# Authentication Routes
@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        
        # Check if user already exists
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'message': 'User with this email already exists'}), 400
        
        # Create new user
        hashed_password = generate_password_hash(data['password'])
        user = User(
            name=data['name'],
            email=data['email'],
            password=hashed_password,
            role=data.get('role', 'user'),
            phone=data.get('phone')
        )
        
        db.session.add(user)
        db.session.commit()
        
        # Log registration
        log_login_attempt(user.id, request.remote_addr, request.headers.get('User-Agent'), True)
        
        return jsonify({
            'message': 'User registered successfully',
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': user.role
            }
        }), 201
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        user = User.query.filter_by(email=data['email']).first()
        
        if user and check_password_hash(user.password, data['password']):
            # Set session
            session['user_id'] = user.id
            session['user_role'] = user.role
            
            # Log successful login
            log_login_attempt(user.id, request.remote_addr, request.headers.get('User-Agent'), True)
            
            return jsonify({
                'message': 'Login successful',
                'user': {
                    'id': user.id,
                    'name': user.name,
                    'email': user.email,
                    'role': user.role,
                    'phone': user.phone
                }
            }), 200
        else:
            # Log failed login attempt
            if user:
                log_login_attempt(user.id, request.remote_addr, request.headers.get('User-Agent'), False)
            
            return jsonify({'message': 'Invalid email or password'}), 401
            
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@app.route('/api/logout', methods=['POST'])
@token_required
def logout():
    session.clear()
    return jsonify({'message': 'Logged out successfully'}), 200

@app.route('/api/forgot-password', methods=['POST'])
def forgot_password():
    try:
        data = request.get_json()
        user = User.query.filter_by(email=data['email']).first()
        
        if not user:
            return jsonify({'message': 'No account found with this email address'}), 404
        
        # Generate reset token
        token = secrets.token_urlsafe(32)
        expires_at = datetime.utcnow() + timedelta(hours=1)
        
        # Save token
        reset_token = PasswordResetToken(
            user_id=user.id,
            token=token,
            expires_at=expires_at
        )
        db.session.add(reset_token)
        db.session.commit()
        
        # In a real app, you'd send an email here
        return jsonify({
            'message': 'Password reset token generated',
            'token': token  # In production, don't return the token
        }), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@app.route('/api/reset-password', methods=['POST'])
def reset_password():
    try:
        data = request.get_json()
        
        # Find valid token
        reset_token = PasswordResetToken.query.filter_by(
            token=data['token'],
            used=False
        ).first()
        
        if not reset_token or reset_token.expires_at < datetime.utcnow():
            return jsonify({'message': 'Invalid or expired token'}), 400
        
        # Update password
        user = User.query.get(reset_token.user_id)
        user.password = generate_password_hash(data['new_password'])
        user.updated_at = datetime.utcnow()
        
        # Mark token as used
        reset_token.used = True
        
        db.session.commit()
        
        return jsonify({'message': 'Password reset successfully'}), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

# User Profile Routes
@app.route('/api/profile', methods=['GET'])
@token_required
def get_profile():
    try:
        user = User.query.get(session['user_id'])
        return jsonify({
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'role': user.role,
            'phone': user.phone,
            'created_at': user.created_at.isoformat()
        }), 200
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@app.route('/api/profile', methods=['PUT'])
@token_required
def update_profile():
    try:
        data = request.get_json()
        user = User.query.get(session['user_id'])
        
        # Check if email is already taken by another user
        if data.get('email') and data['email'] != user.email:
            existing_user = User.query.filter_by(email=data['email']).first()
            if existing_user:
                return jsonify({'message': 'Email already taken'}), 400
        
        # Update user data
        if 'name' in data:
            user.name = data['name']
        if 'email' in data:
            user.email = data['email']
        if 'phone' in data:
            user.phone = data['phone']
        
        user.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({'message': 'Profile updated successfully'}), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@app.route('/api/change-password', methods=['POST'])
@token_required
def change_password():
    try:
        data = request.get_json()
        user = User.query.get(session['user_id'])
        
        # Verify current password
        if not check_password_hash(user.password, data['current_password']):
            return jsonify({'message': 'Current password is incorrect'}), 400
        
        # Update password
        user.password = generate_password_hash(data['new_password'])
        user.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({'message': 'Password changed successfully'}), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

# Hall Management Routes
@app.route('/api/halls', methods=['GET'])
def get_halls():
    try:
        halls = Hall.query.all()
        return jsonify([{
            'id': hall.id,
            'name': hall.name,
            'location': hall.location,
            'capacity': hall.capacity,
            'price_per_hour': float(hall.price_per_hour),
            'rating': float(hall.rating),
            'owner_id': hall.owner_id,
            'image_url': hall.image_url,
            'description': hall.description,
            'amenities': hall.amenities
        } for hall in halls]), 200
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@app.route('/api/halls', methods=['POST'])
@token_required
def create_hall():
    try:
        data = request.get_json()
        
        hall = Hall(
            name=data['name'],
            location=data['location'],
            capacity=data['capacity'],
            price_per_hour=data['price_per_hour'],
            owner_id=session['user_id'],
            image_url=data.get('image_url'),
            description=data.get('description'),
            amenities=data.get('amenities')
        )
        
        db.session.add(hall)
        db.session.commit()
        
        return jsonify({'message': 'Hall created successfully', 'hall_id': hall.id}), 201
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

# Booking Routes
@app.route('/api/bookings', methods=['GET'])
@token_required
def get_bookings():
    try:
        user_id = session['user_id']
        user_role = session['user_role']
        
        if user_role == 'owner':
            # Get bookings for owner's halls
            owner_halls = Hall.query.filter_by(owner_id=user_id).all()
            hall_ids = [hall.id for hall in owner_halls]
            bookings = Booking.query.filter(Booking.hall_id.in_(hall_ids)).all()
        else:
            # Get user's own bookings
            bookings = Booking.query.filter_by(user_id=user_id).all()
        
        return jsonify([{
            'id': booking.id,
            'user_id': booking.user_id,
            'hall_id': booking.hall_id,
            'hall_name': booking.hall.name,
            'booking_date': booking.booking_date.isoformat(),
            'start_time': booking.start_time.isoformat() if booking.start_time else None,
            'end_time': booking.end_time.isoformat() if booking.end_time else None,
            'status': booking.status,
            'amount': float(booking.amount),
            'special_requirements': booking.special_requirements,
            'created_at': booking.created_at.isoformat()
        } for booking in bookings]), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@app.route('/api/bookings', methods=['POST'])
@token_required
def create_booking():
    try:
        data = request.get_json()
        
        # Check if hall exists
        hall = Hall.query.get(data['hall_id'])
        if not hall:
            return jsonify({'message': 'Hall not found'}), 404
        
        # Check for conflicts
        existing_booking = Booking.query.filter_by(
            hall_id=data['hall_id'],
            booking_date=datetime.strptime(data['booking_date'], '%Y-%m-%d').date(),
            status='confirmed'
        ).first()
        
        if existing_booking:
            return jsonify({'message': 'Hall is already booked on this date'}), 400
        
        booking = Booking(
            user_id=session['user_id'],
            hall_id=data['hall_id'],
            booking_date=datetime.strptime(data['booking_date'], '%Y-%m-%d').date(),
            start_time=datetime.strptime(data['start_time'], '%H:%M').time() if data.get('start_time') else None,
            end_time=datetime.strptime(data['end_time'], '%H:%M').time() if data.get('end_time') else None,
            amount=hall.price_per_hour,
            special_requirements=data.get('special_requirements')
        )
        
        db.session.add(booking)
        db.session.commit()
        
        # Notify hall owner
        create_notification(
            hall.owner_id,
            'New Booking Request',
            f'New booking request for {hall.name} on {booking.booking_date}',
            'info'
        )
        
        return jsonify({'message': 'Booking request submitted', 'booking_id': booking.id}), 201
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@app.route('/api/bookings/<int:booking_id>/status', methods=['PUT'])
@token_required
def update_booking_status():
    try:
        data = request.get_json()
        booking = Booking.query.get(booking_id)
        
        if not booking:
            return jsonify({'message': 'Booking not found'}), 404
        
        # Check if user is the hall owner
        hall = Hall.query.get(booking.hall_id)
        if hall.owner_id != session['user_id']:
            return jsonify({'message': 'Unauthorized'}), 403
        
        old_status = booking.status
        booking.status = data['status']
        booking.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        # Notify the user who made the booking
        create_notification(
            booking.user_id,
            'Booking Status Updated',
            f'Your booking for {hall.name} has been {data["status"]}',
            'success' if data['status'] == 'confirmed' else 'warning'
        )
        
        return jsonify({'message': f'Booking {data["status"]} successfully'}), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@app.route('/api/bookings/<int:booking_id>', methods=['DELETE'])
@token_required
def cancel_booking(booking_id):
    try:
        booking = Booking.query.get(booking_id)
        
        if not booking:
            return jsonify({'message': 'Booking not found'}), 404
        
        # Check if user owns the booking or is the hall owner
        hall = Hall.query.get(booking.hall_id)
        if booking.user_id != session['user_id'] and hall.owner_id != session['user_id']:
            return jsonify({'message': 'Unauthorized'}), 403
        
        booking.status = 'cancelled'
        booking.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({'message': 'Booking cancelled successfully'}), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

# Statistics Routes
@app.route('/api/stats/login-history', methods=['GET'])
@token_required
def get_login_history():
    try:
        user_id = session['user_id']
        history = LoginHistory.query.filter_by(user_id=user_id).order_by(LoginHistory.login_time.desc()).limit(10).all()
        
        return jsonify([{
            'id': log.id,
            'login_time': log.login_time.isoformat(),
            'ip_address': log.ip_address,
            'success': log.success
        } for log in history]), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@app.route('/api/stats/bookings', methods=['GET'])
@token_required
def get_booking_stats():
    try:
        user_id = session['user_id']
        user_role = session['user_role']
        
        if user_role == 'owner':
            # Owner stats
            owner_halls = Hall.query.filter_by(owner_id=user_id).all()
            hall_ids = [hall.id for hall in owner_halls]
            
            total_bookings = Booking.query.filter(Booking.hall_id.in_(hall_ids)).count()
            confirmed_bookings = Booking.query.filter(Booking.hall_id.in_(hall_ids), Booking.status == 'confirmed').count()
            waiting_bookings = Booking.query.filter(Booking.hall_id.in_(hall_ids), Booking.status == 'waiting_list').count()
            cancelled_bookings = Booking.query.filter(Booking.hall_id.in_(hall_ids), Booking.status == 'cancelled').count()
            
            # Calculate revenue
            confirmed_booking_objects = Booking.query.filter(Booking.hall_id.in_(hall_ids), Booking.status == 'confirmed').all()
            total_revenue = sum(float(booking.amount) for booking in confirmed_booking_objects)
        else:
            # User stats
            total_bookings = Booking.query.filter_by(user_id=user_id).count()
            confirmed_bookings = Booking.query.filter_by(user_id=user_id, status='confirmed').count()
            waiting_bookings = Booking.query.filter_by(user_id=user_id, status='waiting_list').count()
            cancelled_bookings = Booking.query.filter_by(user_id=user_id, status='cancelled').count()
            
            # Calculate total spent
            confirmed_booking_objects = Booking.query.filter_by(user_id=user_id, status='confirmed').all()
            total_revenue = sum(float(booking.amount) for booking in confirmed_booking_objects)
        
        return jsonify({
            'total_bookings': total_bookings,
            'confirmed_bookings': confirmed_bookings,
            'waiting_bookings': waiting_bookings,
            'cancelled_bookings': cancelled_bookings,
            'total_revenue': total_revenue
        }), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

# Notifications Route
@app.route('/api/notifications', methods=['GET'])
@token_required
def get_notifications():
    try:
        user_id = session['user_id']
        notifications = Notification.query.filter_by(user_id=user_id).order_by(Notification.created_at.desc()).limit(20).all()
        
        return jsonify([{
            'id': notif.id,
            'title': notif.title,
            'message': notif.message,
            'type': notif.type,
            'read_status': notif.read_status,
            'created_at': notif.created_at.isoformat()
        } for notif in notifications]), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@app.route('/api/notifications/<int:notification_id>/read', methods=['PUT'])
@token_required
def mark_notification_read(notification_id):
    try:
        notification = Notification.query.get(notification_id)
        
        if not notification or notification.user_id != session['user_id']:
            return jsonify({'message': 'Notification not found'}), 404
        
        notification.read_status = True
        db.session.commit()
        
        return jsonify({'message': 'Notification marked as read'}), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
