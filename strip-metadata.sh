#!/usr/bin/env bash
# Remove hidden metadata from every image in the site: camera and phone
# details, GPS location, dates, editing software, embedded thumbnails and
# comments. Only files that actually carry metadata are rewritten.
#
# publish.sh runs this before every commit, so nothing reaches GitHub with
# metadata in it. You can also run it by hand:  ./strip-metadata.sh
#
# Needs ImageMagick (the `magick` command). Exits with an error if any image
# still has metadata afterwards.

set -euo pipefail
cd "$(dirname "$0")"

if ! command -v magick >/dev/null 2>&1; then
  echo "ImageMagick isn't installed, so images can't be checked for metadata." >&2
  exit 1
fi

# Prints something if the image carries metadata, nothing if it is clean.
metadata() {
  magick identify -format '%[profiles]\n%c\n%[*]' "$1[0]" 2>/dev/null |
    grep -v -E '^(date:(create|modify|timestamp)|filename:|jpeg:(colorspace|sampling-factor)|png:(IHDR|sRGB|gAMA|cHRM|bKGD|pHYs|PLTE|tRNS)[^=]*|signature|unknown)=' |
    grep -E '^[^=]+$|^(exif|xmp|iptc|photoshop|icc|png:text|png:tIME|comment|date|tiff|dng)[^=]*=' || true
}

failed=0
while IFS= read -r -d '' file; do
  [ -n "$(metadata "$file")" ] || continue
  magick mogrify -auto-orient -strip \
    -define png:exclude-chunks=date,time,text,ztxt,itxt,exif \
    "$file"
  if [ -n "$(metadata "$file")" ]; then
    echo "Still has metadata: $file" >&2
    failed=1
  else
    echo "Removed metadata: $file"
  fi
done < <(find static assets content -type f \
  \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.webp' \
     -o -iname '*.gif' -o -iname '*.avif' -o -iname '*.tif' -o -iname '*.tiff' \) -print0)

exit "$failed"
