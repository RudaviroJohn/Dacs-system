"""
Main GUI components for the Meal Attendance System
Professional tkinter interface with modern design
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import threading
import time

from database import DatabaseManager
from config import get_config
from utils import Utils, AudioManager
from session_dialogs import SessionDialog, SessionSelectorDialog
from barcode_scanner import ScannerInputWidget, ScannerConfigDialog

class MainWindow:
    """Main application window with professional layout"""
    
    def __init__(self, root):
        """Initialize the main window"""
        self.root = root
        self.config = get_config()
        self.db = DatabaseManager()
        
        # Variables for UI state
        self.current_session = None
        self.scan_count_today = 0
        self.last_scan_result = None
        
        # Create main layout
        self.setup_main_layout()
        self.setup_styles()
        self.load_initial_data()
        
        # Start auto-refresh timer
        self.start_refresh_timer()
    
    def setup_styles(self):
        """Setup custom styles for the application"""
        self.style = ttk.Style()
        
        # Configure custom styles
        self.style.configure('Header.TLabel', 
                           font=('Arial', 18, 'bold'),
                           foreground='#2C3E50')
        
        self.style.configure('Subheader.TLabel',
                           font=('Arial', 12, 'bold'),
                           foreground='#34495E')
        
        self.style.configure('Success.TLabel',
                           font=('Arial', 14, 'bold'),
                           foreground='#27AE60',
                           background='#D5FFDF',
                           padding=10)
        
        self.style.configure('Error.TLabel',
                           font=('Arial', 14, 'bold'),
                           foreground='#E74C3C',
                           background='#FFD5D5',
                           padding=10)
        
        self.style.configure('Warning.TLabel',
                           font=('Arial', 14, 'bold'),
                           foreground='#F39C12',
                           background='#FFF3D5',
                           padding=10)
        
        self.style.configure('Scanner.TEntry',
                           font=('Arial', 16),
                           fieldbackground='#F8F9FA',
                           borderwidth=2)
        
        self.style.configure('Action.TButton',
                           font=('Arial', 10, 'bold'),
                           padding=(20, 10))
    
    def setup_main_layout(self):
        """Create the main application layout"""
        # Main container
        self.main_container = ttk.Frame(self.root, padding="20")
        self.main_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.main_container.columnconfigure(1, weight=1)
        self.main_container.rowconfigure(2, weight=1)
        
        # Create sections
        self.create_header_section()
        self.create_scanning_section()
        self.create_status_section()
        self.create_controls_section()
    
    def create_header_section(self):
        """Create header with title and system info"""
        header_frame = ttk.Frame(self.main_container)
        header_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20))
        header_frame.columnconfigure(0, weight=1)
        
        # Main title
        title_label = ttk.Label(header_frame, 
                               text="University of Zimbabwe", 
                               style='Header.TLabel')
        title_label.grid(row=0, column=0, sticky=tk.W)
        
        subtitle_label = ttk.Label(header_frame, 
                                 text="Meal Attendance Automation System", 
                                 style='Subheader.TLabel')
        subtitle_label.grid(row=1, column=0, sticky=tk.W)
        
        # System status (top right)
        self.status_frame = ttk.Frame(header_frame)
        self.status_frame.grid(row=0, column=1, rowspan=2, sticky=(tk.E, tk.N))
        
        # Current time
        self.time_label = ttk.Label(self.status_frame, font=('Arial', 10))
        self.time_label.grid(row=0, column=0, sticky=tk.E)
        
        # Session status
        self.session_status_label = ttk.Label(self.status_frame, font=('Arial', 10))
        self.session_status_label.grid(row=1, column=0, sticky=tk.E)
        
        self.update_time_display()
    
    def create_scanning_section(self):
        """Create the main barcode scanning interface"""
        scan_frame = ttk.LabelFrame(self.main_container, text="Advanced Barcode Scanner", padding="20")
        scan_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20))
        scan_frame.columnconfigure(0, weight=1)
        
        # Create advanced scanner widget
        self.scanner_widget = ScannerInputWidget(scan_frame, self.handle_barcode_scan, padding="10")
        self.scanner_widget.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # Scan result display
        self.result_frame = ttk.Frame(scan_frame)
        self.result_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(20, 10))
        self.result_frame.columnconfigure(0, weight=1)
        
        self.result_label = ttk.Label(self.result_frame, 
                                    text="Ready to scan...",
                                    font=('Arial', 14),
                                    anchor='center')
        self.result_label.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # Additional scanner controls
        controls_frame = ttk.Frame(scan_frame)
        controls_frame.grid(row=2, column=0, pady=(10, 0))
        
        ttk.Button(controls_frame, 
                  text="Scanner Settings",
                  command=self.open_scanner_settings,
                  style='Action.TButton').grid(row=0, column=0, padx=5)
        
        ttk.Button(controls_frame, 
                  text="Reset Statistics",
                  command=self.reset_scanner_stats,
                  style='Action.TButton').grid(row=0, column=1, padx=5)
    
    def create_status_section(self):
        """Create status and statistics section"""
        # Left side - Session info
        session_frame = ttk.LabelFrame(self.main_container, text="Current Session", padding="15")
        session_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        # Session details
        self.session_name_var = tk.StringVar(value="No active session")
        self.session_date_var = tk.StringVar()
        self.session_type_var = tk.StringVar()
        
        ttk.Label(session_frame, text="Session:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, pady=2)
        ttk.Label(session_frame, textvariable=self.session_name_var, wraplength=200).grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        ttk.Label(session_frame, text="Date:", font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky=tk.W, pady=2)
        ttk.Label(session_frame, textvariable=self.session_date_var).grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        ttk.Label(session_frame, text="Meal:", font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky=tk.W, pady=2)
        ttk.Label(session_frame, textvariable=self.session_type_var).grid(row=2, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        # Right side - Statistics
        stats_frame = ttk.LabelFrame(self.main_container, text="Today's Statistics", padding="15")
        stats_frame.grid(row=2, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Statistics variables
        self.total_students_var = tk.StringVar(value="0")
        self.today_scans_var = tk.StringVar(value="0")
        self.session_scans_var = tk.StringVar(value="0")
        
        ttk.Label(stats_frame, text="Total Students:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, pady=2)
        ttk.Label(stats_frame, textvariable=self.total_students_var).grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        ttk.Label(stats_frame, text="Today's Attendance:", font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky=tk.W, pady=2)
        ttk.Label(stats_frame, textvariable=self.today_scans_var).grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        ttk.Label(stats_frame, text="Current Session:", font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky=tk.W, pady=2)
        ttk.Label(stats_frame, textvariable=self.session_scans_var).grid(row=2, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        self.update_statistics()
    
    def create_controls_section(self):
        """Create control buttons section"""
        controls_frame = ttk.Frame(self.main_container, padding="10")
        controls_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(20, 0))
        
        # Session controls
        session_controls = ttk.LabelFrame(controls_frame, text="Session Controls", padding="10")
        session_controls.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        self.start_session_btn = ttk.Button(session_controls, 
                                          text="Start New Session",
                                          command=self.start_session_dialog)
        self.start_session_btn.grid(row=0, column=0, padx=5)
        
        self.end_session_btn = ttk.Button(session_controls, 
                                        text="End Current Session",
                                        command=self.end_current_session,
                                        state='disabled')
        self.end_session_btn.grid(row=0, column=1, padx=5)
        
        # Data management
        data_controls = ttk.LabelFrame(controls_frame, text="Data Management", padding="10")
        data_controls.grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        ttk.Button(data_controls, 
                  text="Manage Students",
                  command=self.open_student_management).grid(row=0, column=0, padx=5)
        
        ttk.Button(data_controls, 
                  text="View Reports",
                  command=self.open_reports).grid(row=0, column=1, padx=5)
        
        ttk.Button(data_controls, 
                  text="Settings",
                  command=self.open_settings).grid(row=0, column=2, padx=5)
    
    def handle_barcode_scan(self, barcode: str):
        """Handle barcode scan from advanced scanner widget"""
        print(f"Processing barcode: {barcode}")
        
        # Validate barcode format
        if not Utils.validate_barcode(barcode):
            self.show_scan_result("❌ Invalid barcode format", "error")
            return
        
        # Look up student
        student = self.db.get_student_by_barcode(barcode)
        
        if not student:
            self.show_scan_result("❌ Student not found in database", "error")
            return
        
        # Check if session is active
        if not self.current_session:
            self.show_scan_result("⚠️ No active meal session", "warning")
            return
        
        # Check for duplicate attendance
        if self.db.check_attendance_exists(student['id'], self.current_session['id']):
            student_name = Utils.format_student_name(student['first_name'], student['last_name'])
            self.show_scan_result(f"⚠️ {student_name} already recorded today", "warning")
            return
        
        # Record attendance
        success = self.db.record_attendance(student['id'], self.current_session['id'], "Advanced Scanner")
        
        if success:
            student_name = Utils.format_student_name(student['first_name'], student['last_name'])
            self.show_scan_result(f"✅ Meal recorded for {student_name}", "success")
            
            # Update statistics
            self.update_statistics()
            
            # Log the scan
            print(f"Attendance recorded: {student_name} ({student['student_id']}) at {datetime.now()}")
        else:
            self.show_scan_result("❌ Failed to record attendance", "error")
    
    def show_scan_result(self, message, result_type):
        """Display scan result with appropriate styling"""
        self.result_label.configure(text=message)
        
        if result_type == "success":
            self.result_label.configure(style='Success.TLabel')
        elif result_type == "error":
            self.result_label.configure(style='Error.TLabel')
        elif result_type == "warning":
            self.result_label.configure(style='Warning.TLabel')
        else:
            self.result_label.configure(style='TLabel')
        
        # Auto-clear result after 3 seconds
        self.root.after(3000, self.clear_scan_result)
    
    def clear_scan_result(self):
        """Clear scan result display"""
        self.result_label.configure(text="Ready to scan...", style='TLabel')
    
    def open_scanner_settings(self):
        """Open scanner configuration dialog"""
        dialog = ScannerConfigDialog(self.root)
        result = dialog.show()
        
        if result == 'saved':
            # Refresh scanner widget with new settings
            messagebox.showinfo("Settings Updated", "Scanner settings have been updated successfully!")
    
    def reset_scanner_stats(self):
        """Reset scanner statistics"""
        if hasattr(self.scanner_widget, 'scanner'):
            self.scanner_widget.scanner.reset_statistics()
            self.scanner_widget._update_statistics_display({'total_scans': 0, 'successful_scans': 0, 'error_scans': 0, 'success_rate': 0})
            messagebox.showinfo("Statistics Reset", "Scanner statistics have been reset.")
    
    def update_time_display(self):
        """Update current time display"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.time_label.configure(text=f"Current Time: {current_time}")
        
        # Schedule next update
        self.root.after(1000, self.update_time_display)
    
    def update_session_display(self):
        """Update session information display"""
        if self.current_session:
            self.session_name_var.set(self.current_session['session_name'])
            self.session_date_var.set(self.current_session['session_date'])
            self.session_type_var.set(Utils.get_meal_type_display(self.current_session['meal_type']))
            self.session_status_label.configure(text="Session: ACTIVE", foreground='green')
            self.end_session_btn.configure(state='normal')
        else:
            self.session_name_var.set("No active session")
            self.session_date_var.set("")
            self.session_type_var.set("")
            self.session_status_label.configure(text="Session: INACTIVE", foreground='red')
            self.end_session_btn.configure(state='disabled')
    
    def update_statistics(self):
        """Update statistics display"""
        stats = self.db.get_database_stats()
        
        self.total_students_var.set(str(stats['total_students']))
        self.today_scans_var.set(str(stats['today_attendance']))
        
        # Get current session attendance
        if self.current_session:
            session_attendance = self.db.get_session_attendance(self.current_session['id'])
            self.session_scans_var.set(str(len(session_attendance)))
        else:
            self.session_scans_var.set("0")
    
    def load_initial_data(self):
        """Load initial data and set up session"""
        # Check for active session
        self.current_session = self.db.get_active_session()
        self.update_session_display()
        self.update_statistics()
    
    def start_refresh_timer(self):
        """Start automatic refresh timer"""
        def refresh_data():
            self.update_statistics()
            # Schedule next refresh in 30 seconds
            self.root.after(30000, refresh_data)
        
        # Start first refresh after 30 seconds
        self.root.after(30000, refresh_data)
    
    def start_session_dialog(self):
        """Open dialog to start new session"""
        dialog = SessionDialog(self.root, self.db)
        result, session_id = dialog.show()
        
        if result == 'created' and session_id:
            # Refresh session display
            self.current_session = self.db.get_active_session()
            self.update_session_display()
            self.update_statistics()
    
    def end_current_session(self):
        """End current active session"""
        if self.current_session:
            if messagebox.askyesno("Confirm", "Are you sure you want to end the current session?"):
                # Deactivate session
                success = self.db.activate_session(0)  # Deactivate all
                if success:
                    self.current_session = None
                    self.update_session_display()
                    messagebox.showinfo("Success", "Session ended successfully!")
                else:
                    messagebox.showerror("Error", "Failed to end session.")
    
    def open_student_management(self):
        """Open student management interface"""
        messagebox.showinfo("Coming Soon", "Student management will be implemented in Phase 5.")
    
    def open_reports(self):
        """Open reports interface"""
        messagebox.showinfo("Coming Soon", "Reporting features will be implemented in Phase 7.")
    
    def open_settings(self):
        """Open settings interface"""
        # For now, open scanner settings as a preview
        dialog = ScannerConfigDialog(self.root)
        result = dialog.show()
        
        if result == 'saved':
            messagebox.showinfo("Settings Updated", "Scanner settings have been updated successfully!\n\nMore settings options will be available in future phases.")


if __name__ == "__main__":
    # Test the main window
    root = tk.Tk()
    root.title("UZ Meal Attendance System")
    Utils.center_window(root, 1000, 700)
    
    app = MainWindow(root)
    root.mainloop()