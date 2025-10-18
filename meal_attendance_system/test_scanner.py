#!/usr/bin/env python3
"""
Simple barcode scanner test
"""

import tkinter as tk
from tkinter import ttk
from barcode_scanner import ScannerInputWidget
from database import DatabaseManager

class SimpleScannerTest:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Barcode Scanner Test")
        self.root.geometry("600x400")
        
        self.db = DatabaseManager()
        
        # Main frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(expand=True, fill='both')
        
        # Title
        title_label = ttk.Label(main_frame, 
                               text="Barcode Scanner Test", 
                               font=('Arial', 16, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # Scanner widget
        self.scanner_widget = ScannerInputWidget(main_frame, self.handle_scan)
        self.scanner_widget.pack(expand=True, fill='both', pady=(0, 20))
        
        # Results display
        self.result_var = tk.StringVar(value="Ready to scan...")
        result_label = ttk.Label(main_frame, 
                                textvariable=self.result_var,
                                font=('Arial', 12),
                                wraplength=500)
        result_label.pack(pady=(0, 20))
        
        # Test buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack()
        
        ttk.Button(button_frame, 
                  text="Test Rudaviro (27092420436)",
                  command=lambda: self.test_barcode("27092420436")).pack(side='left', padx=5)
        
        ttk.Button(button_frame, 
                  text="Test Trevor (27092420251)",
                  command=lambda: self.test_barcode("27092420251")).pack(side='left', padx=5)
        
        ttk.Button(button_frame, 
                  text="Test Takudzwa (27092420444)",
                  command=lambda: self.test_barcode("27092420444")).pack(side='left', padx=5)
        
        print("Scanner test window ready!")
        print("Try scanning or typing any of these barcodes:")
        print("- 27092420436 (Rudaviro John)")
        print("- 27092420251 (Trevor Mhlanga)")
        print("- 27092420444 (Takudzwa Pablo Magawagawa)")
        print("- Any other student barcode from the database")
    
    def handle_scan(self, barcode):
        """Handle scanned barcode"""
        print(f"\n🔍 Scanned barcode: '{barcode}'")
        
        # Look up student
        student = self.db.get_student_by_barcode(barcode)
        
        if student:
            name = f"{student['first_name']} {student['last_name']}"
            result = f"✅ FOUND: {name}\n"
            result += f"Student ID: {student['student_id']}\n"
            result += f"Department: {student['department']}\n"
            result += f"Barcode: {student['barcode']}"
            print(f"✅ Found student: {name} ({student['student_id']})")
        else:
            result = f"❌ Student not found for barcode: {barcode}"
            print(f"❌ Student not found for barcode: {barcode}")
        
        self.result_var.set(result)
        
        # Clear result after 5 seconds
        self.root.after(5000, lambda: self.result_var.set("Ready to scan..."))
    
    def test_barcode(self, barcode):
        """Test a specific barcode"""
        print(f"Testing barcode: {barcode}")
        self.handle_scan(barcode)
    
    def run(self):
        """Run the test application"""
        self.root.mainloop()

if __name__ == "__main__":
    app = SimpleScannerTest()
    app.run()