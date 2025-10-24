import sqlite3
import pandas as pd
from datetime import datetime, date
import json

class DataManager:
    """Manages receipt data storage, retrieval, and corrections tracking"""
    
    def __init__(self, db_path="goodstewards.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database tables for receipt data"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create receipts table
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
        
        # Create corrections table for tracking changes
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
        
        conn.commit()
        conn.close()
    
    def save_receipt_data(self, user_id, receipt_data):
        """Save extracted receipt data to database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Convert tax_breakdowns to JSON string
            tax_breakdowns_json = json.dumps(receipt_data.get('tax_breakdowns', []))
            
            # Determine if receipt is refundable
            is_refundable = self._is_refundable_category(receipt_data.get('expense_category', ''))
            
            cursor.execute('''
                INSERT INTO receipts 
                (user_id, file_name, business_name, purchase_date, county, 
                 subtotal_amount, tax_amount, tax_rate, total_amount, 
                 expense_category, is_donation, confidence_score, 
                 tax_breakdowns, is_refundable)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                user_id,
                receipt_data.get('file_name', ''),
                receipt_data.get('business_name', ''),
                receipt_data.get('purchase_date'),
                receipt_data.get('county', ''),
                receipt_data.get('subtotal_amount', 0.0),
                receipt_data.get('tax_amount', 0.0),
                receipt_data.get('tax_rate', 0.0),
                receipt_data.get('total_amount', 0.0),
                receipt_data.get('expense_category', ''),
                receipt_data.get('is_donation', False),
                receipt_data.get('confidence_score', 0.0),
                tax_breakdowns_json,
                is_refundable
            ))
            
            receipt_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return receipt_id
            
        except Exception as e:
            print(f"Error saving receipt data: {e}")
            return None
    
    def get_user_receipts(self, user_id, filters=None):
        """Retrieve receipts for a user with optional filters"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            query = '''
                SELECT id, file_name, business_name, purchase_date, county,
                       subtotal_amount, tax_amount, tax_rate, total_amount,
                       expense_category, is_donation, confidence_score,
                       tax_breakdowns, is_refundable, processed_at
                FROM receipts 
                WHERE user_id = ?
            '''
            params = [user_id]
            
            # Apply filters if provided
            if filters:
                if 'min_confidence' in filters:
                    query += " AND confidence_score >= ?"
                    params.append(filters['min_confidence'])
                
                if 'counties' in filters and filters['counties']:
                    placeholders = ','.join(['?' for _ in filters['counties']])
                    query += f" AND county IN ({placeholders})"
                    params.extend(filters['counties'])
                
                if 'date_range' in filters and len(filters['date_range']) == 2:
                    query += " AND purchase_date BETWEEN ? AND ?"
                    params.extend(filters['date_range'])
            
            query += " ORDER BY purchase_date DESC"
            
            df = pd.read_sql_query(query, conn, params=params)
            conn.close()
            
            # Parse tax_breakdowns JSON
            if not df.empty:
                df['tax_breakdowns'] = df['tax_breakdowns'].apply(
                    lambda x: json.loads(x) if x else []
                )
            
            return df
            
        except Exception as e:
            print(f"Error retrieving receipts: {e}")
            return pd.DataFrame()
    
    def update_receipt_data(self, receipt_id, field_name, new_value, user_id):
        """Update a receipt field and track the correction"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get current value
            cursor.execute(f"SELECT {field_name} FROM receipts WHERE id = ?", (receipt_id,))
            result = cursor.fetchone()
            if not result:
                return False
            
            old_value = result[0]
            
            # Update the field
            cursor.execute(f"UPDATE receipts SET {field_name} = ? WHERE id = ?", 
                          (new_value, receipt_id))
            
            # Track the correction
            cursor.execute('''
                INSERT INTO corrections (receipt_id, field_name, old_value, new_value, corrected_by)
                VALUES (?, ?, ?, ?, ?)
            ''', (receipt_id, field_name, str(old_value), str(new_value), user_id))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            print(f"Error updating receipt: {e}")
            return False
    
    def get_corrections_summary(self, user_id):
        """Get summary of corrections made by user"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            query = '''
                SELECT c.field_name, COUNT(*) as correction_count,
                       AVG(r.confidence_score) as avg_confidence_before
                FROM corrections c
                JOIN receipts r ON c.receipt_id = r.id
                WHERE r.user_id = ?
                GROUP BY c.field_name
                ORDER BY correction_count DESC
            '''
            
            df = pd.read_sql_query(query, conn, params=[user_id])
            conn.close()
            
            return df
            
        except Exception as e:
            print(f"Error getting corrections summary: {e}")
            return pd.DataFrame()
    
    def aggregate_by_period(self, user_id, year, half):
        """Aggregate receipt data by half-year period"""
        try:
            # Determine date range for half-year
            if half == 1:  # First half (Jan-Jun)
                start_date = date(year, 1, 1)
                end_date = date(year, 6, 30)
            else:  # Second half (Jul-Dec)
                start_date = date(year, 7, 1)
                end_date = date(year, 12, 31)
            
            conn = sqlite3.connect(self.db_path)
            
            query = '''
                SELECT county,
                       COUNT(*) as receipt_count,
                       SUM(subtotal_amount) as total_subtotal,
                       SUM(tax_amount) as total_tax,
                       SUM(total_amount) as total_amount,
                       AVG(confidence_score) as avg_confidence
                FROM receipts
                WHERE user_id = ? 
                  AND purchase_date BETWEEN ? AND ?
                  AND is_refundable = 1
                GROUP BY county
                ORDER BY total_tax DESC
            '''
            
            df = pd.read_sql_query(query, conn, params=[user_id, start_date, end_date])
            conn.close()
            
            return df
            
        except Exception as e:
            print(f"Error aggregating by period: {e}")
            return pd.DataFrame()
    
    def get_refundable_total(self, user_id, year, half):
        """Get total refundable tax amount for a period"""
        try:
            if half == 1:
                start_date = date(year, 1, 1)
                end_date = date(year, 6, 30)
            else:
                start_date = date(year, 7, 1)
                end_date = date(year, 12, 31)
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT SUM(tax_amount) as total_refund
                FROM receipts
                WHERE user_id = ? 
                  AND purchase_date BETWEEN ? AND ?
                  AND is_refundable = 1
            ''', (user_id, start_date, end_date))
            
            result = cursor.fetchone()
            conn.close()
            
            return result[0] if result and result[0] else 0.0
            
        except Exception as e:
            print(f"Error calculating refundable total: {e}")
            return 0.0
    
    def _is_refundable_category(self, category):
        """Determine if an expense category is refundable"""
        non_refundable_categories = [
            'Food and Beverages',
            'Meals and Entertainment', 
            'Alcohol',
            'Tobacco Products',
            'Motor Vehicles',
            'Gasoline and Fuel',
            'Utilities',
            'Services (non-tangible)',
            'Real Estate',
            'Rental Payments'
        ]
        
        return category not in non_refundable_categories
    
    def export_to_csv(self, user_id, file_path=None):
        """Export user's receipt data to CSV"""
        try:
            df = self.get_user_receipts(user_id)
            
            if df.empty:
                return None
            
            # Flatten tax_breakdowns for CSV export
            df_export = df.copy()
            df_export['tax_breakdowns'] = df_export['tax_breakdowns'].apply(
                lambda x: json.dumps(x) if x else ''
            )
            
            if file_path:
                df_export.to_csv(file_path, index=False)
                return file_path
            else:
                return df_export.to_csv(index=False)
                
        except Exception as e:
            print(f"Error exporting to CSV: {e}")
            return None
