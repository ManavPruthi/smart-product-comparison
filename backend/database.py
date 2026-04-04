import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional

class Database:
    def __init__(self, db_path='product_comparison.db'):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialize database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS search_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_url TEXT NOT NULL,
                product_name TEXT,
                search_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                results TEXT,
                best_price REAL,
                best_rating REAL
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_search(self, product_url: str, product_name: str, results: List[Dict], 
                   best_price: float = 0, best_rating: float = 0) -> int:
        """Add a new search to history"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO search_history (product_url, product_name, results, best_price, best_rating)
            VALUES (?, ?, ?, ?, ?)
        ''', (product_url, product_name, json.dumps(results), best_price, best_rating))
        
        search_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return search_id
    
    def get_search_history(self, limit: int = 20) -> List[Dict]:
        """Get recent search history"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, product_url, product_name, search_timestamp, 
                   results, best_price, best_rating
            FROM search_history
            ORDER BY search_timestamp DESC
            LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        history = []
        for row in rows:
            history.append({
                'id': row['id'],
                'product_url': row['product_url'],
                'product_name': row['product_name'],
                'search_timestamp': row['search_timestamp'],
                'results': json.loads(row['results']) if row['results'] else [],
                'best_price': row['best_price'],
                'best_rating': row['best_rating']
            })
        
        return history
    
    def get_search_by_id(self, search_id: int) -> Optional[Dict]:
        """Get a specific search by ID"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, product_url, product_name, search_timestamp, 
                   results, best_price, best_rating
            FROM search_history
            WHERE id = ?
        ''', (search_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row['id'],
                'product_url': row['product_url'],
                'product_name': row['product_name'],
                'search_timestamp': row['search_timestamp'],
                'results': json.loads(row['results']) if row['results'] else [],
                'best_price': row['best_price'],
                'best_rating': row['best_rating']
            }
        
        return None
    
    def delete_search(self, search_id: int) -> bool:
        """Delete a search from history"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM search_history WHERE id = ?', (search_id,))
        
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        
        return deleted
