# resize-images

A lightweight Python utility to reduce image file sizes by ~3x (or more), built for batch processing phone photos and other large images.

Developed for [Mini Split Pros](https://minisplitpros.biz) — Seattle's mini-split installation specialist.

---

## Features

- Reduces 10 MB phone JPEGs to ~3 MB with no visible quality loss at default settings
- Batch-processes entire folders with a single command (`*.jpg`)
- Optional dimension scaling (e.g. shrink to 70% of original width and height)
- Preserves EXIF orientation — photos won't rotate unexpectedly on save
- Handles JPEG, PNG, WebP, TIFF, BMP, and HEIC
- PNG transparency is preserved (RGBA/LA images stay as PNG)
- Dry-run mode to preview results before committing
- Non-destructive by default — saves alongside originals with `_compressed` suffix
- Prints a per-file and overall size summary after each run

---

## Requirements

- Python 3.7+
- [Pillow](https://pillow.readthedocs.io/)

```bash
pip install Pillow
```

---

## Usage

### Basic — compress a single file

```bash
python resize_images.py photo.jpg
```

Saves `photo_compressed.jpg` in the same folder. Original is untouched.

### Batch — compress all JPEGs in a folder

```bash
python resize_images.py *.jpg
```

### Compress to a specific output folder

```bash
python resize_images.py *.jpg --output-dir compressed/
```

### Tune quality (lower = smaller file)

```bash
python resize_images.py photo.jpg --quality 60
```

Default is `72`. The range is 1–95. Values between 60–80 are the practical sweet spot — below 60 starts to show artifacts on most photos.

| Quality | Typical reduction | Visual impact |
|---------|-------------------|---------------|
| 85      | ~1.5–2×           | None          |
| 72      | ~3–4×             | None          |
| 60      | ~4–6×             | Minimal       |
| 45      | ~7–10×            | Noticeable    |

### Also shrink pixel dimensions

```bash
python resize_images.py photo.jpg --scale 0.7
```

Reduces width and height to 70% of original. A 4000×3000 px photo becomes 2800×2100 px. Combine with `--quality` for maximum reduction:

```bash
python resize_images.py photo.jpg --quality 65 --scale 0.7
```

### Preview without saving (dry run)

```bash
python resize_images.py photo.jpg --dry-run
```

Prints what the output filename and dimensions would be without writing any files.

### Overwrite the original

```bash
python resize_images.py photo.jpg --overwrite
```

⚠ This replaces the original file. Make sure you have a backup before using this flag.

---

## Example output

```
Mini Split Pros — Image Compressor
Quality: 72  |  Scale: 1.0  |  Overwrite: False  |  Dry run: False
────────────────────────────────────────────────────────────
  OK    IMG_4821.jpg   9.8 MB → 2.9 MB  (3.4x smaller)  →  IMG_4821_compressed.jpg
  OK    IMG_4822.jpg  11.2 MB → 3.1 MB  (3.6x smaller)  →  IMG_4822_compressed.jpg
  OK    IMG_4823.jpg   8.5 MB → 2.6 MB  (3.3x smaller)  →  IMG_4823_compressed.jpg
────────────────────────────────────────────────────────────
  3 file(s) compressed  |  29.5 MB → 8.6 MB  (3.4x smaller)
```

---

## All options

```
usage: resize_images.py [-h] [--quality QUALITY] [--scale SCALE]
                        [--output-dir OUTPUT_DIR] [--overwrite] [--dry-run]
                        files [files ...]

positional arguments:
  files                 Image file(s) to compress

options:
  --quality QUALITY     JPEG/WebP quality 1–95 (default: 72)
  --scale SCALE         Scale dimensions, e.g. 0.7 = 70% of original (default: 1.0)
  --output-dir DIR      Output directory (default: same as input file)
  --overwrite           Overwrite originals instead of creating new files
  --dry-run             Preview what would happen without saving anything
```

---

## Related

- [photo-date-fixer](https://github.com/ahvayanos/photo-date-fixer) — adds creation dates to scanned photos based on folder names

---

## License

MIT
