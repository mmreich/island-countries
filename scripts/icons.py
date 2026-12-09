"""Draw the home-screen icons: a sand-coloured island on deep sea, as in the quiz.

    python3 scripts/icons.py
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SEA, SAND = (13, 48, 68), (233, 220, 184)  # --sea and --shape, dark theme
ISLAND = "sri-lanka"

shape = Image.open(ROOT / "img" / f"{ISLAND}.png").convert("RGBA").getchannel("A")
shape = shape.crop(shape.getbbox())

for size, name in [(512, "icon-512.png"), (192, "icon-192.png"), (180, "apple-touch-icon.png")]:
    icon = Image.new("RGB", (size, size), SEA)
    # Keep the island inside the central 60%, which survives iOS and Android masks.
    scale = 0.6 * size / max(shape.size)
    mask = shape.resize((round(shape.width * scale), round(shape.height * scale)), Image.LANCZOS)
    icon.paste(SAND, ((size - mask.width) // 2, (size - mask.height) // 2), mask)
    icon.save(ROOT / "icons" / name, optimize=True)
    print(name)
