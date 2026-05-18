import mysql.connector
from mysql.connector import Error
import streamlit as st

# Cloud-ready secure database configuration
if "DB_HOST" in st.secrets:
    DB_CONFIG = {
        "host": st.secrets["DB_HOST"],
        "user": st.secrets["DB_USER"],
        "password": st.secrets["DB_PASSWORD"],
        "database": st.secrets["DB_DATABASE"],
        "port": int(st.secrets.get("DB_PORT", 3306))
    }
else:
    DB_CONFIG = {
        "host": "localhost",
        "user": "root",
        "password": "sazzadsunfi",
        "database": "shuttleflow"
    }

def get_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        st.error(f"Database Error: {e}")
        return None

def get_connection_no_db():
    try:
        config = DB_CONFIG.copy()
        del config['database']
        conn = mysql.connector.connect(**config)
        return conn
    except Error as e:
        st.error(f"Database Error: {e}")
        return None

def init_database():
    # First check if the database is already allocated/pre-created (common in cloud databases)
    conn = get_connection()
    is_precreated = False
    
    if conn:
        is_precreated = True
    else:
        # If connection with database failed, try connecting without DB to bootstrap locally
        conn = get_connection_no_db()
        
    if conn:
        cursor = conn.cursor()
        if not is_precreated:
            try:
                cursor.execute("CREATE DATABASE IF NOT EXISTS shuttleflow")
                cursor.execute("USE shuttleflow")
            except Error as e:
                st.error(f"Database Initialization Error: {e}")
                cursor.close()
                conn.close()
                return False
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id VARCHAR(20) UNIQUE NOT NULL,
                name VARCHAR(100) NOT NULL,
                password VARCHAR(100) NOT NULL,
                role ENUM('student', 'admin') DEFAULT 'student'
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS buses (
                id INT AUTO_INCREMENT PRIMARY KEY,
                bus_number VARCHAR(20) UNIQUE NOT NULL,
                capacity INT DEFAULT 50,
                status ENUM('active', 'maintenance') DEFAULT 'active',
                driver_name VARCHAR(100)
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS routes (
                id INT AUTO_INCREMENT PRIMARY KEY,
                route_name VARCHAR(100) NOT NULL,
                start_point VARCHAR(100),
                end_point VARCHAR(100)
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS schedules (
                id INT AUTO_INCREMENT PRIMARY KEY,
                route_id INT,
                bus_id INT,
                departure_time TIME,
                arrival_time TIME,
                FOREIGN KEY (route_id) REFERENCES routes(id) ON DELETE CASCADE,
                FOREIGN KEY (bus_id) REFERENCES buses(id) ON DELETE SET NULL
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS complaints (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id VARCHAR(20),
                route_id INT,
                complaint_type VARCHAR(50),
                description TEXT,
                status ENUM('Pending', 'Resolved') DEFAULT 'Pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        try:
            cursor.execute("INSERT IGNORE INTO users (student_id, name, password, role) VALUES ('011231001', 'Ahmed Rahman', 'student123', 'student')")
            cursor.execute("INSERT IGNORE INTO users (student_id, name, password, role) VALUES ('011231002', 'Fatima Khan', 'student123', 'student')")
            cursor.execute("INSERT IGNORE INTO buses (bus_number, capacity, status, driver_name) VALUES ('UIU-001', 52, 'active', 'Rafiq Ahmed')")
            cursor.execute("INSERT IGNORE INTO buses (bus_number, capacity, status, driver_name) VALUES ('UIU-002', 48, 'active', 'Jamal Uddin')")
            cursor.execute("INSERT IGNORE INTO routes (route_name, start_point, end_point) VALUES ('Notun Bazar Route', 'Notun Bazar', 'UIU Campus')")
            cursor.execute("INSERT IGNORE INTO routes (route_name, start_point, end_point) VALUES ('Kuril Route', 'Kuril', 'UIU Campus')")
            cursor.execute("INSERT IGNORE INTO routes (route_name, start_point, end_point) VALUES ('Aftab Nagar Route', 'Aftab Nagar', 'UIU Campus')")
            cursor.execute("INSERT IGNORE INTO schedules (route_id, bus_id, departure_time, arrival_time) VALUES (1, 1, '07:30:00', '08:40:00')")
            cursor.execute("INSERT IGNORE INTO schedules (route_id, bus_id, departure_time, arrival_time) VALUES (2, 2, '07:30:00', '08:40:00')")
        except:
            pass
        
        conn.commit()
        cursor.close()
        conn.close()
        return True
    return False

def authenticate_user(student_id, password):
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE student_id=%s AND password=%s", (student_id, password))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        return user
    return None

def get_all_users():
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users ORDER BY id")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return data
    return []

def add_user(student_id, name, password, role='student'):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO users (student_id, name, password, role) VALUES (%s, %s, %s, %s)",
                          (student_id, name, password, role))
            conn.commit()
            cursor.close()
            conn.close()
            return True
        except: pass
    return False

def update_user(id, name, password, role):
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        if password:
            cursor.execute("UPDATE users SET name=%s, password=%s, role=%s WHERE id=%s", (name, password, role, id))
        else:
            cursor.execute("UPDATE users SET name=%s, role=%s WHERE id=%s", (name, role, id))
        conn.commit()
        cursor.close()
        conn.close()
        return True
    return False

def delete_user(id):
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users WHERE id=%s", (id,))
        conn.commit()
        cursor.close()
        conn.close()
        return True
    return False

def get_all_buses():
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM buses ORDER BY id")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return data
    return []

def add_bus(bus_number, capacity, status, driver_name):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO buses (bus_number, capacity, status, driver_name) VALUES (%s, %s, %s, %s)",
                          (bus_number, capacity, status, driver_name))
            conn.commit()
            cursor.close()
            conn.close()
            return True
        except: pass
    return False

def update_bus(id, bus_number, capacity, status, driver_name):
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE buses SET bus_number=%s, capacity=%s, status=%s, driver_name=%s WHERE id=%s",
                      (bus_number, capacity, status, driver_name, id))
        conn.commit()
        cursor.close()
        conn.close()
        return True
    return False

def delete_bus(id):
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM buses WHERE id=%s", (id,))
        conn.commit()
        cursor.close()
        conn.close()
        return True
    return False

def get_all_routes():
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM routes ORDER BY id")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return data
    return []

def add_route(route_name, start_point, end_point):
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO routes (route_name, start_point, end_point) VALUES (%s, %s, %s)",
                      (route_name, start_point, end_point))
        conn.commit()
        cursor.close()
        conn.close()
        return True
    return False

