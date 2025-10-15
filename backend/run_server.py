#!/usr/bin/env python3
"""
Simple script to run the Convention Hall Management System backend server
"""

import os
import sys
import subprocess

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import flask
        import flask_cors
        import flask_sqlalchemy
        import werkzeug
        print("✅ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def check_database():
    """Check if database exists"""
    db_path = os.path.join(os.path.dirname(__file__), 'convention_hall.db')
    if os.path.exists(db_path):
        print("✅ Database exists")
        return True
    else:
        print("❌ Database not found")
        print("Please run: python init_db.py")
        return False

def main():
    """Main function to run the server"""
    print("🚀 Starting Convention Hall Management System Backend")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check database
    if not check_database():
        print("\n📝 Initializing database...")
        try:
            subprocess.run([sys.executable, 'init_db.py'], check=True)
            print("✅ Database initialized successfully")
        except subprocess.CalledProcessError:
            print("❌ Failed to initialize database")
            sys.exit(1)
    
    print("\n🌐 Starting Flask server...")
    print("Server will be available at: http://localhost:5000")
    print("API documentation: http://localhost:5000/api/")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 50)
    
    # Run the Flask app
    try:
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n👋 Server stopped")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
