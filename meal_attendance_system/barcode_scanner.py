"""
Advanced Barcode Scanner Integration Module
Handles various barcode scanner types and input methods
"""

import tkinter as tk
from tkinter import ttk
import threading
import time
from typing import Callable, Optional
import re

from config import get_config
from utils import Utils, AudioManager

class BarcodeScanner:
    """Advanced barcode scanner handler with multiple input methods"""
    
    def __init__(self, parent_widget: tk.Widget, callback: Callable[[str], None]):
        """Initialize barcode scanner
        
        Args:
            parent_widget: The tkinter widget that will handle scanner input
            callback: Function to call when a valid barcode is scanned
        """
        self.parent = parent_widget
        self.callback = callback
        self.config = get_config()
        
        # Scanner configuration
        self.scanner_mode = self.config.get('scanner.input_method', 'keyboard_wedge')
        self.barcode_length = self.config.get('scanner.barcode_length', 12)
        self.scan_timeout = self.config.get('scanner.scan_timeout_seconds', 30)
        self.auto_clear = self.config.get('scanner.auto_clear_field', True)
        self.beep_enabled = self.config.get('scanner.scan_beep_enabled', True)
        
        # State variables
        self.scan_buffer = ""
        self.scan_start_time = None
        self.is_scanning = False
        self.scan_timer = None
        
        # Statistics
        self.total_scans = 0
        self.successful_scans = 0
        self.error_scans = 0
        
    def start_scan_session(self):
        """Start a new scanning session"""
        self.is_scanning = True
        self.scan_buffer = ""
        self.scan_start_time = time.time()
        
        # Visual indication that scanner is ready
        if hasattr(self.parent, 'set_scanner_status'):
            self.parent.set_scanner_status("Ready to scan...")
    
    def process_input(self, char: str) -> bool:
        """Process incoming character input from scanner
        
        Args:
            char: Character received from scanner
            
        Returns:
            bool: True if barcode was completed and processed
        """
        if not self.is_scanning:
            self.start_scan_session()
        
        print(f"Processing character: '{char}' (ord: {ord(char) if char else 'None'})")
        
        # Handle special characters
        if char == '\r' or char == '\n':  # Enter key (end of barcode)
            print(f"End of barcode detected, completing scan for: '{self.scan_buffer}'")
            return self._complete_barcode_scan()
        elif char == '\x08':  # Backspace
            if self.scan_buffer:
                self.scan_buffer = self.scan_buffer[:-1]
                print(f"Backspace - buffer now: '{self.scan_buffer}'")
            return False
        elif char == '\x1b':  # Escape (cancel scan)
            print("Escape detected - cancelling scan")
            self._cancel_scan()
            return False
        elif len(char) == 1 and (char.isalnum() or char in '-_'):
            # Valid barcode character
            self.scan_buffer += char
            print(f"Added character '{char}' - buffer now: '{self.scan_buffer}'")
            
            # Auto-complete if we reach expected length
            if len(self.scan_buffer) >= self.barcode_length:
                print(f"Reached expected length {self.barcode_length}, completing scan")
                return self._complete_barcode_scan()
            
            # Update visual feedback
            if hasattr(self.parent, 'update_scan_progress'):
                self.parent.update_scan_progress(self.scan_buffer)
            
            return False
        else:
            print(f"Ignored character: '{char}' (not alphanumeric or valid barcode char)")
        
        return False
    
    def _complete_barcode_scan(self) -> bool:
        """Complete barcode scan and validate"""
        if not self.scan_buffer:
            print("No barcode in buffer to complete")
            return False
        
        barcode = self.scan_buffer.strip()
        print(f"Completing barcode scan for: '{barcode}'")
        self.scan_buffer = ""
        
        # Update statistics
        self.total_scans += 1
        
        # Validate barcode
        if self._validate_barcode(barcode):
            print(f"Barcode '{barcode}' validation passed")
            self.successful_scans += 1
            
            # Play success sound
            if self.beep_enabled:
                AudioManager.play_success_sound()
            
            # Call callback
            print(f"Calling callback with barcode: '{barcode}'")
            self.callback(barcode)
            
            # Reset for next scan
            self._reset_scan_state()
            return True
        else:
            print(f"Barcode '{barcode}' validation failed")
            self.error_scans += 1
            
            # Play error sound
            if self.beep_enabled:
                AudioManager.play_error_sound()
            
            # Show error feedback
            if hasattr(self.parent, 'show_scan_error'):
                self.parent.show_scan_error(f"Invalid barcode format: {barcode}")
            
            self._reset_scan_state()
            return False
    
    def _validate_barcode(self, barcode: str) -> bool:
        """Validate barcode format and content"""
        # Basic length check - more flexible
        if len(barcode) < 5 or len(barcode) > 25:
            print(f"Barcode validation failed: Invalid length {len(barcode)} for '{barcode}'")
            return False
        
        # Check format based on configuration - more flexible pattern
        barcode_pattern = self.config.get('scanner.barcode_pattern', r'^[\w\-]+$')
        
        if barcode_pattern:
            match_result = bool(re.match(barcode_pattern, barcode))
            if not match_result:
                print(f"Barcode validation failed: Pattern mismatch for '{barcode}'")
            return match_result
        
        # Default validation - allow alphanumeric and common barcode characters
        is_valid = bool(re.match(r'^[\w\-]+$', barcode))
        if not is_valid:
            print(f"Barcode validation failed: Invalid characters in '{barcode}'")
        return is_valid
    
    def _cancel_scan(self):
        """Cancel current scan"""
        self.scan_buffer = ""
        self._reset_scan_state()
        
        if hasattr(self.parent, 'show_scan_message'):
            self.parent.show_scan_message("Scan cancelled", "warning")
    
    def _reset_scan_state(self):
        """Reset scanning state"""
        self.is_scanning = False
        self.scan_start_time = None
        
        if self.scan_timer:
            self.scan_timer.cancel()
            self.scan_timer = None
        
        # Clear visual feedback after delay
        if self.auto_clear and hasattr(self.parent, 'clear_scan_display'):
            timer = threading.Timer(2.0, self.parent.clear_scan_display)
            timer.start()
    
    def get_statistics(self) -> dict:
        """Get scanning statistics"""
        success_rate = 0
        if self.total_scans > 0:
            success_rate = (self.successful_scans / self.total_scans) * 100
        
        return {
            'total_scans': self.total_scans,
            'successful_scans': self.successful_scans,
            'error_scans': self.error_scans,
            'success_rate': success_rate
        }
    
    def reset_statistics(self):
        """Reset scanning statistics"""
        self.total_scans = 0
        self.successful_scans = 0
        self.error_scans = 0