def update_route(id, route_name, start_point, end_point):
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE routes SET route_name=%s, start_point=%s, end_point=%s WHERE id=%s",
                      (route_name, start_point, end_point, id))
        conn.commit()
        cursor.close()
        conn.close()
        return True
    return False

def delete_route(id):
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM routes WHERE id=%s", (id,))
        conn.commit()
        cursor.close()
        conn.close()
        return True
    return False

def get_all_schedules():
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT s.*, r.route_name, b.bus_number 
            FROM schedules s
            LEFT JOIN routes r ON s.route_id = r.id
            LEFT JOIN buses b ON s.bus_id = b.id
            ORDER BY s.departure_time
        """)
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return data
    return []

def add_schedule(route_id, bus_id, departure_time, arrival_time):
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO schedules (route_id, bus_id, departure_time, arrival_time) VALUES (%s, %s, %s, %s)",
                      (route_id, bus_id, departure_time, arrival_time))
        conn.commit()
        cursor.close()
        conn.close()
        return True
    return False

def delete_schedule(id):
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM schedules WHERE id=%s", (id,))
        conn.commit()
        cursor.close()
        conn.close()
        return True
    return False

def get_all_complaints():
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT c.*, r.route_name, u.name as student_name
            FROM complaints c
            LEFT JOIN routes r ON c.route_id = r.id
            LEFT JOIN users u ON c.student_id = u.student_id
            ORDER BY c.created_at DESC
        """)
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return data
    return []

def get_complaints_by_student(student_id):
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT c.*, r.route_name
            FROM complaints c
            LEFT JOIN routes r ON c.route_id = r.id
            WHERE c.student_id = %s
            ORDER BY c.created_at DESC
        """, (student_id,))
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return data
    return []

def add_complaint(student_id, route_id, complaint_type, description):
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO complaints (student_id, route_id, complaint_type, description) VALUES (%s, %s, %s, %s)",
                      (student_id, route_id, complaint_type, description))
        conn.commit()
        cursor.close()
        conn.close()
        return True
    return False

def update_complaint_status(id, status):
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE complaints SET status=%s WHERE id=%s", (status, id))
        conn.commit()
        cursor.close()
        conn.close()
        return True
    return False

def delete_complaint(id):
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM complaints WHERE id=%s", (id,))
        conn.commit()
        cursor.close()
        conn.close()
        return True
    return False

def get_stats():
    conn = get_connection()
    stats = {'users': 0, 'buses': 0, 'routes': 0, 'pending': 0, 'resolved': 0}
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users WHERE role='student'")
        stats['users'] = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM buses")
        stats['buses'] = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM routes")
        stats['routes'] = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM complaints WHERE status='Pending'")
        stats['pending'] = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM complaints WHERE status='Resolved'")
        stats['resolved'] = cursor.fetchone()[0]
        cursor.close()
        conn.close()
    return stats
