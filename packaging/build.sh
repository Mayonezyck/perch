#!/bin/sh
# Run from a clean checkout on Ubuntu 24.04.
set -eu
cd "$(dirname "$0")"
case "${1:-linux}" in
    linux|all) ;;
    *) echo "Usage  sh packaging/build.sh [linux|all]" >&2; exit 2 ;;
esac
/usr/bin/python3 -B linux.py
if [ "${1:-linux}" = all ]; then
    /usr/bin/python3 -B deps.py
    mkdir -p win/etc/fonts win/share/fonts
    cp fonts.conf win/etc/fonts/
    cp /usr/share/fonts/truetype/noto/NotoSans-Regular.ttf /usr/share/fonts/truetype/noto/NotoSans-Bold.ttf win/share/fonts/
    cp /usr/share/doc/fonts-noto-core/copyright win/share/fonts/COPYRIGHT.txt
    /usr/bin/python3 -B wizard_art.py
    /usr/bin/python3 -B finalstage.py
    makensis -V2 package.nsi
fi
cd ../dist
if [ "${1:-linux}" = all ]; then
    sha256sum Perch-Windows.exe Perch-Linux.sh > SHA256SUMS.txt
else
    sha256sum Perch-Linux.sh > SHA256SUMS.txt
fi
