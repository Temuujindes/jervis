"""
GUI Dashboard for JARVIS
Real-time system status and control interface using tkinter
"""

import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
import logging
from typing import Optional, Callable
from datetime import datetime

from config import GUI_ENABLED, GUI_THEME, GUI_REFRESH_RATE

logger = logging.getLogger(__name__)


class Dashboard:
    """
    GUI Dashboard for JARVIS
    Shows system status, logs, and controls
    """
    
    def __init__(self):
        """
        Initialize dashboard
        """
        self.enabled = GUI_ENABLED
        self.theme = GUI_THEME
        self.refresh_rate = GUI_REFRESH_RATE
        
        self.root = None
        self.running = False
        self.update_thread = None
        
        # Callbacks
        self.on_start_callback: Optional[Callable] = None
        self.on_stop_callback: Optional[Callable] = None
        self.on_command_callback: Optional[Callable] = None
        self.on_response_callback: Optional[Callable] = None
        
        logger.info(f"GUI Dashboard initialized (enabled: {self.enabled})")
    
    def start(self):
        """
        Start the GUI dashboard
        """
        if not self.enabled:
            logger.warning("GUI dashboard disabled")
            return
        
        if self.running:
            logger.warning("Dashboard already running")
            return
        
        self.running = True
        
        # Run GUI in main thread
        self._create_gui()
        self.root.mainloop()
    
    def stop(self):
        """
        Stop the GUI dashboard
        """
        self.running = False
        if self.root:
            self.root.quit()
        logger.info("GUI Dashboard stopped")
    
    def _create_gui(self):
        """
        Create the GUI interface
        """
        self.root = tk.Tk()
        self.root.title("JARVIS AI Assistant")
        self.root.geometry("900x700")
        
        # Apply theme
        self._apply_theme()
        
        # Create main layout
        self._create_layout()
        
        # Start update thread
        self.update_thread = threading.Thread(target=self._update_loop, daemon=True)
        self.update_thread.start()
    
    def _apply_theme(self):
        """
        Apply dark theme to GUI
        """
        style = ttk.Style()
        
        if self.theme == "dark":
            # Dark theme colors
            bg_color = "#2b2b2b"
            fg_color = "#ffffff"
            accent_color = "#0078d7"
            
            self.root.configure(bg=bg_color)
            
            style.theme_use('clam')
            style.configure("TFrame", background=bg_color)
            style.configure("TLabel", background=bg_color, foreground=fg_color)
            style.configure("TButton", background=accent_color, foreground=fg_color)
            style.configure("TEntry", fieldbackground=bg_color, foreground=fg_color)
    
    def _create_layout(self):
        """
        Create main layout
        """
        # Main container
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Header
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        title_label = ttk.Label(header_frame, text="JARVIS AI Assistant", font=("Arial", 16, "bold"))
        title_label.pack(side=tk.LEFT)
        
        status_label = ttk.Label(header_frame, text="● Online", foreground="green")
        status_label.pack(side=tk.RIGHT)
        
        # Control buttons
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.start_button = ttk.Button(control_frame, text="Start", command=self._on_start)
        self.start_button.pack(side=tk.LEFT, padx=(0, 5))
        
        self.stop_button = ttk.Button(control_frame, text="Stop", command=self._on_stop)
        self.stop_button.pack(side=tk.LEFT, padx=(0, 5))
        
        # Command input
        command_frame = ttk.Frame(main_frame)
        command_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(command_frame, text="Command:").pack(side=tk.LEFT)
        
        self.command_entry = ttk.Entry(command_frame)
        self.command_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 5))
        self.command_entry.bind("<Return>", self._on_command)
        
        send_button = ttk.Button(command_frame, text="Send", command=self._on_command)
        send_button.pack(side=tk.LEFT)
        
        # Log viewer
        log_frame = ttk.Frame(main_frame)
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(log_frame, text="System Log:").pack(anchor=tk.W)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=20, state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Status panel
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.system_status_label = ttk.Label(status_frame, text="System Status: Ready")
        self.system_status_label.pack(side=tk.LEFT)
    
    def _update_loop(self):
        """
        Update loop for refreshing GUI
        """
        while self.running:
            # Update status
            self._update_status()
            
            # Sleep
            import time
            time.sleep(self.refresh_rate / 1000)
    
    def _update_status(self):
        """
        Update status display
        """
        if self.root and self.running:
            # Update system status
            # This would connect to actual system status
            pass
    
    def _on_start(self):
        """
        Handle start button click
        """
        if self.on_start_callback:
            self.on_start_callback()
        self._log("JARVIS started")
    
    def _on_stop(self):
        """
        Handle stop button click
        """
        if self.on_stop_callback:
            self.on_stop_callback()
        self._log("JARVIS stopped")
    
    def _on_command(self, event=None):
        """
        Handle command send
        """
        command = self.command_entry.get()
        if command:
            self._log(f"Command: {command}")
            self.command_entry.delete(0, tk.END)
            
            if self.on_command_callback:
                self.on_command_callback(command)
    
    def _log(self, message: str):
        """
        Add message to log
        
        Args:
            message (str): Log message
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
    
    def set_callbacks(self, start: Optional[Callable] = None, stop: Optional[Callable] = None, command: Optional[Callable] = None, response: Optional[Callable] = None):
        """
        Set callback functions
        
        Args:
            start (Optional[Callable]): Start callback
            stop (Optional[Callable]): Stop callback
            command (Optional[Callable]): Command callback
            response (Optional[Callable]): Response callback
        """
        self.on_start_callback = start
        self.on_stop_callback = stop
        self.on_command_callback = command
        self.on_response_callback = response
