"""
download_images.py
Downloads real photos and AI-generated images for the Bot or Not game,
then updates database.json with the correct labels.
"""

import os
import json
import urllib.request
import urllib.error

ASSETS_DIR = "assets"
DATABASE_PATH = "database.json"

# (url, label, difficulty)
# Order is fixed — filenames are stable (image1.jpg = entry 1, etc.)
SOURCES = [
    # ── Real PORTRAITS (women) — randomuser.me ──────────────────────────────
    ("https://randomuser.me/api/portraits/women/12.jpg", "Real", "Hard"),
    ("https://randomuser.me/api/portraits/women/57.jpg", "Real", "Medium"),
    ("https://randomuser.me/api/portraits/women/91.jpg", "Real", "Easy"),
    ("https://randomuser.me/api/portraits/women/44.jpg", "Real", "Medium"),
    ("https://randomuser.me/api/portraits/women/66.jpg", "Real", "Hard"),
    ("https://randomuser.me/api/portraits/women/1.jpg",  "Real", "Easy"),
    ("https://randomuser.me/api/portraits/women/5.jpg",  "Real", "Medium"),
    ("https://randomuser.me/api/portraits/women/8.jpg",  "Real", "Hard"),
    ("https://randomuser.me/api/portraits/women/15.jpg", "Real", "Easy"),
    ("https://randomuser.me/api/portraits/women/22.jpg", "Real", "Medium"),
    ("https://randomuser.me/api/portraits/women/28.jpg", "Real", "Hard"),
    ("https://randomuser.me/api/portraits/women/35.jpg", "Real", "Easy"),
    ("https://randomuser.me/api/portraits/women/40.jpg", "Real", "Medium"),
    ("https://randomuser.me/api/portraits/women/48.jpg", "Real", "Hard"),
    ("https://randomuser.me/api/portraits/women/53.jpg", "Real", "Easy"),
    ("https://randomuser.me/api/portraits/women/60.jpg", "Real", "Medium"),
    ("https://randomuser.me/api/portraits/women/67.jpg", "Real", "Hard"),
    ("https://randomuser.me/api/portraits/women/74.jpg", "Real", "Easy"),
    ("https://randomuser.me/api/portraits/women/80.jpg", "Real", "Medium"),
    ("https://randomuser.me/api/portraits/women/85.jpg", "Real", "Hard"),
    ("https://randomuser.me/api/portraits/women/95.jpg", "Real", "Easy"),
    ("https://randomuser.me/api/portraits/women/4.jpg",  "Real", "Medium"),
    ("https://randomuser.me/api/portraits/women/10.jpg", "Real", "Hard"),
    ("https://randomuser.me/api/portraits/women/18.jpg", "Real", "Easy"),
    ("https://randomuser.me/api/portraits/women/25.jpg", "Real", "Medium"),

    # ── Real PORTRAITS (men) — randomuser.me ────────────────────────────────
    ("https://randomuser.me/api/portraits/men/33.jpg",  "Real", "Hard"),
    ("https://randomuser.me/api/portraits/men/72.jpg",  "Real", "Medium"),
    ("https://randomuser.me/api/portraits/men/14.jpg",  "Real", "Hard"),
    ("https://randomuser.me/api/portraits/men/88.jpg",  "Real", "Easy"),
    ("https://randomuser.me/api/portraits/men/21.jpg",  "Real", "Easy"),
    ("https://randomuser.me/api/portraits/men/2.jpg",   "Real", "Medium"),
    ("https://randomuser.me/api/portraits/men/7.jpg",   "Real", "Hard"),
    ("https://randomuser.me/api/portraits/men/11.jpg",  "Real", "Easy"),
    ("https://randomuser.me/api/portraits/men/17.jpg",  "Real", "Medium"),
    ("https://randomuser.me/api/portraits/men/26.jpg",  "Real", "Hard"),
    ("https://randomuser.me/api/portraits/men/31.jpg",  "Real", "Easy"),
    ("https://randomuser.me/api/portraits/men/38.jpg",  "Real", "Medium"),
    ("https://randomuser.me/api/portraits/men/45.jpg",  "Real", "Hard"),
    ("https://randomuser.me/api/portraits/men/52.jpg",  "Real", "Easy"),
    ("https://randomuser.me/api/portraits/men/58.jpg",  "Real", "Medium"),
    ("https://randomuser.me/api/portraits/men/64.jpg",  "Real", "Hard"),
    ("https://randomuser.me/api/portraits/men/70.jpg",  "Real", "Easy"),
    ("https://randomuser.me/api/portraits/men/76.jpg",  "Real", "Medium"),
    ("https://randomuser.me/api/portraits/men/82.jpg",  "Real", "Hard"),
    ("https://randomuser.me/api/portraits/men/90.jpg",  "Real", "Easy"),
    ("https://randomuser.me/api/portraits/men/96.jpg",  "Real", "Medium"),
    ("https://randomuser.me/api/portraits/men/6.jpg",   "Real", "Hard"),
    ("https://randomuser.me/api/portraits/men/13.jpg",  "Real", "Easy"),
    ("https://randomuser.me/api/portraits/men/19.jpg",  "Real", "Medium"),
    ("https://randomuser.me/api/portraits/men/29.jpg",  "Real", "Hard"),
    ("https://randomuser.me/api/portraits/men/43.jpg",  "Real", "Easy"),

    # ── Real LANDSCAPES / scenes — Lorem Picsum ──────────────────────────────
    ("https://picsum.photos/seed/forest7/800/600",      "Real", "Easy"),
    ("https://picsum.photos/seed/mountain3/800/600",    "Real", "Medium"),
    ("https://picsum.photos/seed/beach99/800/600",      "Real", "Easy"),
    ("https://picsum.photos/seed/canyon6/800/600",      "Real", "Hard"),
    ("https://picsum.photos/seed/city42/800/600",       "Real", "Medium"),
    ("https://picsum.photos/seed/river55/800/600",      "Real", "Easy"),
    ("https://picsum.photos/seed/desert8/800/600",      "Real", "Hard"),
    ("https://picsum.photos/seed/lake21/800/600",       "Real", "Medium"),
    ("https://picsum.photos/seed/village4/800/600",     "Real", "Easy"),
    ("https://picsum.photos/seed/harbor77/800/600",     "Real", "Medium"),
    ("https://picsum.photos/seed/sunset12/800/600",     "Real", "Easy"),
    ("https://picsum.photos/seed/winter34/800/600",     "Real", "Hard"),
    ("https://picsum.photos/seed/autumn56/800/600",     "Real", "Medium"),
    ("https://picsum.photos/seed/meadow78/800/600",     "Real", "Easy"),
    ("https://picsum.photos/seed/coast90/800/600",      "Real", "Medium"),
    ("https://picsum.photos/seed/jungle23/800/600",     "Real", "Hard"),
    ("https://picsum.photos/seed/valley45/800/600",     "Real", "Easy"),
    ("https://picsum.photos/seed/waterfall67/800/600",  "Real", "Medium"),
    ("https://picsum.photos/seed/glacier89/800/600",    "Real", "Hard"),
    ("https://picsum.photos/seed/prairie11/800/600",    "Real", "Easy"),

    # -- AI-generated LANDSCAPES -- pollinations.ai (free AI image API) ------
    ("https://image.pollinations.ai/prompt/epic%20mountain%20landscape%20at%20sunset?width=800&height=600&nologo=true&seed=1",  "Bot", "Hard"),
    ("https://image.pollinations.ai/prompt/dense%20fantasy%20forest%20with%20glowing%20trees?width=800&height=600&nologo=true&seed=2",  "Bot", "Hard"),
    ("https://image.pollinations.ai/prompt/futuristic%20city%20skyline%20at%20night?width=800&height=600&nologo=true&seed=3",           "Bot", "Medium"),
    ("https://image.pollinations.ai/prompt/serene%20lake%20surrounded%20by%20autumn%20trees?width=800&height=600&nologo=true&seed=4",   "Bot", "Medium"),
    ("https://image.pollinations.ai/prompt/volcanic%20island%20with%20lava%20flowing%20into%20ocean?width=800&height=600&nologo=true&seed=5", "Bot", "Hard"),
    ("https://image.pollinations.ai/prompt/snowy%20alpine%20village%20in%20winter?width=800&height=600&nologo=true&seed=6",              "Bot", "Easy"),
    ("https://image.pollinations.ai/prompt/desert%20canyon%20at%20golden%20hour?width=800&height=600&nologo=true&seed=7",               "Bot", "Medium"),
    ("https://image.pollinations.ai/prompt/tropical%20beach%20with%20crystal%20clear%20water?width=800&height=600&nologo=true&seed=8",   "Bot", "Easy"),
    ("https://image.pollinations.ai/prompt/misty%20waterfall%20in%20jungle?width=800&height=600&nologo=true&seed=9",                    "Bot", "Hard"),
    ("https://image.pollinations.ai/prompt/rolling%20green%20hills%20countryside?width=800&height=600&nologo=true&seed=10",             "Bot", "Easy"),
    ("https://image.pollinations.ai/prompt/northern%20lights%20over%20frozen%20tundra?width=800&height=600&nologo=true&seed=11",         "Bot", "Hard"),
    ("https://image.pollinations.ai/prompt/ancient%20ruins%20in%20a%20rainforest?width=800&height=600&nologo=true&seed=12",             "Bot", "Medium"),
    ("https://image.pollinations.ai/prompt/dramatic%20storm%20clouds%20over%20ocean?width=800&height=600&nologo=true&seed=13",           "Bot", "Medium"),
    ("https://image.pollinations.ai/prompt/floating%20islands%20in%20the%20sky?width=800&height=600&nologo=true&seed=14",               "Bot", "Hard"),
    ("https://image.pollinations.ai/prompt/cherry%20blossom%20park%20in%20spring?width=800&height=600&nologo=true&seed=15",             "Bot", "Easy"),

    # -- AI-generated FACES -- thispersondoesnotexist.com --------------------
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Medium"),
    ("https://thispersondoesnotexist.com/", "Bot", "Medium"),
    ("https://thispersondoesnotexist.com/", "Bot", "Easy"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Medium"),
    ("https://thispersondoesnotexist.com/", "Bot", "Easy"),
    ("https://thispersondoesnotexist.com/", "Bot", "Easy"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Medium"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Easy"),
    ("https://thispersondoesnotexist.com/", "Bot", "Medium"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Easy"),
    ("https://thispersondoesnotexist.com/", "Bot", "Medium"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Easy"),
    ("https://thispersondoesnotexist.com/", "Bot", "Medium"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Easy"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Medium"),
    ("https://thispersondoesnotexist.com/", "Bot", "Easy"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Medium"),
    ("https://thispersondoesnotexist.com/", "Bot", "Easy"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Medium"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Easy"),
    ("https://thispersondoesnotexist.com/", "Bot", "Medium"),
    ("https://thispersondoesnotexist.com/", "Bot", "Easy"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Medium"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Easy"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Medium"),
    ("https://thispersondoesnotexist.com/", "Bot", "Easy"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Medium"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Easy"),
    ("https://thispersondoesnotexist.com/", "Bot", "Medium"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Easy"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Medium"),
    ("https://thispersondoesnotexist.com/", "Bot", "Easy"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Medium"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Easy"),
    ("https://thispersondoesnotexist.com/", "Bot", "Medium"),
    ("https://thispersondoesnotexist.com/", "Bot", "Easy"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
    ("https://thispersondoesnotexist.com/", "Bot", "Hard"),
]

def download_image(url, dest_path, retries=3):
    """Download an image from url to dest_path with a browser-like User-Agent."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/122.0.0.0 Safari/537.36"
        )
    }
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as response:
                data = response.read()
            with open(dest_path, "wb") as f:
                f.write(data)
            return True
        except (urllib.error.URLError, OSError) as e:
            print(f"  Attempt {attempt} failed: {e}")
    return False


def main():
    os.makedirs(ASSETS_DIR, exist_ok=True)

    # Clear old images so filenames stay correctly mapped to their SOURCES entry
    old_files = [f for f in os.listdir(ASSETS_DIR) if f.lower().endswith((".jpg", ".png"))]
    if old_files:
        print(f"Clearing {len(old_files)} old image(s) from {ASSETS_DIR}/...")
        for f in old_files:
            os.remove(os.path.join(ASSETS_DIR, f))

    # No shuffle — filenames are stable: image1.jpg = SOURCES[0], etc.
    metadata = []
    total = len(SOURCES)
    for i, (url, label, difficulty) in enumerate(SOURCES, start=1):
        filename = f"image{i}.jpg"
        dest = os.path.join(ASSETS_DIR, filename)

        print(f"[{i}/{total}] Downloading {label} image from {url[:55]}...")
        success = download_image(url, dest)
        if success:
            print(f"        Saved -> {dest}")
            metadata.append({
                "file_path": f"assets/{filename}",
                "label": label,
                "difficulty": difficulty
            })
            # Save incrementally so progress isn't lost on crash
            with open(DATABASE_PATH, "w") as f:
                json.dump(metadata, f, indent=2)
        else:
            print(f"        FAILED - skipping {dest}")

    print(f"\nDone! {len(metadata)} images ready.")
    print(f"database.json updated with {sum(1 for m in metadata if m['label']=='Real')} Real "
          f"and {sum(1 for m in metadata if m['label']=='Bot')} Bot images.")


if __name__ == "__main__":
    main()
