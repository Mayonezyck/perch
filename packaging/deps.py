from pathlib import Path
import urllib.request as u, hashlib, zipfile, json, io

cache = Path("downloads")
cache.mkdir(exist_ok=True)


def get(url, sha):
    p = cache / url.split("/")[-1]
    if not p.exists():
        p.write_bytes(u.urlopen(url, timeout=38).read())
    data = p.read_bytes()
    if hashlib.sha256(data).hexdigest() != sha.lower():
        raise ValueError("digest mismatch " + p.name)
    print(p.name, sha, flush=True)
    return zipfile.ZipFile(io.BytesIO(data))


def wheel(name, sha):
    package, version = name.split("-")[:2]
    metadata = json.load(u.urlopen(f"https://pypi.org/pypi/{package}/{version}/json", timeout=30))
    item = next(a for a in metadata["urls"] if a["filename"] == name)
    return get(item["url"], sha)


if Path("win").exists():
    raise SystemExit("Build in a clean checkout. The win folder already exists.")
gtk = get(
    "https://github.com/wingtk/gvsbuild/releases/download/2026.12.0/GTK3_Gvsbuild_2026.12.0_x64.zip",
    "1539a6210b9b07790087c8075683d4d8d6911cfdee062663e8602e5e2d8f8e36",
)
base = Path("win")
py = base / "bin"
get(
    "https://www.python.org/ftp/python/3.15.3/python-3.15.3-embed-amd64.zip",
    "7a81e95e5d28752c0a22b3eb6511738ce22749c78d58785bcd41678477b1be50",
).extractall(py)
(py / "python315._pth").write_text("python315.zip\n.\n../game\n")
wheels = {
    "pillow-13.0.0-cp315-cp315-win_amd64.whl": "d4737f50d23ddd11d6685faacbb9252887dde0bc7997127757247983d74399d6",
    "tzdata-2026.6-py2.py3-none-any.whl": "0a10eec6e13ef16b627fabed9a5f2ba61a62b1c67f327305f4e7e412a70b4aec",
    "winrt_runtime-4.2.1-cp315-cp315-win_amd64.whl": "8f85ca1f370477581c0084239d8a0d62c3ce36015a05a40c0c125846141f0124",
    "winrt_windows_foundation-4!10.0.28000.3231-py3-none-any.whl": "6ea26d3eba0a2ca7652f7aabb86d4d6887506a5ea2daad9c5784ee0359d4097d",
    "winrt_windows_foundation_collections-4!10.0.28000.3231-py3-none-any.whl": "a4bf6ec4f714c7feb00edb2bb3bd04231828eb81ae7a21ae50c19e3ad703f5a7",
    "winrt_windows_devices_geolocation-4!10.0.28000.3231-py3-none-any.whl": "ce23d4333045beb5f604ac2ba78cb8013cf4ab72dd9ef160b83063d665bbfd55",
    "typing_extensions-4.16.0-py3-none-any.whl": "481caa481374e813c1b176ada14e97f1f67a4539ce9cfeb3f350d78d6370c2e8",
}
for name, sha in wheels.items():
    wheel(name, sha).extractall(py)
z = gtk
for n in z.namelist():
    if n.startswith("wheels/") and n.endswith(".whl"):
        zipfile.ZipFile(io.BytesIO(z.read(n))).extractall(py)
    if n.startswith(
        (
            "lib/girepository-1.0/",
            "share/glib-2.0/schemas/",
            "share/doc/",
            "share/icons/Adwaita/",
            "lib/gdk-pixbuf-2.0/",
        )
    ) and not n.endswith((".pdb", ".exe", ".lib")):
        z.extract(n, base)
    if n.startswith("bin/") and (n.endswith(".dll") or n.endswith("gdk-pixbuf-query-loaders.exe")):
        if not Path("win", n).exists() and not any(
            x in n
            for x in (
                "gtk-4",
                "mm-vc",
                "sourceview",
                "sigc",
                "-tests",
                "asprintf",
                "libssl",
                "libcrypto",
                "gettext",
                "pkgconf",
                "textstyle",
                "libomp",
                "gailutil",
                "graphene",
            )
        ):
            z.extract(n, base)
print("Complete")
