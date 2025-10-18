"""
Utility functions for the Meal Attendance System
Common helper functions and utilities
"""

import os
import shutil
import csv
from datetime import datetime, date
from typing import List, Dict, Any, Optional
import tkinter as tk
from tkinter import messagebox
from database import DatabaseManager
from config import get_config

class Utils:
    """Utility class with common helper functions"""
    
    @staticmethod
    def validate_barcode(barcode: str) -> bool:
        """Validate barcode format"""
        if not barcode:
            return False
        
        # Remove whitespace
        barcode = barcode.strip()
        
        # Check length
        config = get_config()
        min_length = config.get('scanner.barcode_length', 12)
        
        if len(barcode) < 8 or len(barcode) > 20:
            return False
        
        # Check if all characters are digits (for numeric barcodes)
        # You can modify this based on your barcode format
        return barcode.isdigit()
    
    @staticmethod
    def format_student_name(first_name: str, last_name: str) -> str:
        """Format student name for display"""
        return f"{first_name} {last_name}"
    
    @staticmethod
    def format_datetime(dt: datetime, format_type: str = 'full') -> str:
        """Format datetime for display"""
        if isinstance(dt, str):
            try:
                dt = datetime.fromisoformat(dt.replace('Z', '+00:00'))
            except:
                return dt
        
        if format_type == 'date':
            return dt.strftime('%Y-%m-%d')
        elif format_type == 'time':
            return dt.strftime('%H:%M:%S')
        elif format_type == 'short':
            return dt.strftime('%m/%d %H:%M')
        else:  # full
            return dt.strftime('%Y-%m-%d %H:%M:%S')
    
    @staticmethod
    def get_meal_type_display(meal_type: str) -> str:
        """Get formatted meal type for display"""
        meal_types = {
            'breakfast': 'Breakfast',
            'lunch': 'Lunch', 
            'dinner': 'Dinner'
        }
        return meal_types.get(meal_type.lower(), meal_type.title())
    
    @staticmethod
    def create_backup_filename(prefix: str = 'backup') -> str:
        """Create backup filename with timestamp"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        return f"{prefix}_{timestamp}.db"
    
    @staticmethod
    def ensure_directory_exists(directory: str) -> bool:
        """Ensure directory exists, create if not"""
        try:
            os.makedirs(directory, exist_ok=True)
            return True
        except Exception as e:
            print(f"Error creating directory {directory}: {e}")
            return False
    
    @staticmethod
    def backup_database(db_path: str, backup_dir: str = 'backups') -> Optional[str]:
        """Create database backup"""
        try:
            # Ensure backup directory exists
            Utils.ensure_directory_exists(backup_dir)
            
            # Create backup filename
            backup_filename = Utils.create_backup_filename('meal_attendance_backup')
            backup_path = os.path.join(backup_dir, backup_filename)
            
            # Copy database file
            shutil.copy2(db_path, backup_path)
            
            return backup_path
        except Exception as e:
            print(f"Error creating backup: {e}")
            return None
    
    @staticmethod
    def export_attendance_to_csv(attendance_data: List[Dict], filename: str) -> bool:
        """Export attendance data to CSV"""
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                if not attendance_data:
                    return True
                
                fieldnames = attendance_data[0].keys()
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                writer.writerows(attendance_data)
                
                return True
        except Exception as e:
            print(f"Error exporting to CSV: {e}")
            return False
    
    @staticmethod
    def show_success_message(parent: tk.Widget, title: str, message: str):
        """Show success message dialog"""
        messagebox.showinfo(title, message, parent=parent)
    
    @staticmethod
    def show_error_message(parent: tk.Widget, title: str, message: str):
        """Show error message dialog"""
        messagebox.showerror(title, message, parent=parent)
    
    @staticmethod
    def show_warning_message(parent: tk.Widget, title: str, message: str):
        """Show warning message dialog"""
        messagebox.showwarning(title, message, parent=parent)
    
    @staticmethod
    def confirm_action(parent: tk.Widget, title: str, message: str) -> bool:
        """Show confirmation dialog"""
        return messagebox.askyesno(title, message, parent=parent)
    
    @staticmethod
    def center_window(window: tk.Tk, width: int, height: int):
        """Center window on screen"""
        screen_width = window.winfo_screenwidth()
        screen_height = window.winfo_screenheight()
        
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        window.geometry(f"{width}x{height}+{x}+{y}")
    
    @staticmethod
    def validate_student_id(student_id: str) -> bool:
        """Validate student ID format (adjust based on your institution's format)"""
        if not student_id:
            return False
        
        student_id = student_id.strip().upper()
        
        # Example: UZ format H190001X (H + 6 digits + letter)
        if len(student_id) == 8 and student_id[0] == 'H':
            return student_id[1:7].isdigit() and student_id[7].isalpha()
        
        return False
    
    @staticmethod
    def get_current_meal_type() -> str:
        """Get current meal type based on time"""
        current_time = datetime.now().time()
        
        config = get_config()
        meal_times = config.get('meals.default_meal_times', {})
        
        # Convert time strings to time objects for comparison
        breakfast_end = datetime.strptime(meal_times.get('breakfast', {}).get('end', '09:00'), '%H:%M').time()
        lunch_end = datetime.strptime(meal_times.get('lunch', {}).get('end', '14:30'), '%H:%M').time()
        
        if current_time <= breakfast_end:
            return 'breakfast'
        elif current_time <= lunch_end:
            return 'lunch'
        else:
            return 'dinner'


class AudioManager:
    """Manage audio feedback for the application"""
    
    @staticmethod
    def play_success_sound():
        """Play success sound (beep)"""
        try:
            import winsound
            # High-pitched beep for success
            winsound.Beep(800, 200)  # 800Hz for 200ms
        except ImportError:
            # Fallback to ASCII bell
            print('\a')
        except:
            pass
    
    @staticmethod
    def play_error_sound():
        """Play error sound"""
        try:
            import winsound
            # Lower-pitched double beep for errors
            winsound.Beep(400, 150)  # 400Hz for 150ms
            winsound.Beep(400, 150)
        except ImportError:
            # Fallback to double ASCII bell
            print('\a')
            print('\a')
        except:
            pass
    
    @staticmethod
    def play_warning_sound():
        """Play warning sound"""
        try:
            import winsound
            # Medium-pitched beep for warnings
            winsound.Beep(600, 300)  # 600Hz for 300ms
        except ImportError:
            # Fallback to ASCII bell
            print('\a')
        except:
            pass
    
    @staticmethod
    def play_scan_ready_sound():
        """Play sound when scanner is ready"""
        try:
            import winsound
            # Short, quiet beep
            winsound.Beep(1000, 100)  # 1000Hz for 100ms
        except ImportError:
            pass
        except:
            pass


class ValidationManager:
    """Manage form validation"""
    
    @staticmethod
    def validate_required_field(value: str, field_name: str) -> Optional[str]:
        """Validate required field"""
        if not value or not value.strip():
            return f"{field_name} is required"
        return None
    
    @staticmethod
    def validate_email(email: str) -> Optional[str]:
        """Validate email format"""
        if not email:
            return None
        
        # Basic email validation
        if '@' not in email or '.' not in email:
            return "Invalid email format"
        
        return None
    
    @staticmethod
    def validate_phone(phone: str) -> Optional[str]:
        """Validate phone number"""
        if not phone:
            return None
        
        # Remove common separators
        clean_phone = phone.replace('-', '').replace(' ', '').replace('(', '').replace(')', '')
        
        # Check if it's all digits and reasonable length
        if not clean_phone.isdigit() or len(clean_phone) < 10:
            return "Invalid phone number format"
        
        return None


if __name__ == "__main__":
    # Test utilities
    print("Testing utility functions...")
    
    # Test barcode validation
    print(f"Valid barcode (123456789012): {Utils.validate_barcode('123456789012')}")
    print(f"Invalid barcode (abc): {Utils.validate_barcode('abc')}")
    
    # Test student ID validation
    print(f"Valid student ID (H190001X): {Utils.validate_student_id('H190001X')}")
    print(f"Invalid student ID (123): {Utils.validate_student_id('123')}")
    
    # Test current meal type
    print(f"Current meal type: {Utils.get_current_meal_type()}")
    
    # Test datetime formatting
    now = datetime.now()
    print(f"Current time formatted: {Utils.format_datetime(now)}")
    
    print("Utility tests completed!")