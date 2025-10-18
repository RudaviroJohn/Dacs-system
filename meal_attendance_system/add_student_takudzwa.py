#!/usr/bin/env python3
"""
Add Takudzwa Pablo Magawagawa to the meal attendance system database
"""

from database import DatabaseManager
import sys

def add_takudzwa_magawagawa():
    """Add Takudzwa Pablo Magawagawa to the database"""
    try:
        # Initialize database connection
        db = DatabaseManager()
        
        # Student details
        student_id = "R2420444"
        barcode = "27092420444"
        first_name = "Takudzwa Pablo"
        last_name = "Magawagawa"
        email = "takudzwamagawagawa@gmail.com"
        phone = "0780697249"
        department = "HCS"
        
        print("Database initialized successfully!")
        print("Adding new student to the database...")
        print(f"Student ID: {student_id}")
        print(f"Name: {first_name} {last_name}")
        print(f"Barcode: {barcode}")
        print(f"Email: {email}")
        print(f"Phone: {phone}")
        print(f"Department: {department}")
        
        # Add the student to the database
        success = db.add_student(
            student_id=student_id,
            barcode=barcode,
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            department=department
        )
        
        if success:
            print("✅ Student added successfully!")
            
            # Verify the student was added by looking them up
            student = db.get_student_by_barcode(barcode)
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
                print("❌ Error: Could not verify student was added")
                return False
                
            # Show updated database statistics
            stats = db.get_database_stats()
            print(f"\n📊 Updated Database Statistics:")
            print(f"   Total Students: {stats['total_students']}")
            print(f"   Total Sessions: {stats['total_sessions']}")
            print(f"   Today's Attendance: {stats['today_attendance']}")
            
            return True
            
        else:
            print("❌ Failed to add student. Student ID or barcode may already exist.")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    success = add_takudzwa_magawagawa()
    if success:
        print("\n🎉 Takudzwa Pablo Magawagawa has been successfully added to the meal attendance system!")
        print("   The student can now be scanned using barcode: 27092420444")
    else:
        print("\n❌ Failed to add Takudzwa Pablo Magawagawa to the database.")
        sys.exit(1)