# Bot or Not

An image-based intuition game for live events where players decide if images are "Real" (Human-made/Photographed) or "Bot" (AI-generated).

## Features

### Dynamic Scoring System
- **Base Score**: +100 points for correct, -50 points for incorrect
- **Confidence Multiplier**: 1.0x (Not Sure) to 2.0x (Very Sure)
  - A correct answer at 2.0x confidence = 200 points
  - An incorrect answer at 2.0x confidence = -100 points
- **Streak Bonus**: Every 3 consecutive correct answers adds +50 bonus points
- **Speed Multiplier**: Points decay over time
  - Full points up to 30 seconds
  - Partial points between 30-60 seconds
  - Zero points after 60 seconds
- **Cheat Detection**: Prevents submitting answers too quickly (<0.5 seconds)

### Game Features
- **Start Screen**: Event branding with player name entry
- **Game Loop**: 
  - Display image
  - Confidence slider adjustment
  - Real/Bot button selection
  - Instant visual feedback (Green/Red glow)
  - Auto-advance to next question
- **End Screen**: 
  - Final score display
  - Accuracy percentage
  - Top 10 Leaderboard
  - Play again or exit options

### Asset Management
- Automatically scans `/assets` folder for images
- Supports `.jpg` and `.png` formats
- Automatic image scaling to fit screen without losing aspect ratio
- Metadata stored in `database.json`

### User Interface
- Clean dark-themed design (#1e1e1e background)
- Color-coded buttons:
  - Blue (#007bff) for "Real"
  - Green (#00ff00) for "Bot"
  - Red (#ff4444) for errors
  - Green (#00aa00) for success

## How to Play

1. **Start**: Enter your name and click "Start Game"
2. **View Image**: An image will be displayed on screen
3. **Evaluate**: Look at the image and decide if it's Real or Bot
4. **Set Confidence**: Use the slider to set your confidence level (1.0x to 2.0x)
5. **Submit**: Click either "REAL" or "BOT"
6. **Feedback**: See instant feedback (correct/incorrect) and points earned
7. **Repeat**: Continue until all images are shown
8. **Results**: View your final score and compare on the leaderboard

## Scoring Examples

| Scenario | Points |
|----------|--------|
| Correct at 1.0x confidence in 15 seconds | 100 |
| Correct at 2.0x confidence in 15 seconds | 200 |
| Incorrect at 1.0x confidence | -50 |
| Incorrect at 2.0x confidence | -100 |
| 3rd correct in a streak (bonus) | +50 |
| Correct after 45 seconds | ~75 |
| Correct after 70 seconds | 0 |

## Setup Instructions

### Requirements
- Python 3.10 or higher
- Windows, macOS, or Linux

### Installation

1. **Clone or download the project**
   ```bash
   cd bot_or_not
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Prepare assets** (Optional)
   - Create an `assets` folder in the project directory
   - Add `.jpg` or `.png` image files to the folder
   - The game will automatically scan for images and use default metadata

4. **Run the game**
   ```bash
   python main.py
   ```

## Project Structure

```
bot_or_not/
├── main.py              # Primary GUI and game loop
├── database.json        # Image metadata (file path, label, difficulty)
├── leaderboard.csv      # Auto-generated leaderboard (created after first game)
├── requirements.txt     # Python dependencies
├── README.md            # This file
└── assets/              # Image folder (create with your images)
    ├── image1.jpg
    ├── image2.jpg
    └── ...
```

## Configuration

### Adjusting Game Difficulty
Edit `database.json` to change the difficulty levels:
- `Easy`: Simple images to distinguish
- `Medium`: Moderate challenge
- `Hard`: Very similar AI and real images

### Customizing Scoring
Edit the `ScoringSystem` class in `main.py`:
```python
self.base_correct = 100          # Points for correct answer
self.base_incorrect = -50        # Points for incorrect answer
self.streak_bonus = 50           # Bonus per streak
self.streak_threshold = 3        # How many correct for bonus
```

### Changing Cheat Detection Threshold
Edit the constant in `main.py`:
```python
MIN_CLICK_INTERVAL = 0.5  # Minimum seconds between submissions
```

## Files Generated

### leaderboard.csv
Auto-generated after each game with format:
```
Name,Score
Player1,1250
Player2,980
...
```

## Technical Details

- **GUI Framework**: Tkinter (Python built-in)
- **Image Handling**: Pillow (PIL)
- **Data Format**: JSON for metadata, CSV for leaderboard
- **Performance**: Lightweight, runs smoothly on any laptop (no GPU required)
- **Image Scaling**: Maintains aspect ratio while fitting to screen

## Troubleshooting

### No images appear
- Check that the `assets` folder exists in the project directory
- Ensure image files have `.jpg` or `.png` extensions
- Verify image file paths are correct in `database.json`

### Images look stretched
- Images are automatically scaled to 600x400 pixels
- If they appear stretched, resize your source images to have similar aspect ratios

### Leaderboard doesn't save
- Ensure the program has write permissions in the project directory
- Check that `leaderboard.csv` is not read-only

## Game Loop Flow

```
Start Screen
    ↓
[Enter Name]
    ↓
Game Screen (per image)
    ├─ Display image
    ├─ Set confidence
    ├─ Choose Real/Bot
    ├─ Validate (not too fast)
    ├─ Calculate score
    ├─ Show feedback
    └─ Move to next
    ↓
End Screen
    ├─ Final score
    ├─ Accuracy %
    ├─ Show leaderboard
    └─ Play Again / Exit
```

## Live Event Tips

1. **Speed**: The speed multiplier creates urgency without being harsh
2. **Confidence**: The slider is the "hook" - players love the risk/reward
3. **Leaderboard**: Display the leaderboard on a screen to encourage competition
4. **Replaying**: Players will try multiple times to beat the top score

## Future Enhancements

- Multiplayer mode with real-time scoring
- Sound effects and music
- Different game modes (Time Attack, Survival, etc.)
- Difficulty selection before starting
- Screenshot feature for social sharing
- More detailed statistics per round

## License

MIT License - Feel free to use and modify for your event.

## Support

For issues or questions, please check the error messages displayed in-game. Common issues are usually related to missing image files or incorrect paths in `database.json`.