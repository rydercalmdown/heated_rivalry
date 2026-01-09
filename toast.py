"""
Toast notification system for displaying alerts on screen.
Shows a red toast notification in the top right corner when intimate activity is detected.
Must be used on the main thread (macOS requirement).
"""

import tkinter as tk
from tkinter import font
from PIL import Image, ImageDraw, ImageTk, ImageFont
import logging

logger = logging.getLogger(__name__)


class ToastNotification:
    """Toast notification window that appears in the top right corner."""
    
    def __init__(self):
        """Initialize the toast notification system (must be called on main thread)."""
        self.window = None
        self.is_visible = False
        self.root = None
        
        # Toast dimensions and position
        self.width = 300
        self.height = 80
        self.padding = 20  # Distance from screen edges
        
        logger.info("Toast notification system initialized")
    
    def initialize(self):
        """Initialize the tkinter root window (must be called on main thread)."""
        if self.root is None:
            try:
                self.root = tk.Tk()
                self.root.withdraw()  # Hide the root window
                
                # Cache screen dimensions
                self._cached_screen_width = self.root.winfo_screenwidth()
                self._cached_screen_height = self.root.winfo_screenheight()
                
                logger.info("Toast root window initialized")
            except Exception as e:
                logger.error(f"Error initializing toast root: {e}")
                raise
    
    def update(self):
        """Process tkinter events (call this periodically from main thread)."""
        if self.root is not None:
            try:
                self.root.update()
            except Exception as e:
                logger.warning(f"Error updating toast: {e}")
    
    def show(self):
        """Show the toast notification (must be called on main thread)."""
        if self.root is None:
            self.initialize()
        
        if self.window is None:
            self._create_window()
        
        if self.window is not None and not self.is_visible:
            self.window.deiconify()
            self.window.lift()
            self.window.attributes("-topmost", True)
            self.is_visible = True
            
            # Update screenshot module with toast region
            try:
                from screenshot import set_toast_region
                region = self.get_crop_region()
                set_toast_region(region)
            except Exception as e:
                logger.warning(f"Could not update screenshot module: {e}")
            
            logger.info("Toast notification shown")
    
    def hide(self):
        """Hide the toast notification (must be called on main thread)."""
        if self.window is not None and self.is_visible:
            self.window.withdraw()
            self.is_visible = False
            
            # Clear toast region from screenshot module
            try:
                from screenshot import set_toast_region
                set_toast_region(None)
            except Exception as e:
                logger.warning(f"Could not update screenshot module: {e}")
            
            logger.info("Toast notification hidden")
    
    def _get_screen_dimensions(self):
        """Get the primary screen dimensions."""
        if hasattr(self, '_cached_screen_width'):
            return self._cached_screen_width, self._cached_screen_height
        
        # Fallback dimensions if not cached yet
        return 1920, 1080
    
    def _create_window(self):
        """Create the toast notification window (must be called from tkinter thread)."""
        if self.window is not None:
            return
        
        screen_width = getattr(self, '_cached_screen_width', 1920)
        screen_height = getattr(self, '_cached_screen_height', 1080)
        
        # Calculate position (top right corner)
        x = screen_width - self.width - self.padding
        y = self.padding
        
        # Create window as a Toplevel of the root
        self.window = tk.Toplevel(self.root)
        self.window.title("Erotic Activity Alert")
        self.window.geometry(f"{self.width}x{self.height}+{x}+{y}")
        
        # Make window always on top and remove window decorations
        self.window.overrideredirect(True)  # Remove title bar
        self.window.attributes("-topmost", True)  # Always on top
        self.window.attributes("-alpha", 0.95)  # Slight transparency
        
        # Create image with red background
        img = Image.new("RGB", (self.width, self.height), color="#DC143C")
        draw = ImageDraw.Draw(img)
        
        # Try to use rounded_rectangle if available (PIL 9.0+)
        try:
            draw.rounded_rectangle(
                [(0, 0), (self.width, self.height)],
                radius=15,
                fill="#DC143C",
                outline="#DC143C"
            )
        except AttributeError:
            # Fallback: simple rectangle
            draw.rectangle(
                [(0, 0), (self.width, self.height)],
                fill="#DC143C",
                outline="#DC143C"
            )
        
        # Draw text on the image
        try:
            text_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 16)
        except:
            try:
                text_font = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", 16)
            except:
                try:
                    text_font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 16)
                except:
                    text_font = ImageFont.load_default()
        
        # Get text dimensions for centering
        bbox = draw.textbbox((0, 0), "NAUGHTY ACTIVITY DETECTED", font=text_font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        text_x = (self.width - text_width) // 2
        text_y = (self.height - text_height) // 2
        
        # Draw text
        draw.text(
            (text_x, text_y),
            "NAUGHTY ACTIVITY DETECTED",
            fill="white",
            font=text_font
        )
        
        # Convert PIL image to PhotoImage
        self.photo = ImageTk.PhotoImage(img)
        
        # Set window background to match
        self.window.configure(bg="#DC143C")
        
        # Create label to display the image
        # Keep reference to prevent garbage collection
        self.label = tk.Label(
            self.window,
            image=self.photo,
            bg="#DC143C",
            borderwidth=0,
            highlightthickness=0
        )
        self.label.pack(fill=tk.BOTH, expand=True)
        
        # Ensure the image is displayed
        self.label.image = self.photo  # Keep a reference
        
        logger.debug(f"Toast window created at position ({x}, {y})")
    
    def destroy(self):
        """Destroy the toast window (must be called on main thread)."""
        try:
            if self.window is not None:
                self.window.destroy()
                self.window = None
            if self.root is not None:
                self.root.destroy()
                self.root = None
            self.is_visible = False
            logger.info("Toast window destroyed")
        except Exception as e:
            logger.error(f"Error destroying toast: {e}")
    
    def get_crop_region(self):
        """
        Get the region that should be cropped from screenshots to exclude the toast.
        
        Returns:
            tuple: (x, y, width, height) of the region to crop, or None if toast is not visible
        """
        if not self.is_visible:
            return None
        
        try:
            screen_width, screen_height = self._get_screen_dimensions()
            x = screen_width - self.width - self.padding
            y = self.padding
            
            return (x, y, self.width, self.height)
        except Exception as e:
            logger.warning(f"Could not get crop region: {e}")
            return None


# Global toast instance
_toast = None


def get_toast() -> ToastNotification:
    """Get or create the global toast instance."""
    global _toast
    if _toast is None:
        _toast = ToastNotification()
    return _toast


def show_toast():
    """Show the toast notification (must be called on main thread)."""
    toast = get_toast()
    toast.show()


def hide_toast():
    """Hide the toast notification (must be called on main thread)."""
    toast = get_toast()
    toast.hide()


def update_toast():
    """Update toast window (call this periodically from main thread)."""
    toast = get_toast()
    toast.update()


def destroy_toast():
    """Destroy the toast notification (must be called on main thread)."""
    global _toast
    if _toast is not None:
        _toast.destroy()
        _toast = None
