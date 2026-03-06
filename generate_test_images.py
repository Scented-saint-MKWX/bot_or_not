"""
generate_test_images.py
Helper script to generate sample test images for the game.
This script creates placeholder images for testing without needing real images.
"""

from PIL import Image, ImageDraw, ImageFont
import os
import random

def create_test_images(num_images=10, output_dir="assets"):
    """
    Generate test images with labels.
    
    Args:
        num_images: Number of test images to generate
        output_dir: Output directory for images
    """
    
    # Create assets directory if it doesn't exist
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    print(f"Generating {num_images} test images...")
    
    for i in range(1, num_images + 1):
        # Randomly choose if the image is "Real" or "Bot"
        is_real = random.choice([True, False])
        label = "Real" if is_real else "Bot"
        
        # Create image
        width, height = 800, 600
        background = tuple(random.randint(100, 200) for _ in range(3)) if is_real else tuple(random.randint(50, 150) for _ in range(3))
        
        img = Image.new('RGB', (width, height), color=background)
        draw = ImageDraw.Draw(img)
        
        # Try to use a better font, fallback to default
        try:
            font = ImageFont.truetype("arial.ttf", 40)
            small_font = ImageFont.truetype("arial.ttf", 30)
        except:
            font = ImageFont.load_default()
            small_font = ImageFont.load_default()
        
        # Draw some geometric shapes for visual interest
        if is_real:
            # Real images have organic shapes
            for _ in range(random.randint(3, 8)):
                x1 = random.randint(0, width)
                y1 = random.randint(0, height)
                x2 = x1 + random.randint(50, 200)
                y2 = y1 + random.randint(50, 200)
                color = tuple(random.randint(50, 255) for _ in range(3))
                draw.ellipse([x1, y1, x2, y2], fill=color, outline=color)
        else:
            # Bot images have geometric patterns
            for row in range(0, height, 100):
                for col in range(0, width, 100):
                    color = tuple(random.randint(150, 255) for _ in range(3))
                    draw.rectangle([col, row, col + 80, row + 80], fill=color, outline=(255, 255, 255))
        
        # Add label text
        text_bbox = draw.textbbox((0, 0), label, font=font)
        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]
        
        x = (width - text_width) // 2
        y = (height - text_height) // 2
        
        # Draw shadow for readability
        draw.text((x + 2, y + 2), label, fill=(50, 50, 50), font=font)
        # Draw text
        draw.text((x, y), label, fill=(255, 255, 255), font=font)
        
        # Add image number
        num_text = f"Image #{i}"
        draw.text((10, 10), num_text, fill=(255, 255, 255), font=small_font)
        
        # Save image
        filename = os.path.join(output_dir, f"image{i}.jpg")
        img.save(filename, quality=85)
        print(f"✓ Created {filename} ({label})")
    
    print(f"\nGenerated {num_images} test images in the '{output_dir}' folder!")
    print("You can now run: python main.py")

if __name__ == "__main__":
    create_test_images(20)
