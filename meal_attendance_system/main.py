"""
Main entry point for the Meal Attendance Automation System
University of Zimbabwe - Dining Hall Management
"""

import tkinter as tk
from tkinter import ttk
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import DatabaseManager
from config import get_config
from utils import Utils
from gui_main import MainWindow

class MealAttendanceApp:
    """Main application class"""
    
    def __init__(self):
        """Initialize the application"""
        self.config = get_config()
        self.db = DatabaseManager()
        
        # Create main window
        self.root = tk.Tk()
        self.setup_main_window()
        
        # Initialize components
        self.init_components()
    
    def setup_main_window(self):
        """Setup the main application window"""
        # Window configuration
        self.root.title(self.config.get('app.title'))
        
        # Window size and position
        width = self.config.get('app.window_width', 1000)
        height = self.config.get('app.window_height', 700)
        
        Utils.center_window(self.root, width, height)
        
        # Make window resizable based on config
        resizable = self.config.get('app.window_resizable', True)
        self.root.resizable(resizable, resizable)
        
        # Set minimum size
        self.root.minsize(800, 600)
        
        # Configure window closing
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Configure styles
        self.setup_styles()
    
    def setup_styles(self):
        """Setup UI styles and themes"""
        style = ttk.Style()
        
        # Configure colors from config
        colors = self.config.get('ui', {})
        
        # You can customize styles here
        style.configure('Title.TLabel', 
                       font=(self.config.get('ui.font_family', 'Arial'), 16, 'bold'))
        
        style.configure('Heading.TLabel', 
                       font=(self.config.get('ui.font_family', 'Arial'), 12, 'bold'))
        
        style.configure('Success.TLabel', 
                       foreground=self.config.get('ui.success_color', '#2ECC71'))
        
        style.configure('Error.TLabel', 
                       foreground=self.config.get('ui.error_color', '#E74C3C'))
        
        style.configure('Warning.TLabel', 
                       foreground=self.config.get('ui.warning_color', '#F39C12'))
    
    def init_components(self):
        """Initialize UI components"""
        # Initialize the main GUI window
        self.main_gui = MainWindow(self.root)
    

    
    def on_closing(self):
        """Handle application closing"""
        self.root.quit()
        self.root.destroy()
    
    def run(self):
        """Start the application"""
        print(f"Starting {self.config.get('app.title')}...")
        print(f"Database: {self.db.get_database_stats()}")
        self.root.mainloop()


def main():
    """Main function"""
    try:
        app = MealAttendanceApp()
        app.run()
    except KeyboardInterrupt:
        print("\nApplication interrupted by user")
    except Exception as e:
        print(f"Application error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()