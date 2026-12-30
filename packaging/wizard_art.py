from pathlib import Path
import sys, random, math

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PIL import Image, ImageDraw
from src.rendering import art

im = Image.new("RGB", (82, 157), "#f7edcf")
d = ImageDraw.Draw(im)
d.ellipse((19, 45, 68, 94), fill="#ffd382")
for x, y, w in [(6, 27, 19), (50, 36, 18), (0, 65, 13), (57, 58, 25), (66, 11, 16)]:
    d.rectangle((x, y, x + w, y + 1), fill="#fff9e7")
    d.rectangle((x + 4, y - 2, x + w - 4, y), fill="#fff9e7")
for x, y in [(19, 43), (27, 37), (67, 27)]:
    d.line([(x, y), (x + 1, y), (x + 3, y + 2), (x + 5, y), (x + 6, y)], "#5d7362")
rng = random.Random(23)
for y, col, phase in [
    (90, "#e4cf9e", 10),
    (98, "#b6bb8a", 0),
    (107, "#799a76", 30),
    (124, "#457a61", 45),
    (137, "#205b4c", 60),
]:
    for x in range(82):
        h = y + round(5 * math.sin((x + phase) / 17) + 2 * math.sin((x + phase) / 7))
        if y > 100 and x % 3 == 0:
            size = rng.randint(3, 12)
            d.line((x, h - size, x, h + 3), col)
            for n in range(size // 3):
                d.polygon(
                    (
                        (x, h - size + n * 2),
                        (x - 1 - n, h - size + n * 3 + 4),
                        (x + 1 + n, h - size + n * 3 + 4),
                    ),
                    col,
                )
        d.line((x, h, x, 157), col)
im = im.resize((164, 314), Image.Resampling.NEAREST)
bird = art.scene("Cardinalis cardinalis", zoom=2)
im.paste(bird, (-7, 74), bird)
im.save("wizard.bmp")
im.save("wizard.png")
