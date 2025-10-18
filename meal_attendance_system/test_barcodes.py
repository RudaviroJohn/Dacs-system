#!/usr/bin/env python3
"""
Test barcode scanner with all student barcodes
"""

from database import DatabaseManager
import sys

def test_all_student_barcodes():
    """Test all student barcodes in the database"""
    try:
        # Initialize database connection
        db = DatabaseManager()
        
        print("📋 Testing all student barcodes in the database...")
        print("=" * 60)
        
        # Get all students
        students = db.get_all_students()
        
        if not students:
            print("❌ No students found in database!")
            return False
        
        print(f"Found {len(students)} students in database:")
        print()
        
        # Test each student's barcode
        all_working = True
        for i, student in enumerate(students, 1):
            student_id = student['student_id']
            barcode = student['barcode']
            first_name = student['first_name']
            last_name = student['last_name']
            department = student['department']
            
            print(f"{i:2d}. Testing: {first_name} {last_name}")
            print(f"    Student ID: {student_id}")
            print(f"    Barcode: {barcode}")
            print(f"    Department: {department}")
            
            # Test barcode lookup
            found_student = db.get_student_by_barcode(barcode)
            
            if found_student:
                if found_student['id'] == student['id']:
                    print(f"    ✅ Barcode lookup: SUCCESS")
                else:
                    print(f"    ❌ Barcode lookup: MISMATCH (found different student)")
                    all_working = False
            else:
                print(f"    ❌ Barcode lookup: FAILED (student not found)")
                all_working = False
            
            print()
        
        print("=" * 60)
        if all_working:
            print("🎉 ALL STUDENT BARCODES ARE WORKING CORRECTLY!")
            print("   All barcodes can be found in the database.")
        else:
            print("❌ SOME BARCODE ISSUES DETECTED!")
            print("   Check the failed entries above.")
        
        print()
        print("🔍 Database Statistics:")
        stats = db.get_database_stats()
        print(f"   Total Students: {stats['total_students']}")
        print(f"   Total Sessions: {stats['total_sessions']}")
        print(f"   Today's Attendance: {stats['today_attendance']}")
        
        return all_working
        
    except Exception as e:
        print(f"❌ Error testing barcodes: {e}")
        return False

def test_specific_barcodes():
    """Test the specific barcodes mentioned"""
    db = DatabaseManager()
    
    test_barcodes = [
        "27092420436",  # Rudaviro John
        "27092420251",  # Trevor Mhlanga 
        "27092420444"   # Takudzwa Pablo Magawagawa
    ]
    
    print("\n🔍 Testing specific problem barcodes:")
    print("=" * 50)
    
    for barcode in test_barcodes:
        print(f"Testing barcode: {barcode}")
        student = db.get_student_by_barcode(barcode)
        
        if student:
            print(f"  ✅ Found: {student['first_name']} {student['last_name']}")
            print(f"      ID: {student['student_id']}")
            print(f"      Department: {student['department']}")
        else:
            print(f"  ❌ NOT FOUND in database!")
        print()

if __name__ == "__main__":
    print("🔍 BARCODE SCANNER TEST UTILITY")
    print("=" * 60)
    
    # Test all students
    success = test_all_student_barcodes()
    
    # Test specific barcodes
    test_specific_barcodes()
    
    if success:
        print("\n✅ All tests passed! Scanner should work for all students.")
    else:
        print("\n❌ Some tests failed. Check the database entries.")