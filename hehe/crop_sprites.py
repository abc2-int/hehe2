from PIL import Image
import os

SRC = 'sprites.jpg'
OUT_DIR = 'textures'
NAMES = [
    ('seytan', 'devil'),
    ('karanlik', 'darkness'),
    ('dehset', 'terror'),
    ('kara_golge', 'black_shadow')
]

if not os.path.exists(SRC):
    print(f"Source file '{SRC}' not found in current folder.")
    raise SystemExit(1)

if not os.path.exists(OUT_DIR):
    os.makedirs(OUT_DIR)

img = Image.open(SRC).convert('RGBA')
w, h = img.size
row_h = h // 4
left_w = w // 2

for i, (tur, name) in enumerate(NAMES):
    out_path = os.path.join(OUT_DIR, f"{tur}.png")
    if os.path.exists(out_path):
        print(f"{out_path} already exists, skipping.")
        continue
    top = i * row_h
    bottom = (i + 1) * row_h
    box = (0, top, left_w, bottom)
    cropped = img.crop(box)
    # Optionally resize to 96x96 for in-game icon use
    resized = cropped.resize((128, 128), Image.LANCZOS)
    resized.save(out_path)
    print(f"Saved {out_path}")

print('Done cropping sprites. Textures are in the textures/ folder.')
