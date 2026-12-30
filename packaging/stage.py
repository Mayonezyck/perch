from pathlib import Path
from PIL import Image
import shutil

from runtime import ROOT, copy_game

target = Path("win/game")
copy_game(target, "win_location")
css = target / "assets/style.css"
css.write_text(css.read_text().replace("Ubuntu Sans", "Noto Sans").replace("Noto Sans", "Arial"))
shutil.copyfile("windows_entry.py", target / "launch.py")
Image.open(ROOT / "assets/icon.png").convert("RGBA").resize((256, 256), Image.Resampling.NEAREST).save(
    "win/Perch.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
)
