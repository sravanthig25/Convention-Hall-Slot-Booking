#!/usr/bin/env python3
"""
Database inspection and management tool for Convention Hall Management System
This script allows you to view, query, and manage the database
"""

import sqlite3
import os
from datetime import datetime
import json

class DatabaseManager:
    def __init__(self, db_path=None):
        if db_path is None:
            db_path = os.path.join(os.path.dirname(__file__), 'convention_hall.db')
        
        self.db_path = db_path
        if not os.path.exists(db_path):
            print(f"❌ Database not found at: {db_path}")
            print("Please run: python init_db.py")
            exit(1)
    
    def connect(self):
        """Connect to the database"""
        return sqlite3.connect(self.db_path)
    
    def get_table_info(self):
        """Get information about all tables"""
        conn = self.connect()
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        print("📊 Database Tables:")
        print("=" * 50)
        
        for table in tables:
            table_name = table[0]
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            
            print(f"\n📋 Table: {table_name} ({count} records)")
            print("-" * 30)
            for col in columns:
                col_id, name, data_type, not_null, default_val, pk = col
                pk_marker = " (PRIMARY KEY)" if pk else ""
                null_marker = " NOT NULL" if not_null else ""
                print(f"  • {name}: {data_type}{null_marker}{pk_marker}")
        
        conn.close()
    
    def view_users(self):
        """View all users"""
        conn = self.connect()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, name, email, role, phone, created_at 
            FROM users 
            ORDER BY created_at DESC
        """)
        users = cursor.fetchall()
        
        print("\n👥 Users:")
        print("=" * 80)
        print(f"{'ID':<3} {'Name':<20} {'Email':<25} {'Role':<8} {'Phone':<12} {'Created'}")
        print("-" * 80)
        
        for user in users:
            user_id, name, email, role, phone, created_at = user
            print(f"{user_id:<3} {name:<20} {email:<25} {role:<8} {phone:<12} {created_at}")
        
        conn.close()
    
    def view_halls(self):
        """View all halls"""
        conn = self.connect()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT h.id, h.name, h.location, h.capacity, h.price_per_hour, 
                   h.rating, u.name as owner_name, h.created_at
            FROM halls h
            JOIN users u ON h.owner_id = u.id
            ORDER BY h.created_at DESC
        """)
        halls = cursor.fetchall()
        
        print("\n🏛️ Halls:")
        print("=" * 100)
        print(f"{'ID':<3} {'Name':<20} {'Location':<15} {'Capacity':<8} {'Price/hr':<10} {'Rating':<6} {'Owner':<15} {'Created'}")
        print("-" * 100)
        
        for hall in halls:
            hall_id, name, location, capacity, price, rating, owner, created_at = hall
            print(f"{hall_id:<3} {name:<20} {location:<15} {capacity:<8} ₹{price:<9} {rating:<6} {owner:<15} {created_at}")
        
        conn.close()
    
    def view_bookings(self, status=None):
        """View all bookings or filter by status"""
        conn = self.connect()
        cursor = conn.cursor()
        
        query = """
            SELECT b.id, u.name as user_name, h.name as hall_name, 
                   b.booking_date, b.status, b.amount, b.created_at
            FROM bookings b
            JOIN users u ON b.user_id = u.id
            JOIN halls h ON b.hall_id = h.id
        """
        
        if status:
            query += f" WHERE b.status = '{status}'"
        
        query += " ORDER BY b.created_at DESC"
        
        cursor.execute(query)
        bookings = cursor.fetchall()
        
        status_filter = f" ({status})" if status else ""
        print(f"\n📅 Bookings{status_filter}:")
        print("=" * 90)
        print(f"{'ID':<3} {'User':<15} {'Hall':<20} {'Date':<12} {'Status':<12} {'Amount':<10} {'Created'}")
        print("-" * 90)
        
        for booking in bookings:
            booking_id, user_name, hall_name, booking_date, status, amount, created_at = booking
            print(f"{booking_id:<3} {user_name:<15} {hall_name:<20} {booking_date:<12} {status:<12} ₹{amount:<9} {created_at}")
        
        conn.close()
    
    def view_login_history(self, user_id=None, limit=10):
        """View login history"""
        conn = self.connect()
        cursor = conn.cursor()
        
        query = """
            SELECT lh.id, u.name, lh.login_time, lh.ip_address, lh.success
            FROM login_history lh
            JOIN users u ON lh.user_id = u.id
        """
        
        if user_id:
            query += f" WHERE lh.user_id = {user_id}"
        
        query += f" ORDER BY lh.login_time DESC LIMIT {limit}"
        
        cursor.execute(query)
        history = cursor.fetchall()
        
        print(f"\n🔐 Login History (Last {limit} entries):")
        print("=" * 80)
        print(f"{'ID':<3} {'User':<15} {'Login Time':<20} {'IP Address':<15} {'Success'}")
        print("-" * 80)
        
        for entry in history:
            log_id, user_name, login_time, ip_address, success = entry
            success_icon = "✅" if success else "❌"
            print(f"{log_id:<3} {user_name:<15} {login_time:<20} {ip_address:<15} {success_icon}")
        
        conn.close()
    
    def view_notifications(self, user_id=None, limit=10):
        """View notifications"""
        conn = self.connect()
        cursor = conn.cursor()
        
        query = """
            SELECT n.id, u.name, n.title, n.message, n.type, n.read_status, n.created_at
            FROM notifications n
            JOIN users u ON n.user_id = u.id
        """
        
        if user_id:
            query += f" WHERE n.user_id = {user_id}"
        
        query += f" ORDER BY n.created_at DESC LIMIT {limit}"
        
        cursor.execute(query)
        notifications = cursor.fetchall()
        
        print(f"\n🔔 Notifications (Last {limit} entries):")
        print("=" * 100)
        print(f"{'ID':<3} {'User':<15} {'Title':<20} {'Type':<8} {'Read':<5} {'Created'}")
        print("-" * 100)
        
        for notif in notifications:
            notif_id, user_name, title, message, type, read_status, created_at = notif
            read_icon = "✅" if read_status else "⏳"
            print(f"{notif_id:<3} {user_name:<15} {title:<20} {type:<8} {read_icon:<5} {created_at}")
        
        conn.close()
    
    def get_statistics(self):
        """Get database statistics"""
        conn = self.connect()
        cursor = conn.cursor()
        
        print("\n📊 Database Statistics:")
        print("=" * 50)
        
        # User statistics
        cursor.execute("SELECT COUNT(*) FROM users")
        total_users = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'owner'")
        owner_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'user'")
        user_count = cursor.fetchone()[0]
        
        print(f"👥 Users: {total_users} total ({owner_count} owners, {user_count} regular users)")
        
        # Hall statistics
        cursor.execute("SELECT COUNT(*) FROM halls")
        total_halls = cursor.fetchone()[0]
        
        cursor.execute("SELECT AVG(rating) FROM halls")
        avg_rating = cursor.fetchone()[0]
        
        print(f"🏛️ Halls: {total_halls} total (Average rating: {avg_rating:.2f})")
        
        # Booking statistics
        cursor.execute("SELECT COUNT(*) FROM bookings")
        total_bookings = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM bookings WHERE status = 'confirmed'")
        confirmed_bookings = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM bookings WHERE status = 'waiting_list'")
        waiting_bookings = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM bookings WHERE status = 'cancelled'")
        cancelled_bookings = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM bookings WHERE status = 'rejected'")
        rejected_bookings = cursor.fetchone()[0]
        
        print(f"📅 Bookings: {total_bookings} total")
        print(f"   ✅ Confirmed: {confirmed_bookings}")
        print(f"   ⏳ Waiting List: {waiting_bookings}")
        print(f"   ❌ Cancelled: {cancelled_bookings}")
        print(f"   🚫 Rejected: {rejected_bookings}")
        
        # Revenue statistics
        cursor.execute("SELECT SUM(amount) FROM bookings WHERE status = 'confirmed'")
        total_revenue = cursor.fetchone()[0] or 0
        
        print(f"💰 Total Revenue: ₹{total_revenue:,.2f}")
        
        # Login statistics
        cursor.execute("SELECT COUNT(*) FROM login_history")
        total_logins = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM login_history WHERE success = 1")
        successful_logins = cursor.fetchone()[0]
        
        print(f"🔐 Login History: {total_logins} total ({successful_logins} successful)")
        
        conn.close()
    
    def run_custom_query(self, query):
        """Run a custom SQL query"""
        conn = self.connect()
        cursor = conn.cursor()
        
        try:
            cursor.execute(query)
            results = cursor.fetchall()
            
            if results:
                # Get column names
                column_names = [description[0] for description in cursor.description]
                
                print(f"\n🔍 Query Results:")
                print("=" * 80)
                
                # Print column headers
                header = " | ".join(f"{col:<15}" for col in column_names)
                print(header)
                print("-" * len(header))
                
                # Print results
                for row in results:
                    row_str = " | ".join(f"{str(val):<15}" for val in row)
                    print(row_str)
                
                print(f"\n📊 {len(results)} rows returned")
            else:
                print("📭 No results found")
                
        except Exception as e:
            print(f"❌ Query error: {e}")
        finally:
            conn.close()
    
    def interactive_mode(self):
        """Interactive database exploration mode"""
        print("\n🔧 Interactive Database Mode")
        print("=" * 50)
        print("Available commands:")
        print("  users          - View all users")
        print("  halls          - View all halls")
        print("  bookings       - View all bookings")
        print("  bookings <status> - View bookings by status (waiting_list, confirmed, cancelled, rejected)")
        print("  logins         - View login history")
        print("  notifications  - View notifications")
        print("  stats          - View database statistics")
        print("  query <sql>    - Run custom SQL query")
        print("  help           - Show this help")
        print("  exit           - Exit interactive mode")
        print("=" * 50)
        
        while True:
            try:
                command = input("\n💻 Enter command: ").strip().lower()
                
                if command == "exit":
                    print("👋 Goodbye!")
                    break
                elif command == "help":
                    print("Available commands: users, halls, bookings, logins, notifications, stats, query <sql>, exit")
                elif command == "users":
                    self.view_users()
                elif command == "halls":
                    self.view_halls()
                elif command == "bookings":
                    self.view_bookings()
                elif command.startswith("bookings "):
                    status = command.split(" ", 1)[1]
                    self.view_bookings(status)
                elif command == "logins":
                    self.view_login_history()
                elif command == "notifications":
                    self.view_notifications()
                elif command == "stats":
                    self.get_statistics()
                elif command.startswith("query "):
                    sql = command.split(" ", 1)[1]
                    self.run_custom_query(sql)
                else:
                    print("❌ Unknown command. Type 'help' for available commands.")
                    
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")

def main():
    """Main function"""
    print("🗄️ Convention Hall Database Manager")
    print("=" * 50)
    
    db_manager = DatabaseManager()
    
    if len(os.sys.argv) > 1:
        command = os.sys.argv[1].lower()
        
        if command == "info":
            db_manager.get_table_info()
        elif command == "users":
            db_manager.view_users()
        elif command == "halls":
            db_manager.view_halls()
        elif command == "bookings":
            status = os.sys.argv[2] if len(os.sys.argv) > 2 else None
            db_manager.view_bookings(status)
        elif command == "logins":
            db_manager.view_login_history()
        elif command == "notifications":
            db_manager.view_notifications()
        elif command == "stats":
            db_manager.get_statistics()
        elif command == "interactive":
            db_manager.interactive_mode()
        else:
            print("❌ Unknown command")
            print("Available commands: info, users, halls, bookings, logins, notifications, stats, interactive")
    else:
        # Default: show statistics and enter interactive mode
        db_manager.get_statistics()
        db_manager.interactive_mode()

if __name__ == "__main__":
    main()
