import sqlite3
from datetime import datetime
from config import Config

class Database:
    def __init__(self):
        self.db_file = Config.DATABASE_FILE
        self.init_database()
    
    def init_database(self):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                command TEXT NOT NULL,
                details TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_stats (
                user_id INTEGER PRIMARY KEY,
                total_commands INTEGER DEFAULT 0,
                network_scans INTEGER DEFAULT 0,
                web_scans INTEGER DEFAULT 0,
                osint_queries INTEGER DEFAULT 0,
                last_active DATETIME
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def log_activity(self, user_id, command, details=""):
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO activity_logs (user_id, command, details)
                VALUES (?, ?, ?)
            ''', (user_id, command, details))
            
            self.update_user_stats(user_id, command)
            
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Database error: {e}")
    
    def update_user_stats(self, user_id, command):
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR IGNORE INTO user_stats (user_id, total_commands, network_scans, web_scans, osint_queries, last_active)
                VALUES (?, 0, 0, 0, 0, ?)
            ''', (user_id, datetime.now()))
            
            cursor.execute('''
                UPDATE user_stats
                SET total_commands = total_commands + 1,
                    last_active = ?
                WHERE user_id = ?
            ''', (datetime.now(), user_id))
            
            network_commands = ['portscan', 'dns', 'whois', 'trace']
            web_commands = ['sqli', 'xss', 'ssl', 'dirscan', 'headers', 'subdomain']
            osint_commands = ['geoip', 'email', 'phone', 'username', 'breach', 'exif']
            
            if command in network_commands:
                cursor.execute('''
                    UPDATE user_stats
                    SET network_scans = network_scans + 1
                    WHERE user_id = ?
                ''', (user_id,))
            
            elif command in web_commands:
                cursor.execute('''
                    UPDATE user_stats
                    SET web_scans = web_scans + 1
                    WHERE user_id = ?
                ''', (user_id,))
            
            elif command in osint_commands:
                cursor.execute('''
                    UPDATE user_stats
                    SET osint_queries = osint_queries + 1
                    WHERE user_id = ?
                ''', (user_id,))
            
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Stats update error: {e}")
    
    def get_user_stats(self, user_id):
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT total_commands, network_scans, web_scans, osint_queries, last_active
                FROM user_stats
                WHERE user_id = ?
            ''', (user_id,))
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return {
                    'total_commands': row[0],
                    'network_scans': row[1],
                    'web_scans': row[2],
                    'osint_queries': row[3],
                    'last_active': row[4]
                }
            else:
                return {
                    'total_commands': 0,
                    'network_scans': 0,
                    'web_scans': 0,
                    'osint_queries': 0,
                    'last_active': 'Never'
                }
        
        except Exception as e:
            print(f"Get stats error: {e}")
            return {
                'total_commands': 0,
                'network_scans': 0,
                'web_scans': 0,
                'osint_queries': 0,
                'last_active': 'Error'
            }
    
    def get_recent_activity(self, user_id, limit=10):
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT command, details, timestamp
                FROM activity_logs
                WHERE user_id = ?
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (user_id, limit))
            
            rows = cursor.fetchall()
            conn.close()
            
            return rows
        
        except Exception as e:
            print(f"Get activity error: {e}")
            return []
