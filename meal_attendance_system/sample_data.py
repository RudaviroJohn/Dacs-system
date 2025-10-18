"""
Sample data generator for the Meal Attendance System
This script creates sample students and meal sessions for testing
"""

from database import DatabaseManager
from datetime import datetime, timedelta
import random

def create_sample_students(db: DatabaseManager):
    """Create sample student records"""
    
    # Sample student data for University of Zimbabwe
    students_data = [
        {
            'student_id': 'H190001X',
            'barcode': '123456789012',
            'first_name': 'Tawanda',
            'last_name': 'Moyo',
            'email': 'tmoyo@students.uz.ac.zw',
            'phone': '+263771234567',
            'department': 'Computer Science',
            'year_of_study': 3
        },
        {
            'student_id': 'H190002Y',
            'barcode': '123456789013',
            'first_name': 'Chipo',
            'last_name': 'Mukamuri',
            'email': 'cmukamuri@students.uz.ac.zw',
            'phone': '+263772345678',
            'department': 'Engineering',
            'year_of_study': 2
        },
        {
            'student_id': 'H190003Z',
            'barcode': '123456789014',
            'first_name': 'Tinashe',
            'last_name': 'Chigumbura',
            'email': 'tchigumbura@students.uz.ac.zw',
            'phone': '+263773456789',
            'department': 'Medicine',
            'year_of_study': 4
        },
        {
            'student_id': 'H190004A',
            'barcode': '123456789015',
            'first_name': 'Rumbidzai',
            'last_name': 'Nhongo',
            'email': 'rnhongo@students.uz.ac.zw',
            'phone': '+263774567890',
            'department': 'Commerce',
            'year_of_study': 1
        },
        {
            'student_id': 'H190005B',
            'barcode': '123456789016',
            'first_name': 'Blessing',
            'last_name': 'Madziva',
            'email': 'bmadziva@students.uz.ac.zw',
            'phone': '+263775678901',
            'department': 'Arts',
            'year_of_study': 2
        },
        {
            'student_id': 'H190006C',
            'barcode': '123456789017',
            'first_name': 'Tatenda',
            'last_name': 'Sithole',
            'email': 'tsithole@students.uz.ac.zw',
            'phone': '+263776789012',
            'department': 'Science',
            'year_of_study': 3
        },
        {
            'student_id': 'H190007D',
            'barcode': '123456789018',
            'first_name': 'Panashe',
            'last_name': 'Chirenje',
            'email': 'pchirenje@students.uz.ac.zw',
            'phone': '+263777890123',
            'department': 'Law',
            'year_of_study': 1
        },
        {
            'student_id': 'H190008E',
            'barcode': '123456789019',
            'first_name': 'Tendai',
            'last_name': 'Mapfumo',
            'email': 'tmapfumo@students.uz.ac.zw',
            'phone': '+263778901234',
            'department': 'Agriculture',
            'year_of_study': 4
        },
        {
            'student_id': 'H190009F',
            'barcode': '123456789020',
            'first_name': 'Fungai',
            'last_name': 'Maziwisa',
            'email': 'fmaziwisa@students.uz.ac.zw',
            'phone': '+263779012345',
            'department': 'Veterinary Science',
            'year_of_study': 2
        },
        {
            'student_id': 'H190010G',
            'barcode': '123456789021',
            'first_name': 'Shamiso',
            'last_name': 'Gwanzura',
            'email': 'sgwanzura@students.uz.ac.zw',
            'phone': '+263770123456',
            'department': 'Education',
            'year_of_study': 3
        }
    ]
    
    added_count = 0
    for student in students_data:
        success = db.add_student(
            student_id=student['student_id'],
            barcode=student['barcode'],
            first_name=student['first_name'],
            last_name=student['last_name'],
            email=student['email'],
            phone=student['phone'],
            department=student['department'],
            year_of_study=student['year_of_study']
        )
        if success:
            added_count += 1
            print(f"✓ Added student: {student['first_name']} {student['last_name']} ({student['student_id']})")
        else:
            print(f"✗ Failed to add student: {student['first_name']} {student['last_name']}")
    
    return added_count

