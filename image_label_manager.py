"""
image_label_manager.py
Helper script to manage image labels before playing the game.
Allows you to assign Real/Bot labels to your uploaded images.
"""

import tkinter as tk
from tkinter import messagebox, ttk
import json
import os
from pathlib import Path
from PIL import Image, ImageTk

WINDOW_WIDTH = 900
WINDOW_HEIGHT = 700
DARK_THEME_BG = "#1e1e1e"
DARK_THEME_FG = "#ffffff"
REAL_COLOR = "#007bff"
BOT_COLOR = "#00ff00"

class ImageLabelManager(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Image Label Manager - Bot or Not")
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.configure(bg=DARK_THEME_BG)
        
        # Load images and metadata
        self.image_files = []
        self.image_metadata = {}
        self.current_index = 0
        
        self.load_images()
        
        if not self.image_files:
            messagebox.showwarning("No Images", "No images found in the 'assets' folder.\n\nPlease use 'Upload Images' in the main game to add images.")
            self.quit()
            return
        
        self.show_labeler()
    
    def load_images(self):
        """Load all images from assets folder and their metadata."""
        assets_dir = Path("assets")
        if assets_dir.exists():
            self.image_files = sorted(list(assets_dir.glob("*.jpg")) + list(assets_dir.glob("*.png")) + 
                                     list(assets_dir.glob("*.JPG")) + list(assets_dir.glob("*.PNG")))
        
        # Load existing metadata
        if os.path.exists("database.json"):
            try:
                with open("database.json", "r") as f:
                    metadata_list = json.load(f)
                    self.image_metadata = {m["file_path"]: m for m in metadata_list}
            except:
                pass
    
    def show_labeler(self):
        """Display the image labeler interface."""
        self.clear_window()
        
        # Header
        header_frame = tk.Frame(self, bg=DARK_THEME_BG)
        header_frame.pack(fill=tk.X, padx=20, pady=10)
        
        progress_label = tk.Label(
            header_frame,
            text=f"Image {self.current_index + 1}/{len(self.image_files)}",
            font=("Arial", 14, "bold"),
            bg=DARK_THEME_BG,
            fg=DARK_THEME_FG
        )
        progress_label.pack(side=tk.LEFT)
        
        # Progress bar
        self.progress = ttk.Progressbar(
            header_frame,
            length=200,
            mode='determinate',
            value=(self.current_index / len(self.image_files) * 100) if self.image_files else 0
        )
        self.progress.pack(side=tk.RIGHT, padx=10)
        
        # Image display
        image_frame = tk.Frame(self, bg=DARK_THEME_BG)
        image_frame.pack(pady=20, expand=True)
        
        current_image = self.image_files[self.current_index]
        image_path = str(current_image)
        
        try:
            img = Image.open(image_path)
            img.thumbnail((500, 350), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            
            image_label = tk.Label(image_frame, image=photo, bg=DARK_THEME_BG)
            image_label.image = photo
            image_label.pack()
        except Exception as e:
            error_label = tk.Label(
                image_frame,
                text=f"Error loading image: {e}",
                font=("Arial", 12),
                fg="#ff4444"
            )
            error_label.pack()
        
        # File name
        name_label = tk.Label(
            self,
            text=current_image.name,
            font=("Arial", 12),
            bg=DARK_THEME_BG,
            fg="#aaaaaa"
        )
        name_label.pack(pady=10)
        
        # Current label display
        db_path = f"assets/{current_image.name}"
        current_label = "Not labeled"
        if db_path in self.image_metadata:
            current_label = self.image_metadata[db_path]["label"]
        
        label_display = tk.Label(
            self,
            text=f"Current Label: {current_label}",
            font=("Arial", 11),
            bg=DARK_THEME_BG,
            fg="#ffaa00"
        )
        label_display.pack(pady=5)
        
        # Buttons
        button_frame = tk.Frame(self, bg=DARK_THEME_BG)
        button_frame.pack(pady=20)
        
        real_button = tk.Button(
            button_frame,
            text="Mark as REAL",
            font=("Arial", 14, "bold"),
            bg=REAL_COLOR,
            fg=DARK_THEME_FG,
            command=lambda: self.label_image("Real"),
            padx=20,
            pady=10,
            width=15
        )
        real_button.pack(side=tk.LEFT, padx=10)
        
        bot_button = tk.Button(
            button_frame,
            text="Mark as BOT",
            font=("Arial", 14, "bold"),
            bg=BOT_COLOR,
            fg="#000000",
            command=lambda: self.label_image("Bot"),
            padx=20,
            pady=10,
            width=15
        )
        bot_button.pack(side=tk.LEFT, padx=10)
        
        # Navigation
        nav_frame = tk.Frame(self, bg=DARK_THEME_BG)
        nav_frame.pack(pady=10)
        
        prev_button = tk.Button(
            nav_frame,
            text="← Previous",
            font=("Arial", 12),
            command=self.prev_image,
            padx=15,
            pady=8
        )
        prev_button.pack(side=tk.LEFT, padx=5)
        
        next_button = tk.Button(
            nav_frame,
            text="Next →",
            font=("Arial", 12),
            command=self.next_image,
            padx=15,
            pady=8
        )
        next_button.pack(side=tk.LEFT, padx=5)
        
        # Save and Exit
        save_button = tk.Button(
            nav_frame,
            text="Save & Exit",
            font=("Arial", 12, "bold"),
            command=self.save_and_exit,
            bg="#00aa00",
            fg=DARK_THEME_FG,
            padx=15,
            pady=8
        )
        save_button.pack(side=tk.LEFT, padx=5)
    
    def label_image(self, label):
        """Assign a label to the current image."""
        current_image = self.image_files[self.current_index]
        db_path = f"assets/{current_image.name}"
        
        self.image_metadata[db_path] = {
            "file_path": db_path,
            "label": label,
            "difficulty": "Medium"
        }
        
        messagebox.showinfo("Labeled", f"Marked as {label}. Moving to next image...")
        self.next_image()
    
    def next_image(self):
        """Move to next image."""
        if self.current_index < len(self.image_files) - 1:
            self.current_index += 1
            self.show_labeler()
        else:
            messagebox.showinfo("End", "You've reached the last image!")
    
    def prev_image(self):
        """Move to previous image."""
        if self.current_index > 0:
            self.current_index -= 1
            self.show_labeler()
    
    def save_and_exit(self):
        """Save metadata and exit."""
        # Convert to list for JSON
        metadata_list = list(self.image_metadata.values())
        
        try:
            with open("database.json", "w") as f:
                json.dump(metadata_list, f, indent=2)
            messagebox.showinfo("Saved", f"Successfully saved {len(metadata_list)} image labels!")
            self.quit()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save metadata: {e}")
    
    def clear_window(self):
        """Clear all widgets."""
        for widget in self.winfo_children():
            widget.destroy()


if __name__ == "__main__":
    app = ImageLabelManager()
    app.mainloop()
