"""
main.py
Primary GUI and game loop for the "Bot or Not" game.
"""

import tkinter as tk
from tkinter import messagebox, filedialog
import json
import os
import time
import random
import shutil
from PIL import Image, ImageTk
from pathlib import Path

# Constants for the game
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700
DARK_THEME_BG = "#1e1e1e"
DARK_THEME_FG = "#ffffff"
REAL_COLOR = "#007bff"
BOT_COLOR = "#00ff00"
ERROR_COLOR = "#ff4444"
SUCCESS_COLOR = "#00aa00"
MIN_CLICK_INTERVAL = 0.5  # Minimum seconds between submissions to prevent cheating
TOTAL_ROUNDS = 12  # Fixed number of rounds in the game

class ScoringSystem:
    """Handles scoring calculations for 12-round game."""
    
    def calculate_score(self, is_correct, confidence, round_number):
        """
        Calculate score based on confidence and round number.
        Formula: confidence * 2 * round_number (only for correct answers)
        
        Args:
            is_correct: Boolean indicating if the answer is correct
            confidence: Integer between 1 and 10 (confidence level)
            round_number: Current round number (1-12)
        
        Returns:
            Integer score (0 if incorrect)
        """
        if is_correct:
            return confidence * 2 * round_number
        else:
            return 0


class BotOrNotApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bot or Not")
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.configure(bg=DARK_THEME_BG)
        self.resizable(False, False)
        self.state('zoomed')  # Fullscreen on Windows
        
        # Game state
        self.player_name = ""
        self.score = 0
        self.total_correct = 0
        self.image_metadata = []
        self.current_round = 0
        self.current_image_path = None
        self.correct_label = None
        self.last_submission_time = 0
        self.game_results = []
        
        # Initialize scoring system
        self.scoring = ScoringSystem()
        
        # Load assets and metadata
        self.load_metadata()
        self.load_assets()
        
        # Start screen
        self.show_start_screen()
    
    def load_metadata(self):
        """Load image metadata from database.json"""
        metadata_path = "database.json"
        if os.path.exists(metadata_path):
            try:
                with open(metadata_path, "r") as file:
                    self.image_metadata = json.load(file)
                if not self.image_metadata:
                    self.image_metadata = self.generate_sample_metadata()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load metadata: {e}")
                self.image_metadata = self.generate_sample_metadata()
        else:
            # Create sample metadata if file doesn't exist
            self.image_metadata = self.generate_sample_metadata()
            self.save_metadata()
    
    def generate_sample_metadata(self):
        """Generate sample metadata for testing."""
        return [
            {
                "file_path": "assets/image1.jpg",
                "label": "Real",
                "difficulty": "Easy"
            },
            {
                "file_path": "assets/image2.jpg",
                "label": "Bot",
                "difficulty": "Medium"
            }
        ]
    
    def save_metadata(self):
        """Save metadata to database.json"""
        with open("database.json", "w") as file:
            json.dump(self.image_metadata, file, indent=2)
    
    def load_assets(self):
        """Scan assets folder and load image metadata."""
        assets_dir = Path("assets")
        if assets_dir.exists():
            # Get all image files
            image_files = list(assets_dir.glob("*.jpg")) + list(assets_dir.glob("*.png")) + \
                         list(assets_dir.glob("*.JPG")) + list(assets_dir.glob("*.PNG"))
            
            if image_files:
                # If we have metadata, filter to only include existing files
                if self.image_metadata:
                    self.image_metadata = [m for m in self.image_metadata if os.path.exists(m.get("file_path", ""))]
                else:
                    # If no metadata, generate it from found images
                    self.image_metadata = self.generate_metadata_from_images(image_files)
    
    def generate_metadata_from_images(self, image_files):
        """Generate metadata for images when none exists."""
        metadata = []
        for img_file in image_files:
            # Alternate between Real and Bot for generated labels
            label = "Bot" if len(metadata) % 2 == 0 else "Real"
            metadata.append({
                "file_path": f"assets/{img_file.name}",
                "label": label,
                "difficulty": "Medium"
            })
        return metadata
    
    def show_start_screen(self):
        """Display the start screen with title, rules, and name entry."""
        self.clear_window()
        
        # Create a scrollable frame for the entire content
        main_frame = tk.Frame(self, bg=DARK_THEME_BG)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Title
        title_label = tk.Label(
            main_frame, 
            text="Bot or Not", 
            font=("Arial", 36, "bold"), 
            bg=DARK_THEME_BG, 
            fg=DARK_THEME_FG
        )
        title_label.pack(pady=20)
        
        # Subtitle
        subtitle_label = tk.Label(
            main_frame,
            text="Decide if the image is Real or AI-Generated",
            font=("Arial", 14),
            bg=DARK_THEME_BG,
            fg="#aaaaaa"
        )
        subtitle_label.pack(pady=10)
        
        # Rules section
        rules_label = tk.Label(
            main_frame,
            text="GAME RULES:",
            font=("Arial", 14, "bold"),
            bg=DARK_THEME_BG,
            fg=REAL_COLOR
        )
        rules_label.pack(pady=(20, 10))
        
        rules_text = tk.Label(
            main_frame,
            text=(
                "• 12 rounds total - each round has higher risk/reward\n"
                "• For each round: choose your confidence level (1-10)\n"
                "• Points Formula: Confidence × 2 × Round Number\n"
                "• Example: Round 5 with confidence 8 = 8 × 2 × 5 = 80 points\n"
                "• You earn points only for correct answers\n"
                "• Later rounds are worth more, so confidence matters more!"
            ),
            font=("Arial", 11),
            bg=DARK_THEME_BG,
            fg="#cccccc",
            justify=tk.LEFT
        )
        rules_text.pack(pady=10, padx=20)
        
        # Name entry section
        name_frame = tk.Frame(main_frame, bg=DARK_THEME_BG)
        name_frame.pack(pady=30)
        
        name_label = tk.Label(
            name_frame, 
            text="Enter Your Name:", 
            font=("Arial", 14), 
            bg=DARK_THEME_BG, 
            fg=DARK_THEME_FG
        )
        name_label.pack()
        
        self.name_entry = tk.Entry(
            name_frame, 
            font=("Arial", 14),
            width=30,
            bg="#333333",
            fg=DARK_THEME_FG,
            insertbackground=DARK_THEME_FG
        )
        self.name_entry.pack(pady=10)
        self.name_entry.bind("<Return>", lambda e: self.start_game())
        
        # Buttons frame
        button_frame = tk.Frame(main_frame, bg=DARK_THEME_BG)
        button_frame.pack(pady=20)
        
        # Start button
        start_button = tk.Button(
            button_frame, 
            text="Start Game", 
            font=("Arial", 16, "bold"), 
            bg=REAL_COLOR, 
            fg=DARK_THEME_FG,
            command=self.start_game,
            activebackground="#0055aa",
            activeforeground=DARK_THEME_FG,
            padx=20,
            pady=10
        )
        start_button.pack(side=tk.LEFT, padx=10)
        
        # Upload images button
        upload_button = tk.Button(
            button_frame,
            text="Upload Images",
            font=("Arial", 14, "bold"),
            bg="#FFA500",
            fg=DARK_THEME_FG,
            command=self.upload_images,
            activebackground="#FF8C00",
            padx=20,
            pady=10
        )
        upload_button.pack(side=tk.LEFT, padx=10)
    
    def start_game(self):
        """Initialize and start the game."""
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("Invalid Input", "Please enter your name!")
            return
        
        self.player_name = name
        self.score = 0
        self.total_correct = 0
        self.current_round = 0
        self.game_results = []
        
        if len(self.image_metadata) < TOTAL_ROUNDS:
            messagebox.showerror(
                "Not Enough Images", 
                f"You need at least {TOTAL_ROUNDS} images. Currently have {len(self.image_metadata)}.\n\nPlease upload more images."
            )
            return
        
        # Randomly select 12 images from available images
        selected_indices = random.sample(range(len(self.image_metadata)), TOTAL_ROUNDS)
        self.selected_images = [self.image_metadata[i] for i in selected_indices]
        
        self.show_game_screen()
    
    def upload_images(self):
        """Open file dialog to upload images."""
        folder_path = filedialog.askdirectory(title="Select folder containing your images")
        if not folder_path:
            return
        
        # Create assets directory if it doesn't exist
        assets_dir = Path("assets")
        assets_dir.mkdir(exist_ok=True)
        
        # Copy images from selected folder to assets
        image_files = list(Path(folder_path).glob("*.jpg")) + list(Path(folder_path).glob("*.png")) + \
                      list(Path(folder_path).glob("*.JPG")) + list(Path(folder_path).glob("*.PNG"))
        
        if not image_files:
            messagebox.showwarning("No Images", "No .jpg or .png images found in the selected folder.")
            return
        
        copied_count = 0
        for img_file in image_files:
            try:
                destination = assets_dir / img_file.name
                shutil.copy2(str(img_file), str(destination))
                copied_count += 1
            except Exception as e:
                print(f"Error copying {img_file}: {e}")
        
        # Reload metadata
        self.load_metadata()
        self.load_assets()
        
        messagebox.showinfo(
            "Upload Complete",
            f"Successfully copied {copied_count} images to the assets folder!"
        )
        
        # Refresh display
        self.show_start_screen()
    
    def show_game_screen(self):
        """Display the main game screen with image and controls."""
        self.clear_window()
        
        if self.current_round >= TOTAL_ROUNDS:
            self.show_end_screen()
            return
        
        # Get current image metadata
        current_metadata = self.selected_images[self.current_round]
        self.correct_label = current_metadata["label"]
        self.current_image_path = current_metadata["file_path"]
        
        # Header with progress and score
        header_frame = tk.Frame(self, bg=DARK_THEME_BG)
        header_frame.pack(fill=tk.X, padx=20, pady=10)
        
        progress_label = tk.Label(
            header_frame,
            text=f"Round {self.current_round + 1}/{TOTAL_ROUNDS}",
            font=("Arial", 12),
            bg=DARK_THEME_BG,
            fg="#aaaaaa"
        )
        progress_label.pack(side=tk.LEFT)
        
        score_label = tk.Label(
            header_frame,
            text=f"Score: {self.score}",
            font=("Arial", 12, "bold"),
            bg=DARK_THEME_BG,
            fg=DARK_THEME_FG
        )
        score_label.pack(side=tk.RIGHT)
        
        # Image display
        image_frame = tk.Frame(self, bg=DARK_THEME_BG)
        image_frame.pack(pady=10, expand=False)
        
        if os.path.exists(self.current_image_path):
            try:
                # Load and scale image
                img = Image.open(self.current_image_path)
                img.thumbnail((600, 400), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                
                image_label = tk.Label(image_frame, image=photo, bg=DARK_THEME_BG)
                image_label.image = photo  # Keep a reference
                image_label.pack()
            except Exception as e:
                error_label = tk.Label(
                    image_frame,
                    text=f"Error loading image: {e}",
                    font=("Arial", 12),
                    bg=DARK_THEME_BG,
                    fg=ERROR_COLOR
                )
                error_label.pack(pady=50)
        else:
            # Placeholder if image doesn't exist
            placeholder_label = tk.Label(
                image_frame,
                text="[Image not found]",
                font=("Arial", 16),
                bg="#333333",
                fg="#888888",
                width=40,
                height=15
            )
            placeholder_label.pack()
        
        # Confidence slider
        slider_frame = tk.Frame(self, bg=DARK_THEME_BG)
        slider_frame.pack(pady=10)
        
        slider_label = tk.Label(
            slider_frame,
            text="Confidence Level:",
            font=("Arial", 12),
            bg=DARK_THEME_BG,
            fg=DARK_THEME_FG
        )
        slider_label.pack()
        
        self.confidence_slider = tk.Scale(
            slider_frame,
            from_=1,
            to=10,
            orient=tk.HORIZONTAL,
            length=300,
            bg="#333333",
            fg=DARK_THEME_FG,
            troughcolor="#444444",
            resolution=1
        )
        self.confidence_slider.set(5)
        self.confidence_slider.pack()
        
        # Show potential points at current confidence
        round_num = self.current_round + 1
        confidence = self.confidence_slider.get()
        potential_points = confidence * 2 * round_num
        
        points_display = tk.Label(
            slider_frame,
            text=f"1 (Not Sure) ← → 10 (Very Sure) | Potential Points: {potential_points}",
            font=("Arial", 10),
            bg=DARK_THEME_BG,
            fg="#ffaa00"
        )
        points_display.pack()
        
        # Update points display when slider changes
        def update_points(*args):
            confidence = self.confidence_slider.get()
            potential_points = confidence * 2 * round_num
            points_display.config(
                text=f"1 (Not Sure) ← → 10 (Very Sure) | Potential Points: {potential_points}"
            )
        
        self.confidence_slider.config(command=update_points)
        
        # Buttons for Real and Bot
        button_frame = tk.Frame(self, bg=DARK_THEME_BG)
        button_frame.pack(pady=10)
        
        real_button = tk.Button(
            button_frame,
            text="REAL",
            font=("Arial", 14, "bold"),
            bg=REAL_COLOR,
            fg=DARK_THEME_FG,
            command=lambda: self.submit_answer("Real"),
            activebackground="#0055aa",
            padx=20,
            pady=10,
            width=12
        )
        real_button.pack(side=tk.LEFT, padx=20)
        
        bot_button = tk.Button(
            button_frame,
            text="BOT",
            font=("Arial", 14, "bold"),
            bg=BOT_COLOR,
            fg="#000000",
            command=lambda: self.submit_answer("Bot"),
            activebackground="#00cc00",
            padx=20,
            pady=10,
            width=12
        )
        bot_button.pack(side=tk.LEFT, padx=20)
    
    def submit_answer(self, player_choice):
        """Process the player's answer."""
        current_time = time.time()
        
        # Cheat detection: prevent too-fast clicks
        if current_time - self.last_submission_time < MIN_CLICK_INTERVAL:
            messagebox.showwarning("Too Fast!", "Please wait a moment before submitting again.")
            return
        
        self.last_submission_time = current_time
        
        # Check if answer is correct
        is_correct = player_choice == self.correct_label
        
        # Update correct count
        if is_correct:
            self.total_correct += 1
        
        # Get confidence multiplier
        confidence = self.confidence_slider.get()
        round_num = self.current_round + 1
        
        # Calculate score using new formula: confidence * 2 * round_number (only for correct)
        points = self.scoring.calculate_score(is_correct, confidence, round_num)
        self.score += points
        
        # Store result
        self.game_results.append({
            "image": self.current_image_path,
            "correct_answer": self.correct_label,
            "player_answer": player_choice,
            "is_correct": is_correct,
            "confidence": confidence,
            "round": round_num,
            "points_earned": points
        })
        
        # Show feedback
        self.show_feedback(is_correct, points)
        
        # Move to next round
        self.current_round += 1
        self.after(1500, self.show_game_screen)
    
    def show_feedback(self, is_correct, points):
        """Display feedback for the player's answer."""
        self.clear_window()
        
        # Feedback color and message
        if is_correct:
            bg_color = SUCCESS_COLOR
            message = "✓ CORRECT!"
        else:
            bg_color = ERROR_COLOR
            message = "✗ INCORRECT!"
        
        # Glow effect background
        feedback_frame = tk.Frame(self, bg=bg_color)
        feedback_frame.pack(fill=tk.BOTH, expand=True)
        
        # Feedback message
        feedback_label = tk.Label(
            feedback_frame,
            text=message,
            font=("Arial", 36, "bold"),
            bg=bg_color,
            fg=DARK_THEME_FG
        )
        feedback_label.pack(pady=50)
        
        # Points earned
        if points > 0:
            points_text = f"+{points} points"
        else:
            points_text = f"0 points (incorrect)"
        
        points_label = tk.Label(
            feedback_frame,
            text=points_text,
            font=("Arial", 24, "bold"),
            bg=bg_color,
            fg=DARK_THEME_FG
        )
        points_label.pack(pady=20)
        
        # Current score
        score_label = tk.Label(
            feedback_frame,
            text=f"Total Score: {self.score}",
            font=("Arial", 16, "bold"),
            bg=bg_color,
            fg=DARK_THEME_FG
        )
        score_label.pack(pady=20)
    
    def show_end_screen(self):
        """Display the end screen with final score."""
        self.clear_window()
        
        # Calculate accuracy
        accuracy = (self.total_correct / TOTAL_ROUNDS * 100) if TOTAL_ROUNDS > 0 else 0
        
        # Title
        end_label = tk.Label(
            self,
            text="Game Over!",
            font=("Arial", 36, "bold"),
            bg=DARK_THEME_BG,
            fg=DARK_THEME_FG
        )
        end_label.pack(pady=20)
        
        # Player name
        name_label = tk.Label(
            self,
            text=f"Player: {self.player_name}",
            font=("Arial", 16),
            bg=DARK_THEME_BG,
            fg="#aaaaaa"
        )
        name_label.pack(pady=10)
        
        # Results frame
        results_frame = tk.Frame(self, bg="#333333")
        results_frame.pack(pady=20, padx=40, fill=tk.BOTH, expand=True)
        
        # Score
        score_label = tk.Label(
            results_frame,
            text=f"Final Score: {self.score}",
            font=("Arial", 48, "bold"),
            bg="#333333",
            fg=REAL_COLOR
        )
        score_label.pack(pady=40)
        
        # Accuracy
        accuracy_label = tk.Label(
            results_frame,
            text=f"Accuracy: {accuracy:.1f}% ({self.total_correct}/{TOTAL_ROUNDS} correct)",
            font=("Arial", 18),
            bg="#333333",
            fg=BOT_COLOR
        )
        accuracy_label.pack(pady=20)
        
        # Buttons
        button_frame = tk.Frame(self, bg=DARK_THEME_BG)
        button_frame.pack(pady=20)
        
        play_again_button = tk.Button(
            button_frame,
            text="Play Again",
            font=("Arial", 14, "bold"),
            bg=REAL_COLOR,
            fg=DARK_THEME_FG,
            command=self.reset_game,
            padx=15,
            pady=8
        )
        play_again_button.pack(side=tk.LEFT, padx=10)
        
        exit_button = tk.Button(
            button_frame,
            text="Exit",
            font=("Arial", 14, "bold"),
            bg=ERROR_COLOR,
            fg=DARK_THEME_FG,
            command=self.quit,
            padx=15,
            pady=8
        )
        exit_button.pack(side=tk.LEFT, padx=10)
    
    def reset_game(self):
        """Reset the game state and return to start screen."""
        self.show_start_screen()
    
    def clear_window(self):
        """Clear all widgets from the window."""
        for widget in self.winfo_children():
            widget.destroy()


if __name__ == "__main__":
    app = BotOrNotApp()
    app.mainloop()