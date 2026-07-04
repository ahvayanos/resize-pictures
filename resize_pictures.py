#!/usr/bin/env python3
"""
resize_images.py — Reduce image file size by ~3x

Usage:
    python resize_images.py photo.jpg
    python resize_images.py photo.jpg photo2.jpg photo3.jpg
    python resize_images.py *.jpg
    python resize_images.py photo.jpg --quality 60
    python resize_images.py photo.jpg --scale 0.7
    python resize_images.py photo.jpg --output-dir compressed/

Options:
    --quality   JPEG quality 1-95 (default: 72). Lower = smaller file.
    --scale     Resize dimensions by this fraction (default: 1.0 = no resize).
                E.g. 0.7 shrinks width and height to 70%.
    --output-dir  Folder to save results (default: same folder as input,
                  with '_compressed' appended to filename).
    --overwrite   Overwrite the original file instead of creating a new one.
    --dry-run     Print what would happen without saving anything.
"""

import sys
import os
import argparse
from pathlib import Path

try:
    from PIL import Image, ExifTags
except ImportError:
    print("ERROR: Pillow not installed. Run:  pip install Pillow")
    sys.exit(1)


def human(n):
    """Return a human-readable file size string."""
    for unit in ('B', 'KB', 'MB', 'GB'):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def fix_orientation(img):
    """Rotate image to match EXIF orientation tag so it doesn't flip on save."""
    try:
        exif = img._getexif()
        if not exif:
            return img
        orient_tag = next(
            (k for k, v in ExifTags.TAGS.items() if v == 'Orientation'), None
        )
        if orient_tag and orient_tag in exif:
            orientation = exif[orient_tag]
            rotations = {3: 180, 6: 270, 8: 90}
            if orientation in rotations:
                img = img.rotate(rotations[orientation], expand=True)
    except Exception:
        pass
    return img


def compress(input_path, output_path, quality, scale, dry_run):
    """Compress a single image. Returns (original_bytes, new_bytes) or None on error."""
    path = Path(input_path)
    if not path.exists():
        print(f"  SKIP  {path.name} — file not found")
        return None

    suffix = path.suffix.lower()
    if suffix not in ('.jpg', '.jpeg', '.png', '.webp', '.tiff', '.bmp', '.heic', '.heif'):
        print(f"  SKIP  {path.name} — unsupported format ({suffix})")
        return None

    original_size = path.stat().st_size

    img = Image.open(path)
    img = fix_orientation(img)

    # Convert to RGB if needed (PNG with transparency → JPEG needs conversion)
    out_format = 'JPEG'
    out_suffix = '.jpg'
    if suffix == '.png':
        if img.mode in ('RGBA', 'LA', 'P'):
            # Keep as PNG to preserve transparency
            out_format = 'PNG'
            out_suffix = '.png'
        else:
            img = img.convert('RGB')
    elif suffix == '.webp':
        out_format = 'WEBP'
        out_suffix = '.webp'
    else:
        img = img.convert('RGB')

    # Optionally scale dimensions
    if scale and scale != 1.0:
        w, h = img.size
        new_w = int(w * scale)
        new_h = int(h * scale)
        img = img.resize((new_w, new_h), Image.LANCZOS)

    w, h = img.size

    if dry_run:
        print(f"  DRY   {path.name}  {human(original_size)} → "
              f"[quality={quality}, {w}×{h}px] → {output_path.name}")
        return (original_size, None)

    # Save
    output_path.parent.mkdir(parents=True, exist_ok=True)
    save_kwargs = {'optimize': True}
    if out_format == 'JPEG':
        save_kwargs['quality'] = quality
        save_kwargs['progressive'] = True
    elif out_format == 'WEBP':
        save_kwargs['quality'] = quality
    elif out_format == 'PNG':
        save_kwargs['compress_level'] = 9  # max PNG compression

    img.save(output_path.with_suffix(out_suffix), format=out_format, **save_kwargs)
    new_size = output_path.with_suffix(out_suffix).stat().st_size
    ratio = original_size / new_size if new_size > 0 else 0

    print(f"  OK    {path.name}  {human(original_size)} → {human(new_size)}"
          f"  ({ratio:.1f}x smaller)  →  {output_path.with_suffix(out_suffix).name}")
    return (original_size, new_size)


def main():
    parser = argparse.ArgumentParser(
        description='Reduce image file size by ~3x',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    parser.add_argument('files', nargs='+', help='Image file(s) to compress')
    parser.add_argument('--quality', type=int, default=72,
                        help='JPEG/WebP quality 1-95 (default: 72)')
    parser.add_argument('--scale', type=float, default=1.0,
                        help='Scale dimensions, e.g. 0.7 = 70%% of original (default: 1.0)')
    parser.add_argument('--output-dir', type=str, default=None,
                        help='Output directory (default: same as input)')
    parser.add_argument('--overwrite', action='store_true',
                        help='Overwrite originals instead of creating new files')
    parser.add_argument('--dry-run', action='store_true',
                        help='Preview what would happen without saving')
    args = parser.parse_args()

    if not 1 <= args.quality <= 95:
        print("ERROR: --quality must be between 1 and 95")
        sys.exit(1)
    if args.scale and not 0.01 <= args.scale <= 4.0:
        print("ERROR: --scale must be between 0.01 and 4.0")
        sys.exit(1)

    print(f"\nMini Split Pros — Image Compressor")
    print(f"Quality: {args.quality}  |  Scale: {args.scale}  |  "
          f"Overwrite: {args.overwrite}  |  Dry run: {args.dry_run}")
    print("─" * 60)

    total_in = total_out = 0
    processed = skipped = 0

    for file_path in args.files:
        path = Path(file_path)

        if args.overwrite:
            out_path = path
        elif args.output_dir:
            out_path = Path(args.output_dir) / path.name
        else:
            out_path = path.parent / (path.stem + '_compressed' + path.suffix)

        result = compress(path, out_path, args.quality, args.scale, args.dry_run)
        if result and result[1] is not None:
            total_in  += result[0]
            total_out += result[1]
            processed += 1
        else:
            skipped += 1

    print("─" * 60)
    if processed > 0:
        overall = total_in / total_out if total_out > 0 else 0
        print(f"  {processed} file(s) compressed  |  "
              f"{human(total_in)} → {human(total_out)}  ({overall:.1f}x smaller)")
    if skipped > 0:
        print(f"  {skipped} file(s) skipped")
    print()


if __name__ == '__main__':
    main()
