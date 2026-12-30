from pathlib import Path
from subprocess import run
import re, sys

run([sys.executable, "-B", "stage.py"], check=True)
app = Path("win")
for name in [
    "turbojpeg.dll",
    "cairo-script-interpreter-2.dll",
    "harfbuzz-vector.dll",
    "harfbuzz-subset.dll",
    "python3t.dll",
    "harfbuzz-gpu.dll",
    "glibmm_generate_extra_defs-vc143-2.4-1.dll",
    "harfbuzz-raster.dll",
    "girepository-1.0-1.dll",
    "python.cat",
]:
    (app / "bin" / name).unlink(missing_ok=True)
s = Path("portable/Perch/Guide.md").read_text()
s = (
    "# Perch for Windows    /    Playtest 0.2.0\n\nOpen Perch from Start. Run it again to reopen the controls. To uninstall, quit from the gear menu, then remove Perch in Windows Settings under Apps. Removing the app leaves the journal in place.\n\n"
    + s[s.index("## First watch") :]
)
s = (
    s.replace(
        "[desktop location portal](https://flatpak.github.io/xdg-desktop-portal/docs/doc-org.freedesktop.portal.Location.html)",
        "[Windows location service](https://support.microsoft.com/windows/923d79f5-b0f8-6db0-370e-3adc6aa2a296)",
    )
    .replace(
        "under `$XDG_DATA_HOME/perch-widget`, normally `~/.local/share/perch-widget`",
        "in `%LOCALAPPDATA%\\Perch`",
    )
    .replace("Your desktop may", "Windows may")
)
s += """

## Components

This Windows build includes Python from python.org, the GTK 3 runtime and PyGObject from gvsbuild 2026.12.0, Pillow, PyWinRT, tzdata, typing_extensions and Noto Sans. The bundled libraries are separate and replaceable. Find the Python license in bin/LICENSE.txt, wheel notices in bin/*dist-info, library notices in share/doc and font terms in share/fonts.

- [GTK build and corresponding sources](https://github.com/wingtk/gvsbuild/tree/2026.12.0)
- [GTK distribution](https://github.com/wingtk/gvsbuild/releases/tag/2026.12.0)
- [Python](https://www.python.org/downloads/release/python-3153/)
- [PyWinRT](https://github.com/pywinrt/pywinrt)
- [Pillow](https://github.com/python-pillow/Pillow)
- [Noto fonts](https://github.com/notofonts)
"""
(app / "Guide.md").write_text(s, encoding="utf8")
(app / "coverage.md").write_bytes(Path("../docs/coverage.md").read_bytes())
lines = []
for f in sorted(app.rglob("*"), key=lambda p: len(p.parts), reverse=True):
    if (
        f.is_symlink()
        or f.name in ("perch.json", "running", "show", "__pycache__")
        or f.suffix in (".pyc", ".pdb")
    ):
        raise ValueError(f)
    name = str(f.relative_to(app)).replace("/", "\\")
    lines.append(("RMDir" if f.is_dir() else "Delete") + ' "$INSTDIR\\' + name + '"')
Path("remove.nsh").write_text("\n".join(lines) + "\n", encoding="utf8")
