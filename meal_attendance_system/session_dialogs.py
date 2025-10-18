"""
Session management dialogs for the Meal Attendance System
Handles creating, starting, and managing meal sessions
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date, timedelta
from typing import Optional

from database import DatabaseManager
from config import get_config
from utils import Utils

class SessionDialog:
    """Dialog for starting new meal sessions"""
    
    def __init__(self, parent, db: DatabaseManager):
        """Initialize session dialog"""
        self.parent = parent
        self.db = db
        self.config = get_config()
        
        # Result variables
        self.result = None
        self.session_id = None
        
        # Create dialog
        self.create_dialog()
    
    def create_dialog(self):
        """Create the session dialog window"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("Start New Meal Session")
        self.dialog.resizable(False, False)
        self.dialog.grab_set()  # Make dialog modal
        
        # Center the dialog
        Utils.center_window(self.dialog, 450, 350)
        
        # Main frame
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, 
                               text="Create New Meal Session",
                               font=('Arial', 14, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Session name
        ttk.Label(main_frame, text="Session Name:", font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.session_name_var = tk.StringVar()
        session_name_entry = ttk.Entry(main_frame, textvariable=self.session_name_var, width=30)
        session_name_entry.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        # Auto-generate session name based on current time
        current_meal = Utils.get_current_meal_type()
        today_str = date.today().strftime('%Y-%m-%d')
        default_name = f"{current_meal.title()} Service - {today_str}"
        self.session_name_var.set(default_name)
        
        # Session date
        ttk.Label(main_frame, text="Date:", font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.session_date_var = tk.StringVar(value=today_str)
        date_entry = ttk.Entry(main_frame, textvariable=self.session_date_var, width=30)
        date_entry.grid(row=2, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        # Meal type
        ttk.Label(main_frame, text="Meal Type:", font=('Arial', 10, 'bold')).grid(row=3, column=0, sticky=tk.W, pady=5)
        self.meal_type_var = tk.StringVar(value=current_meal)
        meal_combo = ttk.Combobox(main_frame, textvariable=self.meal_type_var, 
                                 values=['breakfast', 'lunch', 'dinner'],
                                 state='readonly', width=27)
        meal_combo.grid(row=3, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        # Time frame
        time_frame = ttk.LabelFrame(main_frame, text="Session Times", padding="10")
        time_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=15)
        
        # Start time
        ttk.Label(time_frame, text="Start Time:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.start_time_var = tk.StringVar()
        start_time_entry = ttk.Entry(time_frame, textvariable=self.start_time_var, width=10)
        start_time_entry.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        # End time
        ttk.Label(time_frame, text="End Time:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.end_time_var = tk.StringVar()
        end_time_entry = ttk.Entry(time_frame, textvariable=self.end_time_var, width=10)
        end_time_entry.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        # Set default times based on meal type
        self.update_default_times()
        
        # Bind meal type change to update times
        meal_combo.bind('<<ComboboxSelected>>', self.on_meal_type_change)
        
        # Auto-activation option
        self.auto_activate_var = tk.BooleanVar(value=True)
        auto_check = ttk.Checkbutton(main_frame, 
                                   text="Activate session immediately after creation",
                                   variable=self.auto_activate_var)
        auto_check.grid(row=5, column=0, columnspan=2, sticky=tk.W, pady=10)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=(20, 0))
        
        ttk.Button(button_frame, text="Create Session", 
                  command=self.create_session, 
                  width=15).grid(row=0, column=0, padx=5)
        
        ttk.Button(button_frame, text="Cancel", 
                  command=self.cancel, 
                  width=15).grid(row=0, column=1, padx=5)
        
        # Focus on session name
        session_name_entry.focus()
        session_name_entry.select_range(0, tk.END)
    
    def update_default_times(self):
        """Update default times based on selected meal type"""
        meal_type = self.meal_type_var.get()
        default_times = self.config.get('meals.default_meal_times', {})
        
        if meal_type in default_times:
            times = default_times[meal_type]
            self.start_time_var.set(times.get('start', '12:00'))
            self.end_time_var.set(times.get('end', '14:30'))
    
    def on_meal_type_change(self, event=None):
        """Handle meal type selection change"""
        self.update_default_times()
        
        # Update session name
        meal_type = self.meal_type_var.get()
        session_date = self.session_date_var.get()
        new_name = f"{meal_type.title()} Service - {session_date}"
        self.session_name_var.set(new_name)
    
    def validate_inputs(self) -> bool:
        """Validate form inputs"""
        # Session name
        if not self.session_name_var.get().strip():
            messagebox.showerror("Validation Error", "Session name is required.")
            return False
        
        # Date validation
        date_str = self.session_date_var.get().strip()
        if not date_str:
            messagebox.showerror("Validation Error", "Session date is required.")
            return False
        
        try:
            session_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            # Don't allow past dates (except today)
            if session_date < date.today():
                messagebox.showerror("Validation Error", "Session date cannot be in the past.")
                return False
        except ValueError:
            messagebox.showerror("Validation Error", "Invalid date format. Use YYYY-MM-DD.")
            return False
        
        # Time validation
        start_time = self.start_time_var.get().strip()
        end_time = self.end_time_var.get().strip()
        
        if start_time:
            try:
                datetime.strptime(start_time, '%H:%M')
            except ValueError:
                messagebox.showerror("Validation Error", "Invalid start time format. Use HH:MM.")
                return False
        
        if end_time:
            try:
                datetime.strptime(end_time, '%H:%M')
            except ValueError:
                messagebox.showerror("Validation Error", "Invalid end time format. Use HH:MM.")
                return False
        
        return True
    
    def create_session(self):
        """Create new meal session"""
        if not self.validate_inputs():
            return
        
        try:
            # Create session in database
            session_id = self.db.create_meal_session(
                session_name=self.session_name_var.get().strip(),
                session_date=self.session_date_var.get().strip(),
                meal_type=self.meal_type_var.get(),
                start_time=self.start_time_var.get().strip() or None,
                end_time=self.end_time_var.get().strip() or None
            )
            
            if session_id:
                self.session_id = session_id
                
                # Auto-activate if requested
                if self.auto_activate_var.get():
                    success = self.db.activate_session(session_id)
                    if success:
                        messagebox.showinfo("Success", 
                                          f"Session '{self.session_name_var.get()}' created and activated successfully!")
                    else:
                        messagebox.showwarning("Partial Success", 
                                             "Session created but failed to activate. You can activate it manually.")
                else:
                    messagebox.showinfo("Success", 
                                      f"Session '{self.session_name_var.get()}' created successfully!")
                
                self.result = 'created'
                self.dialog.destroy()
            else:
                messagebox.showerror("Error", "Failed to create session. Please try again.")
                
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred while creating the session: {str(e)}")
    
    def cancel(self):
        """Cancel dialog"""
        self.result = 'cancelled'
        self.dialog.destroy()
    
    def show(self) -> tuple:
        """Show dialog and return result"""
        self.dialog.wait_window()
        return self.result, self.session_id


class SessionSelectorDialog:
    """Dialog for selecting existing sessions to activate"""
    
    def __init__(self, parent, db: DatabaseManager):
        """Initialize session selector dialog"""
        self.parent = parent
        self.db = db
        
        # Result variables
        self.result = None
        self.selected_session = None
        
        # Create dialog
        self.create_dialog()
    
    def create_dialog(self):
        """Create the session selector dialog"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("Select Session to Activate")
        self.dialog.resizable(True, True)
        self.dialog.grab_set()
        
        # Center the dialog
        Utils.center_window(self.dialog, 600, 400)
        
        # Main frame
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Configure dialog grid
        self.dialog.columnconfigure(0, weight=1)
        self.dialog.rowconfigure(0, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, 
                               text="Select Session to Activate",
                               font=('Arial', 14, 'bold'))
        title_label.grid(row=0, column=0, pady=(0, 20))
        
        # Sessions list
        list_frame = ttk.LabelFrame(main_frame, text="Available Sessions", padding="10")
        list_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 20))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        
        # Treeview for sessions
        columns = ('Date', 'Meal Type', 'Session Name', 'Times')
        self.tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        # Configure columns
        self.tree.heading('Date', text='Date')
        self.tree.heading('Meal Type', text='Meal Type')
        self.tree.heading('Session Name', text='Session Name')
        self.tree.heading('Times', text='Times')
        
        self.tree.column('Date', width=100)
        self.tree.column('Meal Type', width=80)
        self.tree.column('Session Name', width=200)
        self.tree.column('Times', width=120)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(list_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Grid treeview and scrollbars
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # Load sessions
        self.load_sessions()
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, pady=(10, 0))
        
        ttk.Button(button_frame, text="Activate Selected", 
                  command=self.activate_selected, 
                  width=15).grid(row=0, column=0, padx=5)
        
        ttk.Button(button_frame, text="Cancel", 
                  command=self.cancel, 
                  width=15).grid(row=0, column=1, padx=5)
    
    def load_sessions(self):
        """Load available sessions into the tree"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Get recent sessions (last 7 days and future)
        today = date.today()
        week_ago = today - timedelta(days=7)
        
        # This is a simplified version - you'd implement get_sessions_by_date_range in DatabaseManager
        # For now, we'll show a message
        self.tree.insert('', tk.END, values=('2025-10-18', 'lunch', 'Current Lunch Service', '12:00 - 14:30'))
        self.tree.insert('', tk.END, values=('2025-10-18', 'dinner', 'Dinner Service', '18:00 - 20:00'))
        self.tree.insert('', tk.END, values=('2025-10-19', 'breakfast', 'Breakfast Service', '07:00 - 09:00'))
    
    def activate_selected(self):
        """Activate the selected session"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Selection Required", "Please select a session to activate.")
            return
        
        # For now, just show success message
        messagebox.showinfo("Success", "Session activation will be implemented with full database integration.")
        self.result = 'activated'
        self.dialog.destroy()
    
    def cancel(self):
        """Cancel dialog"""
        self.result = 'cancelled'
        self.dialog.destroy()
    
    def show(self) -> str:
        """Show dialog and return result"""
        self.dialog.wait_window()
        return self.result


if __name__ == "__main__":
    # Test the dialogs
    root = tk.Tk()
    root.withdraw()  # Hide main window
    
    db = DatabaseManager()
    
    dialog = SessionDialog(root, db)
    result, session_id = dialog.show()
    
    print(f"Dialog result: {result}, Session ID: {session_id}")
    
    root.destroy()