import sqlite3
import os
from datetime import datetime
from typing import List, Tuple, Optional

class DatabaseManager:
    """Database manager for the Meal Attendance System"""
    
    def __init__(self, db_path: str = "meal_attendance.db"):
        """Initialize database connection and create tables if they don't exist"""
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """Initialize database with required tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Create students table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT UNIQUE NOT NULL,
                barcode TEXT UNIQUE NOT NULL,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                department TEXT,
                year_of_study INTEGER,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create meal_sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS meal_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_name TEXT NOT NULL,
                session_date DATE NOT NULL,
                meal_type TEXT NOT NULL,  -- breakfast, lunch, dinner
                start_time TIME,
                end_time TIME,
                is_active BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create attendance table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                session_id INTEGER NOT NULL,
                scan_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                scanned_by TEXT,
                FOREIGN KEY (student_id) REFERENCES students (id),
                FOREIGN KEY (session_id) REFERENCES meal_sessions (id),
                UNIQUE(student_id, session_id)
            )
        ''')
        
        # Create system_settings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                setting_key TEXT UNIQUE NOT NULL,
                setting_value TEXT NOT NULL,
                description TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create indexes for better performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_students_barcode ON students (barcode)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_students_student_id ON students (student_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_attendance_student_session ON attendance (student_id, session_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_sessions_date ON meal_sessions (session_date)')
        
        conn.commit()
        conn.close()
        print("Database initialized successfully!")
    
    # Student management methods
    def add_student(self, student_id: str, barcode: str, first_name: str, 
                   last_name: str, email: str = None, phone: str = None,
                   department: str = None, year_of_study: int = None) -> bool:
        """Add a new student to the database"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO students (student_id, barcode, first_name, last_name, 
                                    email, phone, department, year_of_study)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (student_id, barcode, first_name, last_name, email, phone, department, year_of_study))
            
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError as e:
            print(f"Error adding student: {e}")
            return False
    
    def get_student_by_barcode(self, barcode: str) -> Optional[dict]:
        """Get student information by barcode"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, student_id, barcode, first_name, last_name, email, 
                   phone, department, year_of_study, is_active
            FROM students WHERE barcode = ? AND is_active = 1
        ''', (barcode,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'student_id': row[1],
                'barcode': row[2],
                'first_name': row[3],
                'last_name': row[4],
                'email': row[5],
                'phone': row[6],
                'department': row[7],
                'year_of_study': row[8],
                'is_active': row[9]
            }
        return None
    
    def get_all_students(self) -> List[dict]:
        """Get all active students"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, student_id, barcode, first_name, last_name, email, 
                   phone, department, year_of_study
            FROM students WHERE is_active = 1
            ORDER BY last_name, first_name
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        students = []
        for row in rows:
            students.append({
                'id': row[0],
                'student_id': row[1],
                'barcode': row[2],
                'first_name': row[3],
                'last_name': row[4],
                'email': row[5],
                'phone': row[6],
                'department': row[7],
                'year_of_study': row[8]
            })
        
        return students
    
    # Session management methods
    def create_meal_session(self, session_name: str, session_date: str, 
                           meal_type: str, start_time: str = None, 
                           end_time: str = None) -> int:
        """Create a new meal session"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO meal_sessions (session_name, session_date, meal_type, start_time, end_time)
            VALUES (?, ?, ?, ?, ?)
        ''', (session_name, session_date, meal_type, start_time, end_time))
        
        session_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return session_id
    
    def get_active_session(self) -> Optional[dict]:
        """Get the currently active meal session"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, session_name, session_date, meal_type, start_time, end_time
            FROM meal_sessions WHERE is_active = 1
            ORDER BY created_at DESC LIMIT 1
        ''')
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'session_name': row[1],
                'session_date': row[2],
                'meal_type': row[3],
                'start_time': row[4],
                'end_time': row[5]
            }
        return None
    
    def activate_session(self, session_id: int) -> bool:
        """Activate a meal session (deactivate others)"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Deactivate all sessions first
            cursor.execute('UPDATE meal_sessions SET is_active = 0')
            
            # Activate the selected session
            cursor.execute('UPDATE meal_sessions SET is_active = 1 WHERE id = ?', (session_id,))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error activating session: {e}")
            return False
    
    # Attendance methods
    def record_attendance(self, student_id: int, session_id: int, scanned_by: str = "System") -> bool:
        """Record student attendance for a meal session"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO attendance (student_id, session_id, scanned_by)
                VALUES (?, ?, ?)
            ''', (student_id, session_id, scanned_by))
            
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            # Student already recorded for this session
            return False
    
    def check_attendance_exists(self, student_id: int, session_id: int) -> bool:
        """Check if student attendance already recorded for session"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COUNT(*) FROM attendance 
            WHERE student_id = ? AND session_id = ?
        ''', (student_id, session_id))
        
        count = cursor.fetchone()[0]
        conn.close()
        
        return count > 0
    
    def get_session_attendance(self, session_id: int) -> List[dict]:
        """Get all attendance records for a specific session"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT s.student_id, s.first_name, s.last_name, a.scan_time
            FROM attendance a
            JOIN students s ON a.student_id = s.id
            WHERE a.session_id = ?
            ORDER BY a.scan_time
        ''', (session_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        attendance_list = []
        for row in rows:
            attendance_list.append({
                'student_id': row[0],
                'first_name': row[1],
                'last_name': row[2],
                'scan_time': row[3]
            })
        
        return attendance_list
    
    # Utility methods
    def get_database_stats(self) -> dict:
        """Get database statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Count students
        cursor.execute('SELECT COUNT(*) FROM students WHERE is_active = 1')
        student_count = cursor.fetchone()[0]
        
        # Count sessions
        cursor.execute('SELECT COUNT(*) FROM meal_sessions')
        session_count = cursor.fetchone()[0]
        
        # Count today's attendance
        today = datetime.now().strftime('%Y-%m-%d')
        cursor.execute('''
            SELECT COUNT(*) FROM attendance a
            JOIN meal_sessions ms ON a.session_id = ms.id
            WHERE DATE(ms.session_date) = ?
        ''', (today,))
        today_attendance = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total_students': student_count,
            'total_sessions': session_count,
            'today_attendance': today_attendance
        }


if __name__ == "__main__":
    # Test the database
    db = DatabaseManager()
    print("Database setup complete!")
    print(f"Stats: {db.get_database_stats()}")