from pathlib import Path
from PIL import Image
import shutil

root = Path(__file__).resolve().parents[1]
src = root
target = Path("win/game")
target.mkdir(parents=True, exist_ok=True)
for name in [
    "art.py",
    "atmosphere.py",
    "birds.py",
    "client.py",
    "common.py",
    "habitats.py",
    "hitarea.py",
    "win_location.py",
    "perch.py",
    "places.py",
    "plumage.py",
    "regional_art.py",
    "scenes.py",
    "server.py",
    "weather.py",
    "style.css",
    "cities.tsv.gz",
    "icon.png",
    "land.bits.gz",
    "regional.txt",
    "rochester-map.json",
    "rochester.json",
]:
    shutil.copyfile(src / name, target / name)
css = target / "style.css"
css.write_text(css.read_text().replace("Ubuntu Sans", "Noto Sans").replace("Noto Sans", "Arial"))
shutil.copyfile("windows_entry.py", target / "launch.py")
Image.open(src / "icon.png").convert("RGBA").resize((256, 256), Image.Resampling.NEAREST).save(
    "win/Perch.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
)
