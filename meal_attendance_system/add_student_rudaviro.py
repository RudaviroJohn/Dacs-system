"""
Add new student: Rudaviro John to the database
"""

from database import DatabaseManager

def add_rudaviro_john():
    """Add Rudaviro John to the database"""
    
    # Initialize database
    db = DatabaseManager()
    
    # Student details
    student_data = {
        'student_id': 'R2420436',
        'barcode': '27092420436',
        'first_name': 'Rudaviro',
        'last_name': 'John',
        'email': 'johnrudaviro@gmail.com',
        'phone': '0713671755',
        'department': 'HCS',
        'year_of_study': None  # Not provided, will be NULL
    }
    
    print("Adding new student to the database...")
    print(f"Student ID: {student_data['student_id']}")
    print(f"Name: {student_data['first_name']} {student_data['last_name']}")
    print(f"Barcode: {student_data['barcode']}")
    print(f"Email: {student_data['email']}")
    print(f"Phone: {student_data['phone']}")
    print(f"Department: {student_data['department']}")
    
    # Add student to database
    success = db.add_student(
        student_id=student_data['student_id'],
        barcode=student_data['barcode'],
        first_name=student_data['first_name'],
        last_name=student_data['last_name'],
        email=student_data['email'],
        phone=student_data['phone'],
        department=student_data['department'],
        year_of_study=student_data['year_of_study']
    )
    
    if success:
        print("✅ Student added successfully!")
        
        # Verify the addition by looking up the student
        student = db.get_student_by_barcode(student_data['barcode'])
        if student:
            print("\n📋 Verification - Student found in database:")
            print(f"   ID: {student['id']}")
            print(f"   Student ID: {student['student_id']}")
            print(f"   Name: {student['first_name']} {student['last_name']}")
            print(f"   Barcode: {student['barcode']}")
            print(f"   Email: {student['email']}")
            print(f"   Phone: {student['phone']}")
            print(f"   Department: {student['department']}")
            print(f"   Year of Study: {student['year_of_study']}")
            print(f"   Active: {student['is_active']}")
        else:
            print("⚠️ Warning: Student was added but verification lookup failed")
        
        # Update database statistics
        stats = db.get_database_stats()
        print(f"\n📊 Updated Database Statistics:")
        print(f"   Total Students: {stats['total_students']}")
        print(f"   Total Sessions: {stats['total_sessions']}")
        print(f"   Today's Attendance: {stats['today_attendance']}")
        
    else:
        print("❌ Failed to add student!")
        print("   This could be due to:")
        print("   - Duplicate student ID")
        print("   - Duplicate barcode")
        print("   - Database connection issue")
        
        # Check if student ID already exists
        existing_students = db.get_all_students()
        for student in existing_students:
            if student['student_id'] == student_data['student_id']:
                print(f"   ⚠️ Student ID '{student_data['student_id']}' already exists for {student['first_name']} {student['last_name']}")
            if student['barcode'] == student_data['barcode']:
                print(f"   ⚠️ Barcode '{student_data['barcode']}' already exists for {student['first_name']} {student['last_name']}")

if __name__ == "__main__":
    add_rudaviro_john()