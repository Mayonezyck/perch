from pathlib import Path
import shutil, subprocess, zipfile, re, os

here = Path(__file__).resolve().parent
src = here.parent
out = src / "dist"
out.mkdir(exist_ok=True)
pkg = here / "build"
portable = here / "portable" / "Perch"
usr = pkg / "usr"
app = usr / "share/perch-widget"
docs = usr / "share/doc/perch-widget"
for directory in (pkg, portable):
    if directory.exists():
        raise SystemExit(f"Found existing build output in {directory}. Build in a clean checkout.")
for d in (
    app,
    docs,
    usr / "bin",
    usr / "share/applications",
    usr / "share/icons/hicolor/96x96/apps",
    pkg / "DEBIAN",
    portable / "app",
):
    d.mkdir(parents=True, exist_ok=True)


def write(p, s, mode=0o644):
    p.write_text(s, encoding="utf8")
    p.chmod(mode)


def put(p, q):
    shutil.copyfile(p, q)
    q.chmod(0o644)


files = [
    "art.py",
    "atmosphere.py",
    "birds.py",
    "client.py",
    "common.py",
    "habitats.py",
    "hitarea.py",
    "location.py",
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
]
for name in files:
    put(src / name, app / name)
write(
    app / "launch.py",
    '''"""Run Perch normally, or open an isolated, disposable guest profile."""
import os
import sys
from tempfile import TemporaryDirectory
from contextlib import nullcontext

def run():
    guest = "--guest" in sys.argv[1:]
    if guest:
        sys.argv.remove("--guest")
        if len(sys.argv) != 1:
            raise SystemExit("Guest mode runs with the built-in local server.")
    with TemporaryDirectory(prefix="perch-guest-") if guest else nullcontext() as folder:
        if guest:
            os.environ["PERCH_DATA"]=folder
        try:
            import perch
        except (ImportError, OSError, ValueError) as exc:
            import subprocess
            import shutil
            message=("Perch needs Python 3.10 or later, GTK 3, PyGObject and Pillow 9.1 or later. "
                     "See the included instructions for Ubuntu.\\n\\n"+str(exc))
            if shutil.which("zenity"):
                subprocess.run(["zenity","--error","--title=Perch","--no-markup","--text",message])
            raise SystemExit(message)
        perch.main()

if __name__=="__main__":
    run()
''',
)
launcher = """#!/bin/sh
set -eu
base=$(CDPATH= cd -P -- "$(dirname -- "$0")" && pwd)
exec /usr/bin/python3 -E -s -B "$base/APPDIR/launch.py" "$@"
"""
write(usr / "bin/perch-widget", launcher.replace("APPDIR", "../share/perch-widget"), 0o755)
write(
    usr / "share/applications/perch-widget.desktop",
    """[Desktop Entry]
Type=Application
Name=Perch
Comment=Watch birds in a small floating desktop habitat
Exec=/usr/bin/perch-widget
Icon=perch-widget
Categories=Game;Simulation;
Terminal=false
StartupNotify=false
Actions=Guest;

[Desktop Action Guest]
Name=Play as guest
Exec=/usr/bin/perch-widget --guest
""",
)
put(src / "icon.png", usr / "share/icons/hicolor/96x96/apps/perch-widget.png")
subprocess.run(["desktop-file-validate", str(usr / "share/applications/perch-widget.desktop")], check=True)
write(portable / "Play.sh", launcher.replace("APPDIR", "app"), 0o755)
shutil.copytree(app, portable / "app", dirs_exist_ok=True)
intro = """PERCH   /   A desktop birdwatching game

For a quick first visit, select Practice offline. A bird arrives in a
simulated Rochester morning. Click the bird to log it. Drag the scene to
move it. Right-click the artwork to open Watch. The gear menu has Quit.

For live play, choose a city or grant location access. If a desktop cannot
find your location, select a city manually. Perch checks nearby reports,
habitats and weather. Nights may be quiet. Try Woodland for owls.

The game starts a local server on this computer automatically. Nobody
else needs to be online. Live play sends a city center or approximate
map cell to OpenStreetMap, iNaturalist and Open-Meteo. Practice offline
makes no external requests. Your life list is stored in your own Linux
account. People using the same account normally share that list.

Guest mode uses an empty temporary profile. Choose Quit from the gear
menu when finished. A normal exit clears that guest session. Live guest
play uses the same location and internet options as regular play.

Tested on the Ubuntu 24.04 desktop with X11. Window placement and
always-on-top behavior may vary on Wayland. See Guide.md for full
instructions, data credits and details of local storage.
"""
write(
    portable / "START HERE.txt",
    """PERCH   /   Linux playtest

Extract the entire ZIP. In the extracted Perch folder, open a terminal
and run

    sh Play.sh

To let a guest try Perch without opening your own journal, run

    sh Play.sh --guest

Use a Linux desktop with system Python 3.10+, Pillow 9.1+, GTK 3 and
PyGObject. If those components are missing on Ubuntu 24.04, install the
Perch .deb package instead, or install these dependencies

    sudo apt install python3 python3-gi python3-pil gir1.2-gtk-3.0 gir1.2-pango-1.0 tzdata ca-certificates

"""
    + intro,
)
write(
    docs / "README",
    """Open Perch in Applications or run perch-widget from a terminal.
For an isolated guest session, run perch-widget --guest.

"""
    + intro,
)
guide = (src / "GUIDE.md").read_text().split("## Local API and tests")[0]
guide = re.sub(r"^!\[.*?\]\(.*?\)\n\n", "", guide, flags=re.M)
for d in [portable, docs]:
    write(d / "Guide.md", guide)
    put(src / "coverage.md", d / "coverage.md")
write(docs / "copyright", guide[guide.index("## Where you can watch") :])
for d in [pkg, *pkg.rglob("*")]:
    if d.is_dir():
        d.chmod(0o755)
size = sum((f.stat().st_size + 1023) // 1024 for f in usr.rglob("*") if f.is_file())
write(
    pkg / "DEBIAN/control",
    f"""Package: perch-widget
Version: 0.2.0-1
Section: games
Priority: optional
Architecture: all
Maintainer: Perch <perch@localhost.invalid>
Installed-Size: {size}
Depends: python3 (>= 3.10), python3-gi, python3-pil (>= 9.1), gir1.2-gtk-3.0, gir1.2-pango-1.0, libcairo2, tzdata, ca-certificates
Recommends: xdg-desktop-portal
Description: Floating desktop birdwatching game
 Watch a local habitat, try different feeder foods, and keep a personal
 life list. Select a city for live weather and seasonal bird records or
 use offline practice. The encounter server runs locally.
""",
)
subprocess.run(
    ["dpkg-deb", "--root-owner-group", "--build", str(pkg), str(out / "Perch-Ubuntu.deb")], check=True
)
with zipfile.ZipFile(out / "Perch-Linux.zip", "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for f in sorted(portable.rglob("*")):
        if f.is_file():
            z.write(f, f.relative_to(portable.parent))
for tree in (portable, pkg):
    for f in tree.rglob("*"):
        if f.is_file():
            assert f.name not in ("perch.json", "running", "show")
            assert b"/home/" not in f.read_bytes()
print("No personal paths or save files. Runtime files:", len(files) + 1)
