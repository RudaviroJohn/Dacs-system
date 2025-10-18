"""
Quick setup script to ensure sample data and activate a session for testing
"""

from database import DatabaseManager
from datetime import datetime, date
import os

def setup_for_testing():
    """Setup the system for immediate testing"""
    print("Setting up system for testing...")
    
    # Initialize database
    db = DatabaseManager()
    
    # Check if we have sample data
    stats = db.get_database_stats()
    
    if stats['total_students'] == 0:
        print("No sample data found. Running sample data generator...")
        
        # Import and run sample data creation
        from sample_data import create_sample_students, create_sample_sessions
        
        # Add sample students
        student_count = create_sample_students(db)
        print(f"Added {student_count} sample students")
        
        # Add sample sessions
        session_count = create_sample_sessions(db)
        print(f"Created {session_count} sample sessions")
    else:
        print(f"Sample data already exists: {stats['total_students']} students")
    
    # Check for active session
    active_session = db.get_active_session()
    
    if not active_session:
        print("No active session found. Creating and activating lunch session...")
        
        # Create today's lunch session
        today = date.today().strftime('%Y-%m-%d')
        session_id = db.create_meal_session(
            session_name=f"Lunch Service - {today}",
            session_date=today,
            meal_type="lunch",
            start_time="12:00",
            end_time="14:30"
        )
        
        if session_id:
            # Activate the session
            success = db.activate_session(session_id)
            if success:
                print(f"✅ Lunch session created and activated (ID: {session_id})")
            else:
                print("❌ Failed to activate session")
        else:
            print("❌ Failed to create session")
    else:
        print(f"✅ Active session found: {active_session['session_name']}")
    
    # Final stats
    final_stats = db.get_database_stats()
    print(f"\n📊 System Ready!")
    print(f"   Students: {final_stats['total_students']}")
    print(f"   Sessions: {final_stats['total_sessions']}")
    print(f"   Today's Attendance: {final_stats['today_attendance']}")
    
    print(f"\n🧪 Test with these sample barcodes:")
    print(f"   Tawanda Moyo: 123456789012")
    print(f"   Chipo Mukamuri: 123456789013")
    print(f"   Tinashe Chigumbura: 123456789014")

if __name__ == "__main__":
    setup_for_testing()