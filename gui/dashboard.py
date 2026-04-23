"""
GUI Dashboard Module
tkinter Iron Man dark theme dashboard (Python built-in, zero install)
"""

import tkinter as tk
from tkinter import scrolledtext, ttk
import threading
import logging
import sys
from pathlib import Path
from typing import Optional, Callable
from datetime import datetime
import time

# Add parent directory to path for config import
sys.path.insert(0, str(Path(__file__).parent.parent))

logger = logging.getLogger(__name__)

from config import GUI_BG, GUI_ACCENT, GUI_GOLD, GUI_UPDATE_MS


# Global GUI instance
_window = None
_chat_callback = None
_listening_active = False


class JarvisDashboard(tk.Tk):
    """
    JARVIS GUI Dashboard - Iron Man themed
    """
    def __init__(self):
        super().__init__()
        
        # Window setup
        self.title("JARVIS AI SYSTEM")
        self.geometry("900x600")
        self.configure(bg=GUI_BG)
        self.resizable(True, True)
        
        # Color scheme
        self.colors = {
            'bg': GUI_BG,
            'accent': GUI_ACCENT,
            'gold': GUI_GOLD,
            'text': '#ffffff',
            'input_bg': '#1a1a1a',
            'button_bg': '#333333'
        }
        
        # Font
        self.font_main = ('Courier New', 10)
        self.font_header = ('Courier New', 14, 'bold')
        self.font_status = ('Courier New', 9)
        
        self._setup_ui()
        self._setup_update_timer()
        
    def _setup_ui(self):
        """Setup all UI components"""
        # Header frame
        header_frame = tk.Frame(self, bg=self.colors['bg'], pady=10)
        header_frame.pack(fill=tk.X)
        
        # Title
        title = tk.Label(
            header_frame,
            text="⬡ J.A.R.V.I.S  v2.0",
            font=self.font_header,
            bg=self.colors['bg'],
            fg=self.colors['accent']
        )
        title.pack()
        
        # Caption/Subtitle display
        self.caption_label = tk.Label(
            header_frame,
            text="",
            font=('Arial', 14, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold'],
            wraplength=400,
            pady=5
        )
        self.caption_label.pack(pady=5)
        
        # Status indicator
        self.status_frame = tk.Frame(header_frame, bg=self.colors['bg'])
        self.status_frame.pack(pady=5)
        
        self.status_dot = tk.Label(
            self.status_frame,
            text="●",
            font=('Arial', 12),
            bg=self.colors['bg'],
            fg='#00ff00'
        )
        self.status_dot.pack(side=tk.LEFT, padx=5)
        
        self.status_text = tk.Label(
            self.status_frame,
            text="ONLINE",
            font=self.font_status,
            bg=self.colors['bg'],
            fg=self.colors['gold']
        )
        self.status_text.pack(side=tk.LEFT)
        
        # Main content frame
        content_frame = tk.Frame(self, bg=self.colors['bg'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Left panel - Chat history
        chat_frame = tk.Frame(content_frame, bg=self.colors['bg'])
        chat_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        chat_label = tk.Label(
            chat_frame,
            text="CHAT HISTORY",
            font=self.font_status,
            bg=self.colors['bg'],
            fg=self.colors['gold']
        )
        chat_label.pack(anchor=tk.W)
        
        self.chat_log = scrolledtext.ScrolledText(
            chat_frame,
            font=self.font_main,
            bg=self.colors['input_bg'],
            fg=self.colors['text'],
            insertbackground=self.colors['accent'],
            wrap=tk.WORD,
            height=15
        )
        self.chat_log.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Right panel - System info
        info_frame = tk.Frame(content_frame, bg=self.colors['bg'], width=200)
        info_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        
        info_label = tk.Label(
            info_frame,
            text="SYSTEM",
            font=self.font_status,
            bg=self.colors['bg'],
            fg=self.colors['gold']
        )
        info_label.pack(anchor=tk.W)
        
        self.cpu_label = tk.Label(
            info_frame,
            text="CPU:  --%",
            font=self.font_status,
            bg=self.colors['bg'],
            fg=self.colors['text']
        )
        self.cpu_label.pack(anchor=tk.W, pady=2)
        
        self.ram_label = tk.Label(
            info_frame,
            text="RAM:  -- GB",
            font=self.font_status,
            bg=self.colors['bg'],
            fg=self.colors['text']
        )
        self.ram_label.pack(anchor=tk.W, pady=2)
        
        self.time_label = tk.Label(
            info_frame,
            text="TIME: --:--:--",
            font=self.font_status,
            bg=self.colors['bg'],
            fg=self.colors['text']
        )
        self.time_label.pack(anchor=tk.W, pady=2)
        
        # Listening indicator
        self.listing_frame = tk.Frame(info_frame, bg=self.colors['bg'], pady=10)
        self.listing_frame.pack(fill=tk.X)
        
        self.listening_label = tk.Label(
            self.listing_frame,
            text="LISTENING...",
            font=self.font_status,
            bg=self.colors['bg'],
            fg=self.colors['accent']
        )
        self.listening_label.pack()
        
        self.listening_dot = tk.Label(
            self.listing_frame,
            text="●",
            font=('Arial', 16),
            bg=self.colors['bg'],
            fg=self.colors['accent']
        )
        self.listening_dot.pack()
        
        self.listing_frame.pack_forget()  # Hide initially
        
        # Input frame
        input_frame = tk.Frame(self, bg=self.colors['bg'], pady=10)
        input_frame.pack(fill=tk.X, padx=10)
        
        self.input_field = tk.Entry(
            input_frame,
            font=self.font_main,
            bg=self.colors['input_bg'],
            fg=self.colors['text'],
            insertbackground=self.colors['accent']
        )
        self.input_field.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.input_field.bind('<Return>', self._on_send)
        
        send_btn = tk.Button(
            input_frame,
            text="SEND",
            font=self.font_main,
            bg=self.colors['accent'],
            fg=self.colors['text'],
            command=self._on_send,
            width=10
        )
        send_btn.pack(side=tk.LEFT)
        
        voice_btn = tk.Button(
            input_frame,
            text="🎤",
            font=self.font_main,
            bg=self.colors['button_bg'],
            fg=self.colors['text'],
            command=self._toggle_voice,
            width=5
        )
        voice_btn.pack(side=tk.LEFT, padx=5)
        
        # Quick action buttons
        action_frame = tk.Frame(self, bg=self.colors['bg'], pady=5)
        action_frame.pack(fill=tk.X, padx=10)
        
        buttons = [
            ("Chrome", self._open_chrome),
            ("Notepad", self._open_notepad),
            ("Screenshot", self._screenshot),
            ("Clear", self._clear_log)
        ]
        
        for text, cmd in buttons:
            btn = tk.Button(
                action_frame,
                text=text,
                font=self.font_status,
                bg=self.colors['button_bg'],
                fg=self.colors['text'],
                command=cmd,
                width=15
            )
            btn.pack(side=tk.LEFT, padx=2)
    
    def _setup_update_timer(self):
        """Setup periodic update timer"""
        def update_loop():
            while True:
                self._update_system_info()
                time.sleep(GUI_UPDATE_MS / 1000)
        
        thread = threading.Thread(target=update_loop, daemon=True)
        thread.start()
    
    def _update_system_info(self):
        """Update system information display"""
        try:
            import psutil
            
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory()
            ram_used = ram.used / (1024**3)
            
            current_time = datetime.now().strftime('%H:%M:%S')
            
            self.after(0, lambda: self.cpu_label.config(text=f"CPU:  {cpu}%"))
            self.after(0, lambda: self.ram_label.config(text=f"RAM:  {ram_used:.1f} GB"))
            self.after(0, lambda: self.time_label.config(text=f"TIME: {current_time}"))
            
            # Pulse listening indicator if active
            if _listening_active:
                pulse = int(time.time() * 2) % 2
                color = self.colors['accent'] if pulse else self.colors['bg']
                self.after(0, lambda: self.listening_dot.config(fg=color))
        except Exception as e:
            logger.error(f"Error updating system info: {e}")
    
    def _on_send(self, event=None):
        """Handle send button/Enter key"""
        text = self.input_field.get().strip()
        if text and _chat_callback:
            self.input_field.delete(0, tk.END)
            _chat_callback(text)
    
    def _toggle_voice(self):
        """Toggle voice listening"""
        if _chat_callback:
            _chat_callback("toggle_voice")
    
    def _open_chrome(self):
        """Open Chrome"""
        if _chat_callback:
            _chat_callback("open chrome")
    
    def _open_notepad(self):
        """Open Notepad"""
        if _chat_callback:
            _chat_callback("open notepad")
    
    def _screenshot(self):
        """Take screenshot"""
        if _chat_callback:
            _chat_callback("screenshot")
    
    def _clear_log(self):
        """Clear chat log"""
        self.chat_log.delete(1.0, tk.END)


def update_chat(user: str, assistant: str) -> None:
    """
    Update chat log with new messages (thread-safe)
    
    Args:
        user (str): User message
        assistant (str): Assistant response
    """
    logger.info(f"update_chat called: user={user[:30]}..., assistant={assistant[:30]}...")
    
    if _window:
        def _update():
            _window.chat_log.insert(tk.END, f"You: {user}\n")
            _window.chat_log.insert(tk.END, f"JARVIS: {assistant}\n")
            _window.chat_log.insert(tk.END, "\n")
            _window.chat_log.see(tk.END)
        
        _window.after(0, _update)
    else:
        logger.warning("update_chat called but _window is None")


def set_caption(text: str) -> None:
    """
    Update caption/subtitle display (thread-safe)
    
    Args:
        text (str): Caption text to display
    """
    if _window:
        def _update():
            _window.caption_label.config(text=text)
        
        _window.after(0, _update)


def set_input_text(text: str) -> None:
    """
    Update input field text (thread-safe)
    
    Args:
        text (str): Text to insert into input field
    """
    if _window:
        def _update():
            _window.input_field.delete(0, tk.END)
            _window.input_field.insert(0, text)
        
        _window.after(0, _update)


def set_listening(listening: bool) -> None:
    """
    Set listening status (thread-safe)
    
    Args:
        listening (bool): Listening state
    """
    global _listening_active
    _listening_active = listening
    
    if _window:
        def _update():
            if listening:
                _window.listing_frame.pack(fill=tk.X, pady=10)
            else:
                _window.listing_frame.pack_forget()
        
        _window.after(0, _update)


def set_status(online: bool) -> None:
    """
    Set online status (thread-safe)
    
    Args:
        online (bool): Online state
    """
    if _window:
        def _update():
            color = '#00ff00' if online else '#ff0000'
            text = 'ONLINE' if online else 'OFFLINE'
            _window.status_dot.config(fg=color)
            _window.status_text.config(text=text)
        
        _window.after(0, _update)


def set_command_callback(callback: Callable) -> None:
    """
    Set command callback function
    
    Args:
        callback (callable): Callback for commands
    """
    global _chat_callback
    _chat_callback = callback


def start_gui(callback: Optional[Callable] = None) -> None:
    """
    Start GUI (must be called from main thread)
    
    Args:
        callback (callable): Callback for user input
    """
    global _window, _chat_callback
    
    try:
        _chat_callback = callback
        _window = JarvisDashboard()
        
        # Ensure window is visible
        _window.deiconify()
        _window.lift()
        _window.attributes('-topmost', True)
        _window.after_idle(_window.attributes, '-topmost', False)
        
        logger.info("GUI window created, starting mainloop")
        _window.mainloop()
        logger.info("GUI mainloop ended")
        
    except Exception as e:
        logger.error(f"Error starting GUI: {e}")
        print(f"Error starting GUI: {e}")
        raise


def test() -> None:
    """
    Test GUI with sample messages
    """
    print("Testing GUI...")
    
    def _test_callback(text):
        print(f"GUI input: {text}")
        if text == "toggle_voice":
            set_listening(not _listening_active)
        else:
            update_chat(text, f"Processed: {text}")
    
    set_command_callback(_test_callback)
    
    # Add sample messages
    update_chat("System initialized", "JARVIS online. All systems ready.")
    update_chat("Test message", "This is a test response from JARVIS.")
    
    start_gui()


if __name__ == "__main__":
    test()
