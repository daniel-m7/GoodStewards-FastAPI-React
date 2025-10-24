import sqlite3
import bcrypt
import os
from datetime import datetime

class AuthManager:
    """Handles user authentication and organization registration"""
    
    def __init__(self, db_path="goodstewards.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create organizations table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS organizations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                org_name TEXT NOT NULL,
                org_address TEXT NOT NULL,
                org_city TEXT NOT NULL,
                org_state TEXT NOT NULL,
                org_zip TEXT NOT NULL,
                treasurer_name TEXT NOT NULL,
                treasurer_email TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def hash_password(self, password):
        """Hash a password using bcrypt"""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    
    def verify_password(self, password, hashed):
        """Verify a password against its hash"""
        return bcrypt.checkpw(password.encode('utf-8'), hashed)
    
    def register_organization(self, username, password, org_name, org_address, 
                            org_city, org_state, org_zip, treasurer_name, treasurer_email):
        """Register a new organization and user"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check if username already exists
            cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
            if cursor.fetchone():
                return False
            
            # Hash password
            password_hash = self.hash_password(password)
            
            # Insert user
            cursor.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (username, password_hash)
            )
            user_id = cursor.lastrowid
            
            # Insert organization
            cursor.execute('''
                INSERT INTO organizations 
                (user_id, org_name, org_address, org_city, org_state, org_zip, 
                 treasurer_name, treasurer_email) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, org_name, org_address, org_city, org_state, org_zip, 
                  treasurer_name, treasurer_email))
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            print(f"Registration error: {e}")
            return False
    
    def authenticate(self, username, password):
        """Authenticate a user"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
            result = cursor.fetchone()
            
            conn.close()
            
            if result and self.verify_password(password, result[0]):
                return True
            return False
            
        except Exception as e:
            print(f"Authentication error: {e}")
            return False
    
    def get_user_data(self, username):
        """Get user and organization data"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT u.id, u.username, o.org_name, o.org_address, o.org_city, 
                       o.org_state, o.org_zip, o.treasurer_name, o.treasurer_email
                FROM users u
                LEFT JOIN organizations o ON u.id = o.user_id
                WHERE u.username = ?
            ''', (username,))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    'user_id': result[0],
                    'username': result[1],
                    'org_name': result[2],
                    'org_address': result[3],
                    'org_city': result[4],
                    'org_state': result[5],
                    'org_zip': result[6],
                    'treasurer_name': result[7],
                    'treasurer_email': result[8]
                }
            return {}
            
        except Exception as e:
            print(f"Error getting user data: {e}")
            return {}
