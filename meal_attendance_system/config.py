"""
Configuration module for the Meal Attendance System
Handles system settings and application configuration
"""

import json
import os
from typing import Dict, Any

class Config:
    """Configuration manager for the application"""
    
    # Default configuration values
    DEFAULT_CONFIG = {
        'app': {
            'title': 'UZ Meal Attendance System',
            'version': '1.0.0',
            'window_width': 1000,
            'window_height': 700,
            'window_resizable': True,
            'auto_focus_scan_field': True,
            'scan_timeout_seconds': 30,
        },
        'database': {
            'name': 'meal_attendance.db',
            'backup_interval_hours': 24,
            'auto_backup': True,
        },
        'scanner': {
            'input_method': 'keyboard_wedge',  # keyboard_wedge, manual_input
            'barcode_length': 12,
            'scan_beep_enabled': True,
            'auto_clear_field': True,
            'scan_delay_ms': 100,
        },
        'ui': {
            'theme': 'default',
            'font_family': 'Arial',
            'font_size': 12,
            'success_color': '#2ECC71',
            'error_color': '#E74C3C',
            'warning_color': '#F39C12',
            'info_color': '#3498DB',
        },
        'meals': {
            'meal_types': ['breakfast', 'lunch', 'dinner'],
            'default_meal_times': {
                'breakfast': {'start': '07:00', 'end': '09:00'},
                'lunch': {'start': '12:00', 'end': '14:30'},
                'dinner': {'start': '18:00', 'end': '20:00'}
            },
            'allow_duplicate_scans': False,
            'session_auto_end': True,
        },
        'reports': {
            'export_format': 'csv',  # csv, xlsx, pdf
            'include_timestamps': True,
            'date_format': '%Y-%m-%d %H:%M:%S',
        }
    }
    
    def __init__(self, config_file: str = 'config.json'):
        """Initialize configuration manager"""
        self.config_file = config_file
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    loaded_config = json.load(f)
                
                # Merge with defaults to ensure all keys exist
                config = self.DEFAULT_CONFIG.copy()
                self._deep_update(config, loaded_config)
                return config
                
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading config file: {e}")
                print("Using default configuration")
                return self.DEFAULT_CONFIG.copy()
        else:
            # Create default config file
            self.save_config(self.DEFAULT_CONFIG)
            return self.DEFAULT_CONFIG.copy()
    
    def save_config(self, config: Dict[str, Any] = None) -> bool:
        """Save configuration to file"""
        if config is None:
            config = self.config
        
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=4, sort_keys=True)
            return True
        except IOError as e:
            print(f"Error saving config file: {e}")
            return False
    
    def get(self, key_path: str, default=None):
        """Get configuration value using dot notation (e.g., 'app.title')"""
        keys = key_path.split('.')
        value = self.config
        
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key_path: str, value: Any) -> bool:
        """Set configuration value using dot notation"""
        keys = key_path.split('.')
        config = self.config
        
        try:
            # Navigate to the parent of the target key
            for key in keys[:-1]:
                if key not in config:
                    config[key] = {}
                config = config[key]
            
            # Set the value
            config[keys[-1]] = value
            return self.save_config()
        except Exception as e:
            print(f"Error setting config value: {e}")
            return False
    
    def reset_to_defaults(self) -> bool:
        """Reset configuration to default values"""
        self.config = self.DEFAULT_CONFIG.copy()
        return self.save_config()
    
    def _deep_update(self, base_dict: Dict, update_dict: Dict):
        """Deep update dictionary (merge nested dictionaries)"""
        for key, value in update_dict.items():
            if key in base_dict and isinstance(base_dict[key], dict) and isinstance(value, dict):
                self._deep_update(base_dict[key], value)
            else:
                base_dict[key] = value


# Application constants
class Constants:
    """Application constants"""
    
    # Window dimensions
    MIN_WINDOW_WIDTH = 800
    MIN_WINDOW_HEIGHT = 600
    MAX_WINDOW_WIDTH = 1920
    MAX_WINDOW_HEIGHT = 1080
    
    # Colors
    COLORS = {
        'primary': '#2C3E50',
        'secondary': '#34495E',
        'success': '#2ECC71',
        'danger': '#E74C3C',
        'warning': '#F39C12',
        'info': '#3498DB',
        'light': '#ECF0F1',
        'dark': '#2C3E50',
        'white': '#FFFFFF',
        'black': '#000000'
    }
    
    # Barcode specifications
    BARCODE_MIN_LENGTH = 8
    BARCODE_MAX_LENGTH = 20
    
    # Database limits
    MAX_STUDENTS = 50000
    MAX_SESSIONS_PER_DAY = 10
    
    # File paths
    BACKUP_FOLDER = 'backups'
    REPORTS_FOLDER = 'reports'
    LOGS_FOLDER = 'logs'
    
    # Time formats
    DATE_FORMAT = '%Y-%m-%d'
    TIME_FORMAT = '%H:%M'
    DATETIME_FORMAT = '%Y-%m-%d %H:%M:%S'


def get_config() -> Config:
    """Get global configuration instance"""
    if not hasattr(get_config, '_instance'):
        get_config._instance = Config()
    return get_config._instance


if __name__ == "__main__":
    # Test configuration
    config = Config()
    
    print("Configuration loaded successfully!")
    print(f"App Title: {config.get('app.title')}")
    print(f"Database Name: {config.get('database.name')}")
    print(f"Scanner Method: {config.get('scanner.input_method')}")
    
    # Test setting a value
    config.set('app.title', 'Test System')
    print(f"Updated App Title: {config.get('app.title')}")
    
    # Reset to defaults
    config.reset_to_defaults()
    print(f"Reset App Title: {config.get('app.title')}")