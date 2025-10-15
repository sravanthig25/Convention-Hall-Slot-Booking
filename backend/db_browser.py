#!/usr/bin/env python3
"""
Simple database browser for Convention Hall Management System
Provides a web interface to view and manage the database
"""

from flask import Flask, render_template_string, request, jsonify
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)

# HTML template for the database browser
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Convention Hall Database Browser</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #333; text-align: center; }
        .nav { margin: 20px 0; text-align: center; }
        .nav a { display: inline-block; margin: 0 10px; padding: 10px 20px; background: #4CAF50; color: white; text-decoration: none; border-radius: 5px; }
        .nav a:hover { background: #45a049; }
        table { width: 100%; border-collapse: collapse; margin: 20px 0; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #f2f2f2; font-weight: bold; }
        tr:nth-child(even) { background-color: #f9f9f9; }
        .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin: 20px 0; }
        .stat-card { background: #e8f5e8; padding: 15px; border-radius: 5px; text-align: center; }
        .stat-number { font-size: 2em; font-weight: bold; color: #4CAF50; }
        .query-box { margin: 20px 0; }
        .query-box textarea { width: 100%; height: 100px; padding: 10px; border: 1px solid #ddd; border-radius: 5px; }
        .query-box button { padding: 10px 20px; background: #2196F3; color: white; border: none; border-radius: 5px; cursor: pointer; }
        .query-box button:hover { background: #1976D2; }
        .error { color: red; background: #ffebee; padding: 10px; border-radius: 5px; margin: 10px 0; }
        .success { color: green; background: #e8f5e8; padding: 10px; border-radius: 5px; margin: 10px 0; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🗄️ Convention Hall Database Browser</h1>
        
        <div class="nav">
            <a href="/">Home</a>
            <a href="/users">Users</a>
            <a href="/halls">Halls</a>
            <a href="/bookings">Bookings</a>
            <a href="/logins">Login History</a>
            <a href="/notifications">Notifications</a>
            <a href="/stats">Statistics</a>
        </div>
        
        {% block content %}{% endblock %}
    </div>
</body>
</html>
"""

def get_db_connection():
    """Get database connection"""
    db_path = os.path.join(os.path.dirname(__file__), 'convention_hall.db')
    if not os.path.exists(db_path):
        return None
    return sqlite3.connect(db_path)

def execute_query(query, params=None):
    """Execute a SQL query and return results"""
    conn = get_db_connection()
    if not conn:
        return None, "Database not found"
    
    try:
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        
        results = cursor.fetchall()
        columns = [description[0] for description in cursor.description] if cursor.description else []
        return results, columns
    except Exception as e:
        return None, str(e)
    finally:
        conn.close()

@app.route('/')
def home():
    """Home page with statistics"""
    conn = get_db_connection()
    if not conn:
        return render_template_string(HTML_TEMPLATE, content="<div class='error'>Database not found. Please run: python init_db.py</div>")
    
    # Get basic statistics
    stats = {}
    try:
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM users")
        stats['users'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM halls")
        stats['halls'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM bookings")
        stats['bookings'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM login_history")
        stats['logins'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM notifications")
        stats['notifications'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT SUM(amount) FROM bookings WHERE status = 'confirmed'")
        stats['revenue'] = cursor.fetchone()[0] or 0
        
    except Exception as e:
        stats = {'error': str(e)}
    finally:
        conn.close()
    
    content = f"""
    <h2>📊 Database Overview</h2>
    <div class="stats">
        <div class="stat-card">
            <div class="stat-number">{stats.get('users', 0)}</div>
            <div>Users</div>
        </div>
        <div class="stat-card">
            <div class="stat-number">{stats.get('halls', 0)}</div>
            <div>Halls</div>
        </div>
        <div class="stat-card">
            <div class="stat-number">{stats.get('bookings', 0)}</div>
            <div>Bookings</div>
        </div>
        <div class="stat-card">
            <div class="stat-number">{stats.get('logins', 0)}</div>
            <div>Login Records</div>
        </div>
        <div class="stat-card">
            <div class="stat-number">{stats.get('notifications', 0)}</div>
            <div>Notifications</div>
        </div>
        <div class="stat-card">
            <div class="stat-number">₹{stats.get('revenue', 0):,.0f}</div>
            <div>Total Revenue</div>
        </div>
    </div>
    
    <h3>🔍 Custom Query</h3>
    <div class="query-box">
        <form method="POST" action="/query">
            <textarea name="query" placeholder="Enter SQL query here...">SELECT * FROM users LIMIT 10;</textarea><br><br>
            <button type="submit">Execute Query</button>
        </form>
    </div>
    """
    
    return render_template_string(HTML_TEMPLATE, content=content)

@app.route('/users')
def users():
    """View users table"""
    query = "SELECT id, name, email, role, phone, created_at FROM users ORDER BY created_at DESC"
    results, columns = execute_query(query)
    
    if results is None:
        content = f"<div class='error'>Error: {columns}</div>"
    else:
        content = f"""
        <h2>👥 Users ({len(results)} records)</h2>
        <table>
            <tr>
                {''.join(f'<th>{col}</th>' for col in columns)}
            </tr>
            {''.join(f'<tr>{"".join(f"<td>{str(cell)}</td>" for cell in row)}</tr>' for row in results)}
        </table>
        """
    
    return render_template_string(HTML_TEMPLATE, content=content)

@app.route('/halls')
def halls():
    """View halls table"""
    query = """
    SELECT h.id, h.name, h.location, h.capacity, h.price_per_hour, h.rating, u.name as owner, h.created_at
    FROM halls h
    JOIN users u ON h.owner_id = u.id
    ORDER BY h.created_at DESC
    """
    results, columns = execute_query(query)
    
    if results is None:
        content = f"<div class='error'>Error: {columns}</div>"
    else:
        content = f"""
        <h2>🏛️ Halls ({len(results)} records)</h2>
        <table>
            <tr>
                {''.join(f'<th>{col}</th>' for col in columns)}
            </tr>
            {''.join(f'<tr>{"".join(f"<td>{str(cell)}</td>" for cell in row)}</tr>' for row in results)}
        </table>
        """
    
    return render_template_string(HTML_TEMPLATE, content=content)

@app.route('/bookings')
def bookings():
    """View bookings table"""
    query = """
    SELECT b.id, u.name as user, h.name as hall, b.booking_date, b.status, b.amount, b.created_at
    FROM bookings b
    JOIN users u ON b.user_id = u.id
    JOIN halls h ON b.hall_id = h.id
    ORDER BY b.created_at DESC
    """
    results, columns = execute_query(query)
    
    if results is None:
        content = f"<div class='error'>Error: {columns}</div>"
    else:
        content = f"""
        <h2>📅 Bookings ({len(results)} records)</h2>
        <table>
            <tr>
                {''.join(f'<th>{col}</th>' for col in columns)}
            </tr>
            {''.join(f'<tr>{"".join(f"<td>{str(cell)}</td>" for cell in row)}</tr>' for row in results)}
        </table>
        """
    
    return render_template_string(HTML_TEMPLATE, content=content)

@app.route('/logins')
def logins():
    """View login history"""
    query = """
    SELECT lh.id, u.name, lh.login_time, lh.ip_address, lh.success
    FROM login_history lh
    JOIN users u ON lh.user_id = u.id
    ORDER BY lh.login_time DESC
    LIMIT 50
    """
    results, columns = execute_query(query)
    
    if results is None:
        content = f"<div class='error'>Error: {columns}</div>"
    else:
        content = f"""
        <h2>🔐 Login History (Last 50 records)</h2>
        <table>
            <tr>
                {''.join(f'<th>{col}</th>' for col in columns)}
            </tr>
            {''.join(f'<tr>{"".join(f"<td>{str(cell)}</td>" for cell in row)}</tr>' for row in results)}
        </table>
        """
    
    return render_template_string(HTML_TEMPLATE, content=content)

@app.route('/notifications')
def notifications():
    """View notifications"""
    query = """
    SELECT n.id, u.name, n.title, n.message, n.type, n.read_status, n.created_at
    FROM notifications n
    JOIN users u ON n.user_id = u.id
    ORDER BY n.created_at DESC
    """
    results, columns = execute_query(query)
    
    if results is None:
        content = f"<div class='error'>Error: {columns}</div>"
    else:
        content = f"""
        <h2>🔔 Notifications ({len(results)} records)</h2>
        <table>
            <tr>
                {''.join(f'<th>{col}</th>' for col in columns)}
            </tr>
            {''.join(f'<tr>{"".join(f"<td>{str(cell)}</td>" for cell in row)}</tr>' for row in results)}
        </table>
        """
    
    return render_template_string(HTML_TEMPLATE, content=content)

@app.route('/stats')
def stats():
    """View detailed statistics"""
    conn = get_db_connection()
    if not conn:
        content = "<div class='error'>Database not found</div>"
        return render_template_string(HTML_TEMPLATE, content=content)
    
    try:
        cursor = conn.cursor()
        
        # User statistics
        cursor.execute("SELECT role, COUNT(*) FROM users GROUP BY role")
        user_stats = cursor.fetchall()
        
        # Booking statistics
        cursor.execute("SELECT status, COUNT(*) FROM bookings GROUP BY status")
        booking_stats = cursor.fetchall()
        
        # Revenue by hall
        cursor.execute("""
            SELECT h.name, SUM(b.amount) as revenue
            FROM bookings b
            JOIN halls h ON b.hall_id = h.id
            WHERE b.status = 'confirmed'
            GROUP BY h.id, h.name
            ORDER BY revenue DESC
        """)
        revenue_stats = cursor.fetchall()
        
        content = f"""
        <h2>📊 Detailed Statistics</h2>
        
        <h3>👥 Users by Role</h3>
        <table>
            <tr><th>Role</th><th>Count</th></tr>
            {''.join(f'<tr><td>{role}</td><td>{count}</td></tr>' for role, count in user_stats)}
        </table>
        
        <h3>📅 Bookings by Status</h3>
        <table>
            <tr><th>Status</th><th>Count</th></tr>
            {''.join(f'<tr><td>{status}</td><td>{count}</td></tr>' for status, count in booking_stats)}
        </table>
        
        <h3>💰 Revenue by Hall</h3>
        <table>
            <tr><th>Hall</th><th>Revenue</th></tr>
            {''.join(f'<tr><td>{hall}</td><td>₹{revenue:,.2f}</td></tr>' for hall, revenue in revenue_stats)}
        </table>
        """
        
    except Exception as e:
        content = f"<div class='error'>Error: {e}</div>"
    finally:
        conn.close()
    
    return render_template_string(HTML_TEMPLATE, content=content)

@app.route('/query', methods=['POST'])
def execute_custom_query():
    """Execute custom SQL query"""
    query = request.form.get('query', '').strip()
    
    if not query:
        content = "<div class='error'>No query provided</div>"
        return render_template_string(HTML_TEMPLATE, content=content)
    
    # Security: Only allow SELECT queries
    if not query.upper().startswith('SELECT'):
        content = "<div class='error'>Only SELECT queries are allowed for security</div>"
        return render_template_string(HTML_TEMPLATE, content=content)
    
    results, columns = execute_query(query)
    
    if results is None:
        content = f"<div class='error'>Query Error: {columns}</div>"
    else:
        content = f"""
        <h2>🔍 Query Results ({len(results)} rows)</h2>
        <div class='success'>Query executed successfully!</div>
        <table>
            <tr>
                {''.join(f'<th>{col}</th>' for col in columns)}
            </tr>
            {''.join(f'<tr>{"".join(f"<td>{str(cell)}</td>" for cell in row)}</tr>' for row in results)}
        </table>
        """
    
    return render_template_string(HTML_TEMPLATE, content=content)

if __name__ == '__main__':
    print("🌐 Starting Database Browser...")
    print("Open your browser and go to: http://localhost:5001")
    print("Press Ctrl+C to stop the server")
    app.run(debug=True, host='0.0.0.0', port=5001)