class ScannerInputWidget(ttk.Frame):
    """Enhanced scanner input widget with visual feedback"""
    
    def __init__(self, parent, scanner_callback: Callable[[str], None], **kwargs):
        super().__init__(parent, **kwargs)
        
        self.scanner_callback = scanner_callback
        self.config = get_config()
        
        # Initialize scanner
        self.scanner = BarcodeScanner(self, self._handle_barcode_scan)
        
        # UI state
        self.scan_status = "Ready to scan..."
        
        # Create UI
        self._create_widgets()
        self._setup_bindings()
    
    def _create_widgets(self):
        """Create the scanner input widgets"""
        # Main container
        self.columnconfigure(0, weight=1)
        
        # Title
        title_label = ttk.Label(self, 
                               text="Barcode Scanner", 
                               font=('Arial', 14, 'bold'))
        title_label.grid(row=0, column=0, pady=(0, 10))
        
        # Status display
        self.status_var = tk.StringVar(value=self.scan_status)
        self.status_label = ttk.Label(self, 
                                     textvariable=self.status_var,
                                     font=('Arial', 10))
        self.status_label.grid(row=1, column=0, pady=(0, 5))
        
        # Scanner input field
        self.barcode_var = tk.StringVar()
        self.barcode_entry = ttk.Entry(self, 
                                      textvariable=self.barcode_var,
                                      font=('Arial', 16, 'bold'),
                                      width=30,
                                      justify='center')
        self.barcode_entry.grid(row=2, column=0, pady=(0, 10), ipady=8)
        
        # Progress indicator
        self.progress_frame = ttk.Frame(self)
        self.progress_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        self.progress_frame.columnconfigure(0, weight=1)
        
        self.progress_var = tk.StringVar()
        self.progress_label = ttk.Label(self.progress_frame, 
                                       textvariable=self.progress_var,
                                       font=('Arial', 9))
        self.progress_label.grid(row=0, column=0)
        
        # Scanner statistics (expandable)
        self.stats_frame = ttk.LabelFrame(self, text="Scanner Statistics", padding="5")
        self.stats_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.stats_var = tk.StringVar(value="No scans yet")
        self.stats_label = ttk.Label(self.stats_frame, textvariable=self.stats_var)
        self.stats_label.grid(row=0, column=0, sticky=tk.W)
        
        # Manual entry button
        self.manual_btn = ttk.Button(self, 
                                    text="Manual Entry",
                                    command=self._manual_entry)
        self.manual_btn.grid(row=5, column=0, pady=(10, 0))
        
        # Focus on entry
        self.barcode_entry.focus()
    
    def _setup_bindings(self):
        """Setup event bindings for scanner input"""
        # Bind key events for scanner input
        self.barcode_entry.bind('<KeyPress>', self._on_key_press)
        self.barcode_entry.bind('<Return>', self._on_enter_key)
        self.barcode_entry.bind('<FocusOut>', self._on_focus_out)
        
        # Bind to parent window for global key capture
        parent = self.winfo_toplevel()
        parent.bind('<Key>', self._on_global_key, add=True)
        
        # Auto-refocus timer
        self._schedule_refocus()
    
    def _on_key_press(self, event):
        """Handle key press events"""
        char = event.char
        keysym = event.keysym
        
        print(f"Key press: char='{char}', keysym='{keysym}', keycode={event.keycode}")
        
        # Handle special keys
        if keysym == 'Return':
            print("Enter key detected")
            barcode = self.barcode_var.get().strip()
            if barcode:
                print(f"Processing manual entry: '{barcode}'")
                self.scanner.scan_buffer = barcode
                self.scanner._complete_barcode_scan()
            return "break"
        
        # Process through scanner for printable characters
        if char and len(char) == 1 and ord(char) >= 32:  # Printable character
            print(f"Processing printable character: '{char}'")
            
            # Clear field if starting new scan
            if not self.scanner.is_scanning:
                print("Starting new scan, clearing field")
                self.barcode_var.set("")
            
            # Process character through scanner
            completed = self.scanner.process_input(char)
            
            if not completed:
                # Update display with current buffer
                current = self.barcode_var.get()
                buffer_content = self.scanner.scan_buffer
                if len(buffer_content) > len(current):
                    print(f"Updating display: '{current}' -> '{buffer_content}'")
                    self.barcode_var.set(buffer_content)
            
            return "break"  # Prevent default handling
        
        # Handle non-printable control characters
        if char == '\r' or char == '\n':
            print("Enter character detected")
            self.scanner.process_input(char)
            return "break"
        
        return None  # Allow default handling for other keys
    
    def _on_enter_key(self, event):
        """Handle Enter key press"""
        barcode = self.barcode_var.get().strip()
        if barcode:
            self.scanner.scan_buffer = barcode
            self.scanner._complete_barcode_scan()
        return "break"
    
    def _on_focus_out(self, event):
        """Handle focus out event"""
        # Re-focus after short delay to keep scanner active
        self.after(100, self._ensure_focus)
    
    def _on_global_key(self, event):
        """Handle global key events for barcode scanner"""
        # Get the currently focused widget
        focused = self.focus_get()
        
        # If the scanner entry doesn't have focus, redirect input to it
        if focused != self.barcode_entry:
            char = event.char
            keysym = event.keysym
            
            print(f"Global key capture: char='{char}', keysym='{keysym}', focused_widget={focused}")
            
            # Only capture alphanumeric input for barcode scanning
            if char and len(char) == 1 and (char.isalnum() or char.isdigit()):
                print(f"Redirecting input '{char}' to scanner")
                self.barcode_entry.focus_set()
                
                # Clear field if starting new scan
                if not self.scanner.is_scanning:
                    self.barcode_var.set("")
                
                # Process the character
                self.scanner.process_input(char)
                
                # Update display
                if self.scanner.scan_buffer:
                    self.barcode_var.set(self.scanner.scan_buffer)
                
                return "break"
        
        return None
    
    def _ensure_focus(self):
        """Ensure scanner field maintains focus"""
        if self.config.get('scanner.auto_focus', True):
            try:
                self.barcode_entry.focus()
            except:
                pass
    
    def _schedule_refocus(self):
        """Schedule periodic refocus"""
        self._ensure_focus()
        # Schedule next refocus
        self.after(5000, self._schedule_refocus)
    
    def _manual_entry(self):
        """Handle manual barcode entry"""
        barcode = self.barcode_var.get().strip()
        if barcode:
            self._handle_barcode_scan(barcode)
        else:
            self.set_scanner_status("Enter barcode manually and press Enter")
            self.barcode_entry.focus()
    
    def _handle_barcode_scan(self, barcode: str):
        """Handle completed barcode scan"""
        # Update statistics
        stats = self.scanner.get_statistics()
        self._update_statistics_display(stats)
        
        # Clear entry
        self.barcode_var.set("")
        
        # Call parent callback
        self.scanner_callback(barcode)
        
        # Re-focus for next scan
        self.after(100, self._ensure_focus)
    
    def set_scanner_status(self, status: str):
        """Set scanner status message"""
        self.status_var.set(status)
    
    def update_scan_progress(self, partial_barcode: str):
        """Update scan progress display"""
        length = len(partial_barcode)
        expected = self.scanner.barcode_length
        self.progress_var.set(f"Scanning: {length}/{expected} characters")
    
    def show_scan_error(self, error_message: str):
        """Show scan error message"""
        self.status_var.set(f"❌ {error_message}")
        
        # Clear after delay
        self.after(3000, lambda: self.status_var.set("Ready to scan..."))
    
    def show_scan_message(self, message: str, msg_type: str = "info"):
        """Show scan message"""
        icons = {"info": "ℹ️", "warning": "⚠️", "error": "❌", "success": "✅"}
        icon = icons.get(msg_type, "")
        self.status_var.set(f"{icon} {message}")
    
    def clear_scan_display(self):
        """Clear scan display"""
        self.status_var.set("Ready to scan...")
        self.progress_var.set("")
    
    def _update_statistics_display(self, stats: dict):
        """Update statistics display"""
        if stats['total_scans'] > 0:
            text = f"Scans: {stats['successful_scans']}/{stats['total_scans']} ({stats['success_rate']:.1f}% success)"
            self.stats_var.set(text)
        else:
            self.stats_var.set("No scans yet")


