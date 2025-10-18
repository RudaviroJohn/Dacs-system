"""
Scanner Testing Utility
Test various barcode scanner scenarios and configurations
"""

from barcode_scanner import BarcodeScanner, ScannerInputWidget
from database import DatabaseManager
from config import get_config
import tkinter as tk
from tkinter import ttk
import time

class ScannerTester:
    """Test utility for barcode scanner functionality"""
    
    def __init__(self):
        self.db = DatabaseManager()
        self.config = get_config()
        
        # Test data
        self.test_barcodes = [
            "123456789012",  # Valid - Tawanda Moyo
            "123456789013",  # Valid - Chipo Mukamuri
            "123456789014",  # Valid - Tinashe Chigumbura
            "123456789015",  # Valid - Rumbidzai Nhongo
            "999999999999",  # Invalid - Not in database
            "12345",         # Invalid - Too short
            "abcdefghijkl",  # Invalid - Not numeric
            "",              # Invalid - Empty
            "123456789012",  # Duplicate test
        ]
        
        self.test_results = []
    
    def run_automated_tests(self):
        """Run automated scanner tests"""
        print("Running Automated Barcode Scanner Tests")
        print("=" * 50)
        
        # Test barcode validation
        self._test_barcode_validation()
        
        # Test database lookups
        self._test_database_lookups()
        
        # Test attendance recording
        self._test_attendance_recording()
        
        # Print summary
        self._print_test_summary()
    
    def _test_barcode_validation(self):
        """Test barcode format validation"""
        print("\n1. Testing Barcode Validation:")
        
        test_cases = [
            ("123456789012", True, "Valid 12-digit barcode"),
            ("12345", False, "Too short"),
            ("abcdefghijkl", False, "Non-numeric"),
            ("", False, "Empty barcode"),
            ("12345678901234567890123", False, "Too long"),
            ("123456789", True, "Valid 9-digit barcode"),
        ]
        
        for barcode, expected, description in test_cases:
            from utils import Utils
            result = Utils.validate_barcode(barcode)
            status = "✅ PASS" if result == expected else "❌ FAIL"
            print(f"   {status} {description}: '{barcode}' -> {result}")
            
            self.test_results.append({
                'test': 'validation',
                'input': barcode,
                'expected': expected,
                'actual': result,
                'passed': result == expected
            })
    
    def _test_database_lookups(self):
        """Test student database lookups"""
        print("\n2. Testing Database Lookups:")
        
        test_cases = [
            ("123456789012", True, "Tawanda Moyo"),
            ("123456789013", True, "Chipo Mukamuri"), 
            ("999999999999", False, "Non-existent student"),
            ("000000000000", False, "Invalid student"),
        ]
        
        for barcode, should_exist, description in test_cases:
            student = self.db.get_student_by_barcode(barcode)
            exists = student is not None
            status = "✅ PASS" if exists == should_exist else "❌ FAIL"
            
            if student:
                name = f"{student['first_name']} {student['last_name']}"
                print(f"   {status} {description}: Found {name}")
            else:
                print(f"   {status} {description}: Not found")
            
            self.test_results.append({
                'test': 'lookup',
                'input': barcode,
                'expected': should_exist,
                'actual': exists,
                'passed': exists == should_exist
            })
    
    def _test_attendance_recording(self):
        """Test attendance recording functionality"""
        print("\n3. Testing Attendance Recording:")
        
        # Ensure we have an active session
        active_session = self.db.get_active_session()
        if not active_session:
            print("   ⚠️  No active session - creating test session")
            from datetime import date
            session_id = self.db.create_meal_session(
                "Test Session",
                date.today().strftime('%Y-%m-%d'),
                "lunch",
                "12:00",
                "14:00"
            )
            self.db.activate_session(session_id)
            active_session = self.db.get_active_session()
        
        if not active_session:
            print("   ❌ Could not create active session")
            return
        
        print(f"   Using session: {active_session['session_name']}")
        
        # Test attendance recording
        test_student = self.db.get_student_by_barcode("123456789012")  # Tawanda
        if test_student:
            # First scan should succeed
            success1 = self.db.record_attendance(test_student['id'], active_session['id'], "Test")
            status1 = "✅ PASS" if success1 else "❌ FAIL"
            print(f"   {status1} First scan: {success1}")
            
            # Second scan should fail (duplicate)
            success2 = self.db.record_attendance(test_student['id'], active_session['id'], "Test")
            status2 = "✅ PASS" if not success2 else "❌ FAIL"
            print(f"   {status2} Duplicate scan prevention: {not success2}")
            
            self.test_results.extend([
                {'test': 'attendance', 'input': 'first_scan', 'expected': True, 'actual': success1, 'passed': success1},
                {'test': 'attendance', 'input': 'duplicate', 'expected': False, 'actual': success2, 'passed': not success2}
            ])
    
    def _print_test_summary(self):
        """Print test summary"""
        print("\n" + "=" * 50)
        print("TEST SUMMARY")
        print("=" * 50)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for r in self.test_results if r['passed'])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests} ✅")
        print(f"Failed: {failed_tests} ❌")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            print("\nFailed Tests:")
            for result in self.test_results:
                if not result['passed']:
                    print(f"   ❌ {result['test']}: {result['input']} (expected {result['expected']}, got {result['actual']})")
    
    def create_interactive_tester(self):
        """Create interactive GUI tester"""
        root = tk.Tk()
        root.title("Barcode Scanner Interactive Tester")
        root.geometry("600x500")
        
        # Main frame
        main_frame = ttk.Frame(root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        
        # Title
        ttk.Label(main_frame, 
                 text="Barcode Scanner Interactive Tester", 
                 font=('Arial', 16, 'bold')).grid(row=0, column=0, pady=(0, 20))
        
        # Scanner widget
        def handle_scan(barcode):
            self._handle_test_scan(barcode, results_text)
        
        scanner_widget = ScannerInputWidget(main_frame, handle_scan, padding="10")
        scanner_widget.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 20))
        
        # Quick test buttons
        button_frame = ttk.LabelFrame(main_frame, text="Quick Tests", padding="10")
        button_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 20))
        
        ttk.Button(button_frame, text="Test Valid Barcode", 
                  command=lambda: handle_scan("123456789012")).grid(row=0, column=0, padx=5)
        ttk.Button(button_frame, text="Test Invalid Barcode", 
                  command=lambda: handle_scan("999999999999")).grid(row=0, column=1, padx=5)
        ttk.Button(button_frame, text="Test Duplicate Scan", 
                  command=lambda: handle_scan("123456789012")).grid(row=0, column=2, padx=5)
        
        # Results display
        results_frame = ttk.LabelFrame(main_frame, text="Test Results", padding="10")
        results_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        results_text = tk.Text(results_frame, height=10, width=70)
        scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=results_text.yview)
        results_text.configure(yscrollcommand=scrollbar.set)
        
        results_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Control buttons
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=4, column=0, pady=(10, 0))
        
        ttk.Button(control_frame, text="Run Automated Tests", 
                  command=lambda: self._run_automated_in_gui(results_text)).grid(row=0, column=0, padx=5)
        ttk.Button(control_frame, text="Clear Results", 
                  command=lambda: results_text.delete(1.0, tk.END)).grid(row=0, column=1, padx=5)
        
        # Initial message
        results_text.insert(tk.END, "Barcode Scanner Interactive Tester Ready!\n")
        results_text.insert(tk.END, "Scan a barcode or use the quick test buttons.\n\n")
        results_text.insert(tk.END, "Sample test barcodes:\n")
        results_text.insert(tk.END, "  123456789012 - Tawanda Moyo (valid)\n")
        results_text.insert(tk.END, "  123456789013 - Chipo Mukamuri (valid)\n")
        results_text.insert(tk.END, "  999999999999 - Invalid student\n\n")
        
        root.mainloop()
    
    def _handle_test_scan(self, barcode: str, results_text: tk.Text):
        """Handle barcode scan in interactive tester"""
        timestamp = time.strftime("%H:%M:%S")
        results_text.insert(tk.END, f"[{timestamp}] Scanning: {barcode}\n")
        
        # Test validation
        from utils import Utils
        if not Utils.validate_barcode(barcode):
            results_text.insert(tk.END, "   ❌ Invalid barcode format\n\n")
            results_text.see(tk.END)
            return
        
        # Test database lookup
        student = self.db.get_student_by_barcode(barcode)
        if not student:
            results_text.insert(tk.END, "   ❌ Student not found in database\n\n")
            results_text.see(tk.END)
            return
        
        name = f"{student['first_name']} {student['last_name']}"
        results_text.insert(tk.END, f"   ✅ Student found: {name}\n")
        
        # Test attendance recording
        active_session = self.db.get_active_session()
        if not active_session:
            results_text.insert(tk.END, "   ⚠️  No active session\n\n")
            results_text.see(tk.END)
            return
        
        # Check if already recorded
        if self.db.check_attendance_exists(student['id'], active_session['id']):
            results_text.insert(tk.END, f"   ⚠️  {name} already recorded today\n\n")
        else:
            success = self.db.record_attendance(student['id'], active_session['id'], "Interactive Test")
            if success:
                results_text.insert(tk.END, f"   ✅ Attendance recorded for {name}\n\n")
            else:
                results_text.insert(tk.END, f"   ❌ Failed to record attendance\n\n")
        
        results_text.see(tk.END)
    
    def _run_automated_in_gui(self, results_text: tk.Text):
        """Run automated tests in GUI"""
        results_text.insert(tk.END, "\n" + "="*50 + "\n")
        results_text.insert(tk.END, "RUNNING AUTOMATED TESTS\n")
        results_text.insert(tk.END, "="*50 + "\n")
        
        # Redirect output to GUI
        original_print = print
        
        def gui_print(*args, **kwargs):
            message = " ".join(str(arg) for arg in args) + "\n"
            results_text.insert(tk.END, message)
            results_text.see(tk.END)
            results_text.update()
        
        # Temporarily replace print
        import builtins
        builtins.print = gui_print
        
        try:
            self.run_automated_tests()
        finally:
            # Restore original print
            builtins.print = original_print


if __name__ == "__main__":
    tester = ScannerTester()
    
    # Run automated tests
    print("Starting Scanner Tests...")
    tester.run_automated_tests()
    
    # Start interactive tester
    print("\nStarting Interactive Tester...")
    tester.create_interactive_tester()