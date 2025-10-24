#!/usr/bin/env python3
"""Initialize database with default user credentials"""

import sqlite3
import bcrypt
from datetime import datetime

def init_database_with_defaults():
    """Create database and insert default user/organization"""
    
    # Connect to database
    conn = sqlite3.connect('goodstewards.db')
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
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
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS receipts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            file_name TEXT NOT NULL,
            business_name TEXT,
            purchase_date DATE,
            county TEXT,
            subtotal_amount REAL,
            tax_amount REAL,
            tax_rate REAL,
            total_amount REAL,
            expense_category TEXT,
            is_donation BOOLEAN DEFAULT 0,
            confidence_score REAL,
            tax_breakdowns TEXT,
            is_refundable BOOLEAN DEFAULT 1,
            processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS corrections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            receipt_id INTEGER,
            field_name TEXT,
            old_value TEXT,
            new_value TEXT,
            corrected_by INTEGER,
            corrected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (receipt_id) REFERENCES receipts (id),
            FOREIGN KEY (corrected_by) REFERENCES users (id)
        )
    ''')
    
    # Check if default user already exists
    cursor.execute("SELECT id FROM users WHERE username = ?", ("demo",))
    if cursor.fetchone():
        print("Default user already exists")
        conn.close()
        return
    
    # Create default user
    password = "demo123"
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    
    cursor.execute(
        "INSERT INTO users (username, password_hash) VALUES (?, ?)",
        ("demo", password_hash)
    )
    user_id = cursor.lastrowid
    
    # Create default organization
    cursor.execute('''
        INSERT INTO organizations 
        (user_id, org_name, org_address, org_city, org_state, org_zip, 
         treasurer_name, treasurer_email) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        user_id,
        "Good Stewards Community Foundation",
        "123 Main Street",
        "Raleigh",
        "NC",
        "27601",
        "John Smith",
        "treasurer@goodstewards.org"
    ))
    
    conn.commit()
    conn.close()
    
    print("✅ Database initialized with default credentials:")
    print("   Username: demo")
    print("   Password: demo123")
    print("   Organization: Good Stewards Community Foundation")

if __name__ == "__main__":
    init_database_with_defaults()
