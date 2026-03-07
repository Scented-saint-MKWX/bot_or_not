"""
main.py
Primary GUI and game loop for the "Bot or Not" game.
"""

import tkinter as tk
from tkinter import messagebox
import json
import os
import time
import random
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
QUESTIONS_PER_GAME = 10   # How many images to randomly pick from the pool each game

class ScoringSystem:
    """Handles dynamic scoring calculations."""
    
    def __init__(self):
        self.base_correct = 100
        self.streak_bonus = 50
        self.streak_threshold = 3
        
    def calculate_score(self, is_correct, time_taken, streak):
        """
        Calculate score based on speed, accuracy, and streak.

        Correct answer:
          - Full 100 pts if answered in <=5s
          - Linearly decays to 50 pts at 20s
          - Decays further to 10 pts at 30s
          - 0 pts after 30s
        Wrong answer: always -50 pts, streak resets.
        Streak bonus: +50 pts every 3 consecutive correct answers.
        """
        if not is_correct:
            return -50

        if time_taken <= 5:
            score = 100
        elif time_taken <= 20:
            # 100 → 50 over 15 seconds
            score = 100 - ((time_taken - 5) / 15) * 50
        elif time_taken <= 30:
            # 50 → 10 over 10 seconds
            score = 50 - ((time_taken - 20) / 10) * 40
        else:
            score = 0

        if streak > 0 and streak % self.streak_threshold == 0:
            score += self.streak_bonus

        return int(score)


class BotOrNotApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bot or Not")
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.configure(bg=DARK_THEME_BG)
        self.resizable(False, False)
        
        # Game state
        self.player_name = ""
        self.score = 0
        self.streak = 0
        self.total_correct = 0
        self.total_questions = 0
        self.all_images = []       # Full pool loaded from database.json
        self.image_metadata = []   # Subset selected for current game
        self.current_image_index = 0
        self.current_image_path = None
        self.correct_label = None
        self.start_time = None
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
                    self.all_images = json.load(file)
                if not self.all_images:
                    self.all_images = self.generate_sample_metadata()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load metadata: {e}")
                self.all_images = self.generate_sample_metadata()
        else:
            # Create sample metadata if file doesn't exist
            self.all_images = self.generate_sample_metadata()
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
            json.dump(self.all_images, file, indent=2)
    
    def load_assets(self):
        """Scan assets folder and load image metadata."""
        assets_dir = Path("assets")
        if assets_dir.exists():
            image_files = list(assets_dir.glob("*.jpg")) + list(assets_dir.glob("*.png"))
            if image_files:
                # Images found in assets folder
                # Use metadata from database.json if available
                if self.all_images:
                    # Filter master pool to only include files that exist in assets
                    self.all_images = [m for m in self.all_images if os.path.exists(m.get("file_path", ""))]
    
    def show_start_screen(self):
        """Display the start screen with title and name entry."""
        self.clear_window()
        
        # Title
        title_label = tk.Label(
            self, 
            text="Bot or Not", 
            font=("Arial", 36, "bold"), 
            bg=DARK_THEME_BG, 
            fg=DARK_THEME_FG
        )
        title_label.pack(pady=30)
        
        # Subtitle
        subtitle_label = tk.Label(
            self,
            text="Decide if the image is Real or AI-Generated",
            font=("Arial", 14),
            bg=DARK_THEME_BG,
            fg="#aaaaaa"
        )
        subtitle_label.pack(pady=10)
        
        # Name entry section
        name_frame = tk.Frame(self, bg=DARK_THEME_BG)
        name_frame.pack(pady=40)
        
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
        
        # Start button
        start_button = tk.Button(
            self, 
            text="Start Game", 
            command=self.start_game,
            font=("Helvetica", 14, "bold"),    # Helvetica/Segoe UI feels cleaner than Arial
            bg="#38BDF8",                      # Brighter, modern accent color
            fg="#0F172A",                      # Dark text on bright background for contrast
            activebackground="#7DD3FC",        # Lighter shade when clicked
            activeforeground="#0F172A",
            bd=0,                              # Remove the border entirely
            relief=tk.FLAT,                    # Flat design
            padx=40,                           # Wide horizontal padding for a "pill" feel
            pady=15,                           # Vertical padding
            cursor="hand2"
        )
        start_button.pack(pady=20)
    
    def start_game(self):
        """Initialize and start the game."""
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("Invalid Input", "Please enter your name!")
            return

        leaderboard = self.load_leaderboard()
        existing_scores = {n: s for n, s in leaderboard}

        if name in existing_scores:
            # Returning player — confirm they want to continue
            best = existing_scores[name]
            proceed = messagebox.askyesno(
                "Welcome Back!",
                f"Welcome back, {name}!\nYour personal best: {best} pts.\nPlay to beat it?"
            )
            if not proceed:
                return
        
        self.player_name = name
        self.score = 0
        self.streak = 0
        self.total_correct = 0
        self.current_image_index = 0
        self.game_results = []
        self.selected_answer = None
        
        if not self.all_images:
            messagebox.showerror("Error", "No images found. Please add images to the 'assets' folder.")
            return
        
        # Randomly pick a fresh subset from the full pool each game
        k = min(QUESTIONS_PER_GAME, len(self.all_images))
        self.image_metadata = random.sample(self.all_images, k)
        self.total_questions = len(self.image_metadata)
        
        self.show_game_screen()
    
    def show_game_screen(self):
        """Display the main game screen with image and controls."""
        self.clear_window()
        
        if self.current_image_index >= self.total_questions:
            self.show_end_screen()
            return
        
        # Get current image metadata
        current_metadata = self.image_metadata[self.current_image_index]
        self.correct_label = current_metadata["label"]
        self.current_image_path = current_metadata["file_path"]
        
        # Track time for speed multiplier
        self.start_time = time.time()
        self.selected_answer = None
        
        # Header with progress and score
        header_frame = tk.Frame(self, bg=DARK_THEME_BG)
        header_frame.pack(fill=tk.X, padx=20, pady=5)
        
        progress_label = tk.Label(
            header_frame,
            text=f"Question {self.current_image_index + 1}/{self.total_questions}",
            font=("Arial", 12),
            bg=DARK_THEME_BG,
            fg="#aaaaaa"
        )
        progress_label.pack(side=tk.LEFT)
        
        score_label = tk.Label(
            header_frame,
            text=f"Score: {self.score} | Streak: {self.streak}",
            font=("Arial", 12, "bold"),
            bg=DARK_THEME_BG,
            fg=DARK_THEME_FG
        )
        score_label.pack(side=tk.RIGHT)
        
        # Image display
        image_frame = tk.Frame(self, bg=DARK_THEME_BG)
        image_frame.pack(pady=8)
        
        if os.path.exists(self.current_image_path):
            try:
                # Load and scale image
                img = Image.open(self.current_image_path)
                img.thumbnail((560, 300), Image.Resampling.LANCZOS)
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
                error_label.pack(pady=20)
        else:
            # Placeholder if image doesn't exist
            placeholder_label = tk.Label(
                image_frame,
                text="[Image not found]",
                font=("Arial", 16),
                bg="#333333",
                fg="#888888",
                width=40,
                height=10
            )
            placeholder_label.pack()
        
        # Confidence slider
        # (removed — scoring is now based on speed, accuracy, and streak)

        # REAL / BOT selection buttons
        button_frame = tk.Frame(self, bg=DARK_THEME_BG)
        button_frame.pack(pady=6)

        self.real_button = tk.Button(
            button_frame,
            text="REAL",
            font=("Helvetica", 12, "bold"), # Modern font
            bg="#1e1e1e",                   # Dark background to match theme
            fg=REAL_COLOR,                  # Blue text color
            command=lambda: self.select_answer("Real"),
            activebackground=REAL_COLOR,    # Solid blue when clicked
            activeforeground=DARK_THEME_FG,
            bd=0,                           # Remove 3D border
            highlightthickness=2,           # Create a flat border instead
            highlightbackground=REAL_COLOR, # Color of the flat border
            padx=20,
            pady=10,
            width=12,
            cursor="hand2",                 # Modern pointer cursor
            relief=tk.FLAT        
        )
        self.real_button.pack(side=tk.LEFT, padx=16)

        self.bot_button = tk.Button(
            button_frame,
            text="BOT",
            font=("Arial", 13, "bold"),
            bg=BOT_COLOR,
            fg="#000000",
            command=lambda: self.select_answer("Bot"),
            activebackground="#00cc00",
            padx=16,
            pady=8,
            width=12,
            relief=tk.RAISED,
            bd=3
        )
        self.bot_button.pack(side=tk.LEFT, padx=16)

        # Submit button — disabled until a choice is made
        self.submit_button = tk.Button(
            self,
            text="Submit",
            font=("Arial", 13, "bold"),
            bg="#555555",
            fg="#aaaaaa",
            state=tk.DISABLED,
            command=self.submit_answer,
            padx=24,
            pady=8,
            width=14
        )
        self.submit_button.pack(pady=6)
    
    def select_answer(self, choice):
        """Highlight the selected REAL/BOT button and enable Submit."""
        self.selected_answer = choice
        if choice == "Real":
            self.real_button.config(relief=tk.SUNKEN, bd=5)
            self.bot_button.config(relief=tk.RAISED, bd=3)
        else:
            self.bot_button.config(relief=tk.SUNKEN, bd=5)
            self.real_button.config(relief=tk.RAISED, bd=3)
        self.submit_button.config(state=tk.NORMAL, bg="#ffffff", fg="#000000")

    def submit_answer(self):
        """Process the player's answer."""
        player_choice = self.selected_answer
        if not player_choice:
            return

        current_time = time.time()

        # Cheat detection: prevent too-fast clicks
        if current_time - self.last_submission_time < MIN_CLICK_INTERVAL:
            messagebox.showwarning("Too Fast!", "Please wait a moment before submitting again.")
            return

        self.last_submission_time = current_time

        # Calculate time taken
        time_taken = current_time - self.start_time
        
        # Check if answer is correct
        is_correct = player_choice == self.correct_label
        
        # Update streak
        if is_correct:
            self.streak += 1
            self.total_correct += 1
        else:
            self.streak = 0
        
        # Get confidence multiplier
        # confidence = self.confidence_slider.get()  # removed

        # Calculate score
        points = self.scoring.calculate_score(is_correct, time_taken, self.streak)
        self.score += points
        
        # Store result
        self.game_results.append({
            "image": self.current_image_path,
            "correct_answer": self.correct_label,
            "player_answer": player_choice,
            "is_correct": is_correct,
            "time_taken": time_taken,
            "points_earned": points
        })
        
        # Show feedback
        self.show_feedback(is_correct, points, time_taken)
        
        # Move to next question
        self.current_image_index += 1
        self.after(1500, self.show_game_screen)
    
    def show_feedback(self, is_correct, points, time_taken):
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
            points_color = SUCCESS_COLOR
        else:
            points_text = f"{points} points"
            points_color = ERROR_COLOR
        
        points_label = tk.Label(
            feedback_frame,
            text=points_text,
            font=("Arial", 24, "bold"),
            bg=bg_color,
            fg=DARK_THEME_FG
        )
        points_label.pack(pady=20)
        
        # Time taken
        time_label = tk.Label(
            feedback_frame,
            text=f"Time: {time_taken:.1f}s",
            font=("Arial", 14),
            bg=bg_color,
            fg=DARK_THEME_FG
        )
        time_label.pack(pady=10)
        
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
        """Display the end screen with final score and leaderboard."""
        self.clear_window()
        
        # Calculate accuracy
        accuracy = (self.total_correct / self.total_questions * 100) if self.total_questions > 0 else 0
        
        # Title
        end_label = tk.Label(
            self,
            text="Game Over!",
            font=("Arial", 32, "bold"),
            bg=DARK_THEME_BG,
            fg=DARK_THEME_FG
        )
        end_label.pack(pady=10)
        
        # Player name
        name_label = tk.Label(
            self,
            text=f"Player: {self.player_name}",
            font=("Arial", 14),
            bg=DARK_THEME_BG,
            fg="#aaaaaa"
        )
        name_label.pack(pady=4)
        
        # Results frame
        results_frame = tk.Frame(self, bg="#333333")
        results_frame.pack(pady=10, padx=40, fill=tk.X)
        
        # Score
        score_label = tk.Label(
            results_frame,
            text=f"Final Score: {self.score}",
            font=("Arial", 24, "bold"),
            bg="#333333",
            fg=REAL_COLOR
        )
        score_label.pack(pady=10)
        
        # Accuracy
        accuracy_label = tk.Label(
            results_frame,
            text=f"Accuracy: {accuracy:.1f}% ({self.total_correct}/{self.total_questions})",
            font=("Arial", 16),
            bg="#333333",
            fg=BOT_COLOR
        )
        accuracy_label.pack(pady=6)
        
        # Leaderboard
        self.save_score_to_leaderboard()
        leaderboard = self.load_leaderboard()
        
        leaderboard_label = tk.Label(
            results_frame,
            text="Top Scores:",
            font=("Arial", 14, "bold"),
            bg="#333333",
            fg=DARK_THEME_FG
        )
        leaderboard_label.pack(pady=8)
        
        leaderboard_text = tk.Text(
            results_frame,
            height=6,
            width=40,
            bg="#1e1e1e",
            fg=DARK_THEME_FG,
            font=("Arial", 11),
            state=tk.DISABLED
        )
        leaderboard_text.pack(pady=6)
        
        # Populate leaderboard
        leaderboard_text.config(state=tk.NORMAL)
        for i, (name, score) in enumerate(leaderboard[:10], 1):
            leaderboard_text.insert(tk.END, f"{i}. {name}: {score}\n")
        leaderboard_text.config(state=tk.DISABLED)

        # Buttons inside results frame so they're always visible
        button_frame = tk.Frame(results_frame, bg="#333333")
        button_frame.pack(pady=12)
        
        play_again_button = tk.Button(
            button_frame,
            text="PLAY AGAIN",
            font=("Arial", 12, "bold"),
            bg=REAL_COLOR,
            fg=DARK_THEME_FG,
            activebackground="#27ae60", # Prevents the grey flash on click
            relief="flat",               # Removes the old-school 3D border
            padx=20,
            pady=10,
            command=self.reset_game        
        )
        play_again_button.pack(side=tk.LEFT, padx=10)
        
        exit_button = tk.Button(
        button_frame,
        text="EXIT",
        font=("Arial", 12, "bold"),
        bg=ERROR_COLOR,
        fg=DARK_THEME_FG,
        activebackground="#c0392b",
        relief="flat",
        padx=20,
        pady=10,
        command=self.quit        
        )
        exit_button.pack(side=tk.LEFT, padx=10)
    
    def save_score_to_leaderboard(self):
        """Save the player's score to the leaderboard CSV (one entry per username, personal best)."""
        leaderboard = self.load_leaderboard()
        scores = {n: s for n, s in leaderboard}

        # Only update if this is a new best (or first time)
        if self.score > scores.get(self.player_name, -1):
            scores[self.player_name] = self.score

        sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)

        with open("leaderboard.csv", "w") as file:
            file.write("Name,Score\n")
            for name, score in sorted_scores:
                file.write(f"{name},{score}\n")
    
    def load_leaderboard(self):
        """Load the leaderboard from CSV, one entry per unique username."""
        scores = {}
        if os.path.exists("leaderboard.csv"):
            try:
                with open("leaderboard.csv", "r") as file:
                    lines = file.readlines()[1:]  # Skip header
                    for line in lines:
                        parts = line.strip().split(",")
                        if len(parts) >= 2:
                            name = ",".join(parts[:-1])  # handle commas in names
                            score = int(parts[-1])
                            # Keep only the best score per username
                            if name not in scores or score > scores[name]:
                                scores[name] = score
            except Exception as e:
                print(f"Error loading leaderboard: {e}")
        return sorted(scores.items(), key=lambda x: x[1], reverse=True)
    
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
