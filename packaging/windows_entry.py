"""Launch the private Windows distribution. No global runtime or PATH changes."""

import os, sys, ctypes
from pathlib import Path
from contextlib import nullcontext
from tempfile import TemporaryDirectory


def run():
    root = Path(sys.executable).parent.parent
    os.environ["PANGOCAIRO_BACKEND"] = "fc"
    os.environ["FONTCONFIG_FILE"] = str(root / "etc/fonts/fonts.conf")
    os.environ["GI_TYPELIB_PATH"] = str(root / "lib/girepository-1.0")
    os.environ["XDG_DATA_DIRS"] = str(root / "share")
    os.environ["GSETTINGS_SCHEMA_DIR"] = str(root / "share/glib-2.0/schemas")
    os.environ["GSETTINGS_BACKEND"] = "memory"
    os.environ["GTK_THEME"] = "Adwaita"
    os.environ["GDK_PIXBUF_MODULE_FILE"] = str(root / "lib/gdk-pixbuf-2.0/2.10.0/loaders.cache")
    os.environ.pop("GTK_MODULES", None)
    os.environ.pop("GTK_PATH", None)
    if "--guest" in sys.argv:
        sys.argv.remove("--guest")
        guest = TemporaryDirectory(prefix="perch-guest-")
    else:
        guest = nullcontext()
    with guest as folder:
        if folder:
            os.environ["PERCH_DATA"] = folder
        from src.ui import perch

        opts = perch.Gtk.Settings.get_default()
        if opts:
            opts.set_property("gtk-icon-theme-name", "Adwaita")
            opts.set_property("gtk-font-name", "Noto Sans 10")
        perch.main()


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        if sys.stderr is not None:
            raise
        ctypes.windll.user32.MessageBoxW(None, "Perch could not start.\n\n" + str(exc), "Perch", 16)
        sys.exit(1)
