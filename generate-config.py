#!/usr/bin/env python3
"""
generate-config.py
──────────────────
Scans your photos/ folder, reads the capture date from each photo's
EXIF metadata, and updates index.html automatically with photos
sorted from newest to oldest. No renaming required.

HOW TO USE (first time):
  1. Open Terminal
     → In Finder, go to Applications → Utilities → Terminal

  2. Install the required library (one time only):
        pip3 install Pillow

  3. Navigate to your Photo Website folder:
        cd ~/Documents/Claude/"Photo Website"

  4. Run this script:
        python3 generate-config.py

  5. Done! Open index.html in your browser to preview.

EVERY TIME you add or remove photos, just run step 4 again.
"""

import os, re, sys
from pathlib import Path
from datetime import datetime

# ── Try to import Pillow ───────────────────────────────────
try:
    from PIL import Image
    from PIL.ExifTags import TAGS
    HAS_PILLOW = True
except ImportError:
    HAS_PILLOW = False

# ── Settings ───────────────────────────────────────────────
PHOTOS_DIR       = Path("photos")
INDEX_FILE       = Path("index.html")
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".tiff", ".tif", ".heic"}

# ── EXIF helpers ───────────────────────────────────────────
# Tag IDs for capture time — in priority order.
# We deliberately exclude tag 306 (DateTime) which is the
# file's last-modified timestamp, NOT when the photo was taken.
_CAPTURE_TAG_IDS = (
    36867,   # DateTimeOriginal  ← shutter press time (most reliable)
    36868,   # DateTimeDigitized ← digitisation time (fallback)
)

def get_exif_date(path):
    """Return capture datetime from EXIF metadata, or None."""
    if not HAS_PILLOW:
        return None
    try:
        img = Image.open(path)
        # Prefer the modern API (Pillow ≥ 6.0); fall back to legacy
        exif = img.getexif() if hasattr(img, 'getexif') else img._getexif()
        if not exif:
            return None
        for tag_id in _CAPTURE_TAG_IDS:
            value = exif.get(tag_id)
            if value:
                return datetime.strptime(str(value).strip(), "%Y:%m:%d %H:%M:%S")
    except Exception:
        pass
    return None

def get_filename_date(path):
    """
    Parse datetime from filenames that start with YYYYMMDD_HH_MM_SS_
    e.g. '20260503_15_24_28_IMG_9305_iPhone 16 Pro.jpg' → 2026-05-03 15:24:28
    """
    import re
    m = re.match(r'^(\d{4})(\d{2})(\d{2})_(\d{2})_(\d{2})_(\d{2})', path.stem)
    if m:
        try:
            return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)),
                            int(m.group(4)), int(m.group(5)), int(m.group(6)))
        except ValueError:
            pass
    return None

def best_date(path):
    """Best available date: EXIF first, filename pattern second, file mtime as last resort."""
    return get_exif_date(path) or get_filename_date(path) or datetime.fromtimestamp(path.stat().st_mtime)

# ── Image resizer ──────────────────────────────────────────
MAX_SIDE = 2000   # longest side in pixels

def resize_if_needed(path):
    """
    Resize image in-place so its longest side is at most MAX_SIDE px.
    Aspect ratio is preserved. Skips images that are already small enough.
    Returns: 'resized', 'skipped', or 'unsupported'
    """
    if not HAS_PILLOW:
        return 'unsupported'
    try:
        img = Image.open(path)
        w, h = img.size
        if max(w, h) <= MAX_SIDE:
            return 'skipped'

        # New dimensions — longest side becomes MAX_SIDE
        scale  = MAX_SIDE / max(w, h)
        new_w  = round(w * scale)
        new_h  = round(h * scale)
        resized = img.resize((new_w, new_h), Image.LANCZOS)

        # Carry EXIF bytes through so metadata is preserved
        exif_bytes = img.info.get('exif', None)
        save_kwargs = {}
        fmt = (img.format or 'JPEG').upper()
        if fmt in ('JPEG', 'JPG'):
            save_kwargs['quality']  = 88
            save_kwargs['optimize'] = True
            if exif_bytes:
                save_kwargs['exif'] = exif_bytes
            resized.save(path, format='JPEG', **save_kwargs)
        elif fmt == 'PNG':
            resized.save(path, format='PNG', optimize=True)
        else:
            # HEIC, TIFF, etc. — skip to avoid format conversion issues
            return 'unsupported'
        return 'resized'
    except Exception as e:
        print(f"      ⚠  Could not resize {path.name}: {e}")
        return 'skipped'

