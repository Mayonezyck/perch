from pathlib import Path
import base64, hashlib, subprocess, sys, zipfile

from runtime import FILES

here = Path(__file__).resolve().parent
out = here.parent / "dist"
subprocess.run([sys.executable, "-B", str(here / "build_linux.py")], check=True)
payload = (out / "Perch-Linux.zip").read_bytes()
with zipfile.ZipFile(out / "Perch-Linux.zip") as z:
    assert not z.testzip()
    expected = {f"Perch/app/{name}" for name in FILES}
    expected.update({"Perch/app/src/services/location.py", "Perch/app/launch.py"})
    docs = ("START HERE.txt", "Guide.md", "PLAYTEST.md", "coverage.md")
    expected.update(f"Perch/{name}" for name in ("Play.sh", *docs))
    assert set(z.namelist()) == expected
launcher = """#!/bin/sh
# Perch 0.2.0  |  Linux desktop playtest. Run with sh Perch-Linux.sh
set -eu
case "${1:-}" in
  --version) echo 'Perch 0.2.0'; exit 0 ;;
  --help|-h)
    echo 'Usage  sh Perch-Linux.sh [--guest]'
    echo 'Start the floating widget. Guest mode keeps a temporary journal.'
    echo 'Use right-click to open Watch, then Settings to quit.'
    echo 'Linux requires GTK 3, PyGObject, Pillow 9.1+, and system Python 3.10+.'
    exit 0 ;;
esac
if ! /usr/bin/python3 -E -s -B -c 'import gi,sys,PIL,zoneinfo; assert sys.version_info>=(3,10); gi.require_version("Gtk","3.0"); from gi.repository import Gtk; from PIL.Image import Resampling' 2>/dev/null; then
  msg='Perch needs Python 3.10+, Pillow 9.1+, GTK 3, and PyGObject. On Ubuntu 24.04, run

sudo apt install python3 python3-gi python3-pil gir1.2-gtk-3.0 gir1.2-pango-1.0 tzdata ca-certificates'
  printf '%s\\n' "$msg" >&2
  if command -v zenity >/dev/null 2>&1; then zenity --error --no-markup --title=Perch --text="$msg" || true; fi
  exit 1
fi
# Use an isolated runtime directory, keeping save files independent of the download.
exec /usr/bin/python3 -E -s -B - "$0" "$@" <<'PERCH_RUN'
import base64,hashlib,io,sys,tempfile,subprocess,zipfile
from pathlib import Path
payload=base64.b64decode(Path(sys.argv[1]).read_bytes().split(b"\\nPERCH_ARCHIVE\\n",1)[-1])
if hashlib.sha256(payload).hexdigest()!="DIGEST":
    raise SystemExit("Incomplete Perch download. Download the file again.")
with tempfile.TemporaryDirectory(prefix="perch-") as work:
    with zipfile.ZipFile(io.BytesIO(payload)) as source:
        source.extractall(work)
    app=Path(work,"Perch","app","launch.py")
    raise SystemExit(subprocess.call([sys.executable,"-E","-s","-B",str(app),*sys.argv[2:]]))
PERCH_RUN
exit 1
PERCH_ARCHIVE
"""
path = out / "Perch-Linux.sh"
path.write_bytes(
    launcher.replace("DIGEST", hashlib.sha256(payload).hexdigest()).encode() + base64.encodebytes(payload)
)
path.chmod(0o755)
