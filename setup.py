"""
setup.py
Quick setup script for Bot or Not game.
Run this script once to generate test images and verify your setup.
"""

import subprocess
import sys
import os

def check_python_version():
    """Check if Python version is 3.10 or higher."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print(f"❌ Python 3.10+ required, but you have Python {version.major}.{version.minor}")
        return False
    print(f"✓ Python version: {version.major}.{version.minor}.{version.micro}")
    return True

def install_dependencies():
    """Install required dependencies."""
    print("\nInstalling dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        return False

def generate_test_images():
    """Generate test images if assets don't exist."""
    print("\nGenerating test images...")
    try:
        import generate_test_images
        generate_test_images.create_test_images(10)
        return True
    except Exception as e:
        print(f"⚠ Could not generate test images: {e}")
        print("You can manually add images to the 'assets' folder instead.")
        return True

def verify_structure():
    """Verify project structure."""
    print("\nVerifying project structure...")
    required_files = ["main.py", "database.json", "requirements.txt", "README.md"]
    missing = []
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✓ {file}")
        else:
            print(f"❌ {file}")
            missing.append(file)
    
    if not os.path.exists("assets"):
        os.makedirs("assets")
        print("✓ assets/ (created)")
    else:
        print("✓ assets/")
    
    return len(missing) == 0

def main():
    """Run setup."""
    print("=" * 50)
    print("Bot or Not - Setup")
    print("=" * 50)
    
    checks = [
        ("Checking Python version", check_python_version),
        ("Installing dependencies", install_dependencies),
        ("Verifying project structure", verify_structure),
        ("Generating test images", generate_test_images),
    ]
    
    for step_name, step_func in checks:
        print(f"\n{step_name}...")
        try:
            if not step_func():
                print(f"⚠ {step_name} had issues")
        except Exception as e:
            print(f"⚠ {step_name} failed: {e}")
    
    print("\n" + "=" * 50)
    print("Setup complete! 🎮")
    print("=" * 50)
    print("\nTo start the game, run:")
    print("  python main.py")
    print("\nMake sure you have images in the 'assets' folder.")
    print("If you don't have images, run:")
    print("  python generate_test_images.py")

if __name__ == "__main__":
    main()