class ScannerConfigDialog:
    """Dialog for configuring scanner settings"""
    
    def __init__(self, parent):
        """Initialize scanner config dialog"""
        self.parent = parent
        self.config = get_config()
        self.result = None
        
        self._create_dialog()
    
    def _create_dialog(self):
        """Create the configuration dialog"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("Scanner Configuration")
        self.dialog.resizable(False, False)
        self.dialog.grab_set()
        
        # Center dialog
        Utils.center_window(self.dialog, 400, 300)
        
        # Main frame
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        ttk.Label(main_frame, 
                 text="Scanner Configuration", 
                 font=('Arial', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Scanner method
        ttk.Label(main_frame, text="Input Method:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.method_var = tk.StringVar(value=self.config.get('scanner.input_method', 'keyboard_wedge'))
        method_combo = ttk.Combobox(main_frame, 
                                   textvariable=self.method_var,
                                   values=['keyboard_wedge', 'manual_input'],
                                   state='readonly')
        method_combo.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=5)
        
        # Barcode length
        ttk.Label(main_frame, text="Expected Length:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.length_var = tk.StringVar(value=str(self.config.get('scanner.barcode_length', 12)))
        length_entry = ttk.Entry(main_frame, textvariable=self.length_var, width=10)
        length_entry.grid(row=2, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        # Auto-focus
        self.auto_focus_var = tk.BooleanVar(value=self.config.get('scanner.auto_focus', True))
        ttk.Checkbutton(main_frame, 
                       text="Auto-focus scanner field",
                       variable=self.auto_focus_var).grid(row=3, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # Beep enabled
        self.beep_var = tk.BooleanVar(value=self.config.get('scanner.scan_beep_enabled', True))
        ttk.Checkbutton(main_frame, 
                       text="Enable scan beep sounds",
                       variable=self.beep_var).grid(row=4, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # Auto-clear
        self.clear_var = tk.BooleanVar(value=self.config.get('scanner.auto_clear_field', True))
        ttk.Checkbutton(main_frame, 
                       text="Auto-clear field after scan",
                       variable=self.clear_var).grid(row=5, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=(20, 0))
        
        ttk.Button(button_frame, text="Save", command=self._save_settings).grid(row=0, column=0, padx=5)
        ttk.Button(button_frame, text="Cancel", command=self._cancel).grid(row=0, column=1, padx=5)
        ttk.Button(button_frame, text="Reset to Defaults", command=self._reset_defaults).grid(row=0, column=2, padx=5)
    
    def _save_settings(self):
        """Save scanner settings"""
        try:
            # Validate barcode length
            length = int(self.length_var.get())
            if length < 4 or length > 30:
                raise ValueError("Length must be between 4 and 30")
            
            # Save to config
            self.config.set('scanner.input_method', self.method_var.get())
            self.config.set('scanner.barcode_length', length)
            self.config.set('scanner.auto_focus', self.auto_focus_var.get())
            self.config.set('scanner.scan_beep_enabled', self.beep_var.get())
            self.config.set('scanner.auto_clear_field', self.clear_var.get())
            
            self.result = 'saved'
            self.dialog.destroy()
            
        except ValueError as e:
            tk.messagebox.showerror("Invalid Input", str(e))
    
    def _cancel(self):
        """Cancel configuration"""
        self.result = 'cancelled'
        self.dialog.destroy()
    
    def _reset_defaults(self):
        """Reset to default settings"""
        self.method_var.set('keyboard_wedge')
        self.length_var.set('12')
        self.auto_focus_var.set(True)
        self.beep_var.set(True)
        self.clear_var.set(True)
    
    def show(self):
        """Show dialog and return result"""
        self.dialog.wait_window()
        return self.result


if __name__ == "__main__":
    # Test the scanner widget
    def test_callback(barcode):
        print(f"Scanned barcode: {barcode}")
    
    root = tk.Tk()
    root.title("Barcode Scanner Test")
    
    scanner_widget = ScannerInputWidget(root, test_callback, padding="20")
    scanner_widget.pack(expand=True, fill='both')
    
    root.mainloop()