def resize_gallery(gallery_dir):
    """Resize all images in a gallery folder. Returns (resized_count, skipped_count)."""
    resized = skipped = 0
    for f in sorted(gallery_dir.iterdir()):
        if f.suffix.lower() in IMAGE_EXTENSIONS:
            result = resize_if_needed(f)
            if result == 'resized':
                resized += 1
            else:
                skipped += 1
    return resized, skipped

# ── Gallery scanner ────────────────────────────────────────
def scan_gallery(gallery_dir):
    """Return photos sorted newest → oldest."""
    photos = []
    for f in gallery_dir.iterdir():
        if f.suffix.lower() in IMAGE_EXTENSIONS:
            photos.append((f, best_date(f)))
    photos.sort(key=lambda x: x[1], reverse=True)   # newest first
    return photos

# ── Preserve existing gallery settings ────────────────────
def read_existing_gallery_settings(html):
    """
    Read the existing type and description for each gallery id
    from the current index.html so they are preserved on re-run.
    Returns dict: { gallery_id: { 'type': ..., 'description': ... } }
    """
    settings = {}
    # Match each gallery block
    for m in re.finditer(r'\{\s*id:\s*"([^"]+)".*?\}(?=\s*[,\]])', html, re.DOTALL):
        block = m.group(0)
        gid_m = re.search(r'id:\s*"([^"]+)"', block)
        typ_m = re.search(r'type:\s*"([^"]+)"', block)
        dsc_m = re.search(r'description:\s*"([^"]*)"', block)
        if gid_m:
            gid = gid_m.group(1)
            sdt_m = re.search(r'showDate:\s*(true|false)', block)
            cvr_m = re.search(r'cover:\s*"([^"]+)"', block)
            settings[gid] = {
                'type':        typ_m.group(1) if typ_m else 'grid',
                'description': dsc_m.group(1) if dsc_m else 'Add a description here',
                'showDate':    (sdt_m.group(1) if sdt_m else 'true'),
                'cover':       cvr_m.group(1) if cvr_m else None,
            }
    return settings

# ── Config builder ─────────────────────────────────────────
def build_galleries_js(galleries_data, existing_settings):
    """Return the JavaScript galleries array as a string."""
    blocks = []
    for gid, gname, cover, photos in galleries_data:
        prev      = existing_settings.get(gid, {})
        gtype     = prev.get('type', 'grid')
        gdesc     = prev.get('description', 'Add a description here')
        gshowdate = prev.get('showDate', 'true')
        # Preserve manually chosen cover; fall back to auto-selected one
        gcover    = prev.get('cover') or f"photos/{gid}/{cover}"

        lines = []
        for path, date in photos:
            rel       = f"photos/{gid}/{path.name}"
            date_iso  = date.strftime("%Y-%m-%d %H:%M:%S")
            date_nice = date.strftime("%B %-d, %Y")   # e.g. "April 17, 2026"
            lines.append(
                f'                    {{ file: "{rel}", caption: "", date: "{date_nice}" }},'
                f'  // {date_iso}'
            )
        photos_str = "\n".join(lines)
        block = (
            f'            {{\n'
            f'                id: "{gid}",\n'
            f'                name: "{gname}",\n'
            f'                cover: "{gcover}",\n'
            f'                description: "{gdesc}",\n'
            f'                type: "{gtype}",\n'
            f'                showDate: {gshowdate},\n'
            f'                photos: [\n'
            f'{photos_str}\n'
            f'                ]\n'
            f'            }}'
        )
        blocks.append(block)
    return "        galleries: [\n" + ",\n".join(blocks) + "\n        ]"

# ── index.html patcher ─────────────────────────────────────
GALLERIES_RE = re.compile(
    r'(galleries\s*:\s*\[)(.*?)(\n\s*\])',
    re.DOTALL
)

def patch_index(new_galleries_js):
    """Replace the galleries block inside index.html."""
    html = INDEX_FILE.read_text(encoding="utf-8")

    # We'll replace everything between 'galleries: [' and the matching ']'
    # by finding the markers in the config section
    start_marker = "galleries: ["
    # Find start
    start = html.find(start_marker)
    if start == -1:
        return False, "Could not find 'galleries: [' in index.html"

    # Walk forward to find the matching closing ']'
    depth   = 0
    i       = start + len(start_marker) - 1   # position of '['
    in_str  = False
    str_ch  = None
    end     = -1

    while i < len(html):
        c = html[i]
        if in_str:
            if c == str_ch and html[i-1] != '\\':
                in_str = False
        else:
            if c in ('"', "'", '`'):
                in_str = True
                str_ch = c
            elif c == '[':
                depth += 1
            elif c == ']':
                depth -= 1
                if depth == 0:
                    end = i
                    break
        i += 1

    if end == -1:
        return False, "Could not find closing ']' for galleries array"

    # Extract just the galleries: [ ... ] part and replace it
    old_section = html[start:end+1]
    new_section = new_galleries_js

    new_html = html[:start] + new_section + html[end+1:]
    INDEX_FILE.write_text(new_html, encoding="utf-8")
    return True, None

