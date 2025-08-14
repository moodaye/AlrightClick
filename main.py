#!/usr/bin/env python3
"""
OK Button Auto-Clicker Application
Main entry point for the desktop application that detects and clicks OK buttons on screen.
"""

import tkinter as tk
from tkinter import messagebox
import sys
import os
import logging

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gui import OKButtonDetectorGUI

def setup_logging():
    """Setup logging configuration for the application."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('ok_detector.log'),
            logging.StreamHandler()
        ]
    )

def main():
    """Main function to start the application."""
    try:
        # Setup logging
        setup_logging()
        logging.info("Starting OK Button Detector Application")
        
        # Create and run the GUI
        root = tk.Tk()
        app = OKButtonDetectorGUI(root)
        
        # Handle window closing
        def on_closing():
            if app.is_running:
                app.stop_detection()
            root.destroy()
        
        root.protocol("WM_DELETE_WINDOW", on_closing)
        root.mainloop()
        
    except Exception as e:
        logging.error(f"Failed to start application: {e}")
        messagebox.showerror("Error", f"Failed to start application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
