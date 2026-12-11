#!/bin/sh
# Fetch DejaVu Sans 2.37 (Bitstream Vera licence + public-domain DejaVu changes; free redistribution).
# Usage: sh gen/fetch_fonts.sh DEST_DIR   (needs network once; the result is stored in samples/)
set -e
T=$(mktemp -d)
curl -sSL -A "asset-fetch/1.0 (contact: ops@example.org)" -o "$T/dejavu.zip" \
  https://github.com/dejavu-fonts/dejavu-fonts/releases/download/version_2_37/dejavu-fonts-ttf-2.37.zip
echo "7576310b219e04159d35ff61dd4a4ec4cdba4f35c00e002a136f00e96a908b0a  $T/dejavu.zip" | sha256sum -c -
(cd "$T" && unzip -q dejavu.zip)
mkdir -p "$1"
cp "$T"/dejavu-fonts-ttf-2.37/ttf/DejaVuSans.ttf "$T"/dejavu-fonts-ttf-2.37/ttf/DejaVuSans-Bold.ttf "$1"/
cp "$T"/dejavu-fonts-ttf-2.37/LICENSE "$1"/DejaVu-LICENSE.txt
echo "fonts in $1 (temp dir $T can be removed)"
