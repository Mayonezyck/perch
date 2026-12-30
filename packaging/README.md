# Building Perch

Use a clean checkout on Ubuntu 24.04 x86-64. Start in the repository root with the game dependencies from the main README.

For Linux, install the packaging tools and run the build script.

```sh
sudo apt install dpkg desktop-file-utils
sh packaging/build.sh linux
```

For both platforms, start in a fresh checkout and run the following instead.

```sh
sudo apt install dpkg desktop-file-utils nsis fonts-noto-core
sh packaging/build.sh all
```

The Windows build downloads the pinned Python runtime, wheels and GTK 3 bundle, verifies their SHA-256 hashes, then uses NSIS to create an unsigned x64 installer. Runtime notices and library licenses ship with the installer. Both builds use the same local game code and datasets.

The finished downloads and a checksum file are in `dist/`. Package timestamps can differ between builds. Use the checksums published alongside a release to verify the official downloads.

Both builds preserve the source layout. When adding a runtime module or resource, include it in [runtime.py](runtime.py). Each build copies only its own location provider.