def create_sample_sessions(db: DatabaseManager):
    """Create sample meal sessions"""
    
    # Get current date
    today = datetime.now()
    
    # Create sessions for the current week
    sessions_data = [
        {
            'session_name': 'Breakfast Service',
            'session_date': today.strftime('%Y-%m-%d'),
            'meal_type': 'breakfast',
            'start_time': '07:00',
            'end_time': '09:00'
        },
        {
            'session_name': 'Lunch Service',
            'session_date': today.strftime('%Y-%m-%d'),
            'meal_type': 'lunch',
            'start_time': '12:00',
            'end_time': '14:30'
        },
        {
            'session_name': 'Dinner Service',
            'session_date': today.strftime('%Y-%m-%d'),
            'meal_type': 'dinner',
            'start_time': '18:00',
            'end_time': '20:00'
        }
    ]
    
    # Add sessions for the next few days
    for i in range(1, 7):  # Next 6 days
        future_date = (today + timedelta(days=i)).strftime('%Y-%m-%d')
        
        for meal_type, times in [
            ('breakfast', ('07:00', '09:00')),
            ('lunch', ('12:00', '14:30')),
            ('dinner', ('18:00', '20:00'))
        ]:
            sessions_data.append({
                'session_name': f'{meal_type.capitalize()} Service',
                'session_date': future_date,
                'meal_type': meal_type,
                'start_time': times[0],
                'end_time': times[1]
            })
    
    added_count = 0
    for session in sessions_data:
        session_id = db.create_meal_session(
            session_name=session['session_name'],
            session_date=session['session_date'],
            meal_type=session['meal_type'],
            start_time=session['start_time'],
            end_time=session['end_time']
        )
        if session_id:
            added_count += 1
            print(f"✓ Created session: {session['session_name']} for {session['session_date']}")
    
    return added_count

def create_sample_attendance(db: DatabaseManager):
    """Create some sample attendance records"""
    
    # Get active session or create one for today's lunch
    active_session = db.get_active_session()
    if not active_session:
        # Create and activate today's lunch session
        today = datetime.now().strftime('%Y-%m-%d')
        session_id = db.create_meal_session(
            session_name="Current Lunch Service",
            session_date=today,
            meal_type="lunch",
            start_time="12:00",
            end_time="14:30"
        )
        db.activate_session(session_id)
        active_session = db.get_active_session()
    
    # Get some students and record attendance for a few of them
    students = db.get_all_students()
    if students and active_session:
        # Record attendance for first 3 students
        for i in range(min(3, len(students))):
            student = students[i]
            success = db.record_attendance(
                student_id=student['id'],
                session_id=active_session['id'],
                scanned_by="Sample Data Generator"
            )
            if success:
                print(f"✓ Recorded attendance for: {student['first_name']} {student['last_name']}")

def main():
    """Main function to set up sample data"""
    print("Setting up Meal Attendance System with sample data...")
    print("=" * 60)
    
    # Initialize database
    db = DatabaseManager()
    
    # Create sample students
    print("\n📚 Adding sample students...")
    student_count = create_sample_students(db)
    print(f"Added {student_count} students to the database.")
    
    # Create sample sessions
    print("\n🍽️  Creating sample meal sessions...")
    session_count = create_sample_sessions(db)
    print(f"Created {session_count} meal sessions.")
    
    # Create sample attendance
    print("\n✅ Creating sample attendance records...")
    create_sample_attendance(db)
    
    # Display database statistics
    print("\n📊 Database Statistics:")
    stats = db.get_database_stats()
    print(f"   Total Students: {stats['total_students']}")
    print(f"   Total Sessions: {stats['total_sessions']}")
    print(f"   Today's Attendance: {stats['today_attendance']}")
    
    print("\n🎉 Sample data setup complete!")
    print("\nYou can now test the system with these sample barcodes:")
    print("   Tawanda Moyo: 123456789012")
    print("   Chipo Mukamuri: 123456789013")
    print("   Tinashe Chigumbura: 123456789014")
    print("   (See database.py for more student barcodes)")

if __name__ == "__main__":
    main()