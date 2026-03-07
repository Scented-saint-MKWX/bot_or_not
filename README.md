# Bot or Not - Updated Game Guide

An image-based intuition game for live events where players decide if images are "Real" (Human-made/Photographed) or "Bot" (AI-generated).

## What's New

### 12-Round Game System
- **Fixed 12 rounds** instead of variable number of questions
- **Each round has higher risk/reward** - confidence matters more in later rounds
- **Simpler scoring formula**: `Confidence × 2 × Round Number`

### New Scoring System
Points are calculated only for **correct answers**:
- **Formula**: `Confidence Level (1-10) × 2 × Round Number`
- **Round 1**: Confidence 5 = 5 × 2 × 1 = 10 points
- **Round 6**: Confidence 5 = 5 × 2 × 6 = 60 points
- **Round 12**: Confidence 10 = 10 × 2 × 12 = 240 points (maximum)
- **Incorrect answers**: 0 points (no penalty)

### Rules Display
Game rules are now displayed on the home screen before you play, so you understand the scoring system upfront.

### Random Image Selection
The game randomly selects 12 images from your complete image set each time you play, ensuring variety!

## Getting Started

### Step 1: Upload Your Images

1. **Run the main game**: `python main.py`
2. Click the **"Upload Images"** button on the start screen
3. Select the folder containing your 140 images
4. Images will be copied to the `assets/` folder

### Step 2: Label Your Images (Important!)

Each image needs a label: **Real** or **Bot**

**Option A: Using the Label Manager GUI (Recommended)**
```bash
python image_label_manager.py
```
This opens an interactive interface where you can:
- View each image
- Click "Mark as REAL" or "Mark as BOT"
- Navigate through all images
- Auto-save your labels to `database.json`

**Option B: Manual JSON Editing**
Edit `database.json` and add labels for each image:
```json
[
    {
        "file_path": "assets/image1.jpg",
        "label": "Real",
        "difficulty": "Medium"
    },
    {
        "file_path": "assets/image2.jpg",
        "label": "Bot",
        "difficulty": "Medium"
    }
]
```

### Step 3: Play the Game!

1. Run: `python main.py`
2. Enter your name
3. **Read the rules** displayed on the screen
4. Click "Start Game"
5. Play through 12 rounds:
   - View the image
   - Adjust your confidence slider (1-10)
   - Click "REAL" or "BOT"
   - See instant feedback
6. View your final score and leaderboard

## Game Flow

```
Home Screen (Rules + Name Entry)
    ↓
Round 1 Image Selection
    ↓
[12 Rounds of:]
  - Display random image
  - Set confidence level
  - Make guess (Real/Bot)
  - Instant feedback
  - Points awarded for correct answers
    ↓
Final Score Screen
    ↓
Leaderboard Display
```

## File Structure

```
bot_or_not/
├── main.py                      # Main game application
├── image_label_manager.py       # Tool to label your images
├── database.json                # Image metadata and labels
├── leaderboard.csv              # High scores
├── assets/                      # Your uploaded images
│   ├── image1.jpg
│   ├── image2.jpg
│   └── ... (up to 140 images)
├── requirements.txt
└── README.md
```

## Key Features

✅ **Easy Image Upload** - Drag and drop a folder of 140 images  
✅ **Interactive Labeler** - GUI tool to assign Real/Bot labels  
✅ **12-Round Games** - Perfect length for events or casual play  
✅ **Higher Risk in Later Rounds** - Strategy matters as stakes increase  
✅ **Random Selection** - Different 12 images each game  
✅ **Dark Theme** - Easy on the eyes  
✅ **Leaderboard** - Track top scores  

## Tips for Success

1. **Start with lower confidence** if you're unsure
2. **Increase confidence in later rounds** - they're worth more!
3. **Save your best guesses for round 12** - it's worth up to 240 points
4. **High accuracy is good** but confidence placement strategy matters more

## Installation

```bash
pip install -r requirements.txt
```

## Troubleshooting

**Q: "Not enough images" error**  
A: You need at least 12 images. Upload more images using the "Upload Images" button.

**Q: Images aren't loading**  
A: Make sure images are in the `assets/` folder and labeled in `database.json`.

**Q: Can't see my uploaded images**  
A: Run `image_label_manager.py` to verify images and add labels.

**Q: Database.json error**  
A: Make sure `database.json` has valid JSON format. Use the label manager to fix it.

**Q: How do I upload my 140 images?**  
A: On the game start screen, click "Upload Images" and select the folder containing all your images. They'll be copied to the `assets` folder automatically.

**Q: Do I have to label all 140 images?**  
A: No, you only need to label 12 to start playing. Label more images to have more variety in future games.

## Questions or Issues?

Review the game rules on the home screen or check this README for guidance!
