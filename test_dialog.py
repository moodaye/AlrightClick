#!/usr/bin/env python3
"""
Test Dialog - Creates various dialogs with OK text for testing the OCR detector
"""

import tkinter as tk
from tkinter import messagebox, font
import time

def create_simple_test_dialog():
    """Create a custom dialog with clear OK text"""
    root = tk.Tk()
    root.title("Test Dialog for OCR")
    root.geometry("400x200")
    root.configure(bg='white')
    
    # Center the window
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (400 // 2)
    y = (root.winfo_screenheight() // 2) - (200 // 2)
    root.geometry(f"400x200+{x}+{y}")
    
    # Add a label
    label = tk.Label(root, text="Test Dialog for OK Button Detection", 
                     font=('Arial', 12), bg='white', fg='black')
    label.pack(pady=20)
    
    # Create a frame for buttons
    button_frame = tk.Frame(root, bg='white')
    button_frame.pack(pady=20)
    
    # Create multiple OK buttons with different styles
    ok_button1 = tk.Button(button_frame, text="OK", font=('Arial', 14, 'bold'), 
                          width=8, height=2, bg='lightgray', fg='black',
                          command=root.destroy)
    ok_button1.pack(side=tk.LEFT, padx=10)
    
    ok_button2 = tk.Button(button_frame, text="OK", font=('Times', 12), 
                          width=6, height=1, bg='white', fg='black',
                          relief=tk.RAISED, bd=2, command=root.destroy)
    ok_button2.pack(side=tk.LEFT, padx=10)
    
    # Also add some text labels with "OK" for testing
    text_frame = tk.Frame(root, bg='white')
    text_frame.pack(pady=10)
    
    ok_label = tk.Label(text_frame, text="OK", font=('Arial', 16, 'bold'), 
                       bg='white', fg='black')
    ok_label.pack(side=tk.LEFT, padx=20)
    
    ok_label2 = tk.Label(text_frame, text="OK", font=('Courier', 14), 
                        bg='lightblue', fg='black')
    ok_label2.pack(side=tk.LEFT, padx=20)
    
    # Keep dialog open for 10 seconds or until button clicked
    root.after(10000, root.destroy)  # Auto-close after 10 seconds
    root.mainloop()

def create_messagebox_dialog():
    """Create a standard message box dialog"""
    root = tk.Tk()
    root.withdraw()  # Hide main window
    
    messagebox.showinfo("Standard Dialog", "This is a standard message box.\nIt contains an OK button.")
    root.destroy()

def create_multiple_dialogs():
    """Create multiple test dialogs in sequence"""
    print("Creating custom test dialog with multiple OK buttons...")
    create_simple_test_dialog()
    
    print("Creating standard message box dialog...")
    time.sleep(1)  # Brief pause between dialogs
    create_messagebox_dialog()

if __name__ == "__main__":
    print("Starting test dialogs for OK text detection...")
    print("These dialogs will help test the OCR-based OK detection system.")
    print("The custom dialog will stay open for 10 seconds or until you click OK.")
    
    create_multiple_dialogs()
    print("All test dialogs completed.")