# ── Main ───────────────────────────────────────────────────
def main():
    print("\n📷  Photography Portfolio — Resize & Update Config")
    print("=" * 50)

    # Checks
    if not INDEX_FILE.exists():
        print(f"\n❌  index.html not found.")
        print(f"    Make sure you run this from inside your Photo Website folder.")
        print(f"    In Terminal: cd ~/Documents/Claude/\"Photo Website\"")
        sys.exit(1)

    if not PHOTOS_DIR.exists():
        print(f"\n❌  No 'photos/' folder found.")
        print(f"    Create it inside your Photo Website folder and add sub-folders for each gallery.")
        sys.exit(1)

    if not HAS_PILLOW:
        print("\n⚠️   Pillow is not installed.")
        print("    Dates will be based on file modification time instead of EXIF capture time.")
        print("    To get proper EXIF dates, install it with:  pip3 install Pillow\n")

    # ── Step 1: Resize photos ──────────────────────────────────
    if not HAS_PILLOW:
        print("\n⚠️   Pillow not installed — skipping resize step.")
        print("    Install with: pip3 install Pillow\n")
    else:
        print(f"\n⏳  Resizing photos (longest side → {MAX_SIDE}px) ...")
        total_resized = total_skipped = 0
        for gdir in sorted([d for d in PHOTOS_DIR.iterdir() if d.is_dir()]):
            r, s = resize_gallery(gdir)
            total_resized += r
            total_skipped += s
            if r:
                print(f"   ✔  {gdir.name:20s}  resized {r}, already small {s}")
            else:
                print(f"   ✔  {gdir.name:20s}  all photos already ≤ {MAX_SIDE}px")
        print(f"   → {total_resized} photo(s) resized, {total_skipped} already within limit")

    # ── Step 2: Scan galleries & update config ─────────────────
    gallery_dirs = sorted([d for d in PHOTOS_DIR.iterdir() if d.is_dir()])
    if not gallery_dirs:
        print("\n❌  No sub-folders found inside photos/")
        print("    Create one folder per gallery, e.g. photos/travel/")
        sys.exit(1)

    galleries_data = []
    total_photos   = 0

    for gdir in gallery_dirs:
        photos = scan_gallery(gdir)
        if not photos:
            print(f"   ⚠  Skipping '{gdir.name}' — no images found")
            continue

        # Pick cover: prefer a file named 'cover.*', otherwise use the newest photo
        cover_files = [p for p, _ in photos if "cover" in p.stem.lower()]
        cover = cover_files[0].name if cover_files else photos[0][0].name

        # Pretty-print the gallery name (replace dashes/underscores with spaces, title case)
        nice_name = gdir.name.replace("-", " ").replace("_", " ").title()

        galleries_data.append((gdir.name, nice_name, cover, photos))
        total_photos += len(photos)

        newest = photos[0][1].strftime("%Y-%m-%d %H:%M")
        oldest = photos[-1][1].strftime("%Y-%m-%d %H:%M")
        sample = photos[0][0]
        if HAS_PILLOW and get_exif_date(sample):
            src = "EXIF"
        elif get_filename_date(sample):
            src = "filename"
        else:
            src = "file date"
        print(f"   ✔  {gdir.name:20s}  {len(photos):3d} photos  "
              f"({oldest} → {newest}, sorted by {src})")

    if not galleries_data:
        print("\n❌  No galleries with photos found. Add some images and try again.")
        sys.exit(1)

    # Read existing settings before overwriting
    existing_settings = {}
    if INDEX_FILE.exists():
        existing_settings = read_existing_gallery_settings(
            INDEX_FILE.read_text(encoding="utf-8")
        )

    # Build and patch
    new_js = build_galleries_js(galleries_data, existing_settings)
    ok, err = patch_index(new_js)

    if ok:
        print(f"\n✅  index.html updated successfully!")
        print(f"    {len(galleries_data)} galleries · {total_photos} photos total")
        print(f"\n👉  Next: open index.html in your browser to preview the site.")
        print(f"    (Double-click index.html in Finder)\n")
    else:
        print(f"\n❌  Could not update index.html automatically: {err}")
        print(f"    You can copy the block below and paste it manually:\n")
        print(new_js)

if __name__ == "__main__":
    main()
