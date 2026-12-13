# ID Photo Sheet Layout (id-photo)

[中文](README.md) | **English**

Lay out standard 1-inch / 2-inch ID photos on 5-inch (127×89 mm) or 6-inch (152×102 mm) photo paper at 300 DPI with zero margins — hand the file to a print shop and it just works.

Two ways to use it: the **web app** (a single file that runs offline, just drag it into a browser) and the **command-line layout engine** (`id_photo.py`, for batch or automated work).

**Works on desktop, tablet and phone**: the same HTML file. On a wide screen it shows two columns side by side; on a phone it collapses into a single column with every feature intact — no app to install.

## Online

| Entry | URL | Notes |
| :--- | :--- | :--- |
| GitHub Pages | <https://z3h-sd.github.io/id-photo/> | Published from `docs/index.html` in this repo |
| Trae mirror | <https://37la2w7s5yld4tz0nru.traesite.cn/> | Same page, separate host |
| Author's blog | <https://blog.csdn.net/z3h> | Release notes and usage tips (Chinese) |

Source code:

| Platform | URL | Notes |
| :--- | :--- | :--- |
| GitHub | <https://github.com/z3h-sd/id-photo/> | Original repository, Pages published from here |
| Gitee | <https://gitee.com/z3h/id-photo> | Mirror hosted in mainland China |
| GitCode | <https://gitcode.com/z3h/id-photo> | Mirror (AtomGit, mainland China), auto-synced from GitHub |

```text
git clone https://github.com/z3h-sd/id-photo.git
# or
git clone https://gitee.com/z3h/id-photo.git
git clone https://gitcode.com/z3h/id-photo.git
```

All photo processing happens in browser memory — **nothing is uploaded to any server**, and the page works offline.

## Screenshots

Desktop (choose and crop on the left, paper and template with live preview on the right):

![Desktop UI](docs/screenshot-desktop-en.jpg)

Phone (narrow screen collapses to a single column, controls reflow, the whole flow works vertically):

| Choose & crop | Paper, template and preview |
| :---: | :---: |
| ![Phone · choose and crop](docs/screenshot-mobile-crop.jpg) | ![Phone · preview and save](docs/screenshot-mobile-preview.jpg) |

## What the web app does

- **Paper**: 5-inch landscape (127×89 mm) / 6-inch landscape (152×102 mm)
- **7 layouts**: all 1-inch upright, all 1-inch rotated, all 2-inch, plus 4 mixed 1-inch + 2-inch layouts (see the layout table below)
- **Cropping**: 1-inch 295×413, 2-inch 413×579, with aspect lock and a face guide line
- **Background**: original / white / blue / red. Only the near-border background color is replaced — no portrait segmentation — so gradient walls can be switched too
- **Export**: 300 DPI JPG, or print directly at the real paper size
- **Bilingual UI**: Chinese / English toggle (`id_photo_intl*` builds)
- **Responsive**: one file for desktop, tablet and phone; narrow screens collapse to a single column

## Files

| File | Size | Description |
| :--- | ---: | :--- |
| `id_photo_intl.html` | 953 KB | Full build (Chinese + English). Bootstrap, icon font and all scripts inlined, zero external requests, just double-click |
| `id_photo_intl_lite.html` | 265 KB | Slim build (Chinese + English). Same features; Bootstrap trimmed by used classes, icon font subset, third-party JS minified |
| `docs/index.html` | 267 KB | GitHub Pages entry, copied from the slim bilingual build (currently slightly out of sync — re-copy it after updating the page) |
| `docs/screenshot-*.jpg` | 2.6 MB | UI screenshots: desktop (ZH / EN) and two phone screens, referenced by the README |
| `id_photo.py` | 23 KB | Command-line layout engine V2.10.3, 300 DPI output, strict validation and exit codes |
| `证件照相纸排版工具-需求方案文档-v3.0.md` | 29 KB | Requirements baseline (Chinese): pixel standards, 7 layouts with photo counts, column grid, page flow, background replacement, export and printing, with ASCII layout diagrams |
| `LICENSE` | — | MIT |

The full and slim builds are **functionally identical**; they differ only in packaging. Use the slim build on weak hardware or when you want a faster first paint.

## Using the web app

1. Open `id_photo_intl_lite.html` (or the full build), click "Upload photo", or click "Load a sample" to try it out
2. Crop the 1-inch and 2-inch copies (only the ones the chosen layout needs; mixed layouts need both)
3. Pick the paper size and layout template — the preview shows photo count and pixel size live
4. Switch the background if needed
5. "Save JPG" or "Print"

**The only printing gotcha**: in the print dialog, select the matching paper size (4×6 / 6-inch, or 5-inch) and set scaling to "Actual size / 100%". Otherwise the browser scales it a second time and the physical size comes out wrong.

## Command line

Requires Python 3 and Pillow.

```text
python id_photo.py --help

# Validate coordinates only, no image written
python id_photo.py -s 6 -m mix_2x2in_9x1in --img1 1inch.jpg --img2 2inch.jpg --dry-run

# Produce the sheet
python id_photo.py -s 6 -m mix_2x2in_9x1in --img1 1inch.jpg --img2 2inch.jpg -o output.jpg

# Export preview images for every layout (5inch_<mode>.png / 6inch_<mode>.png)
python id_photo.py --export-layout-preview
```

Inputs must be standard pixel sizes: 1-inch 295×413, 2-inch 413×579 (±2 px tolerance). JPG / PNG / BMP / TIFF are supported.

| Option | Description |
| :--- | :--- |
| `--img1 PATH` | 1-inch photo (295×413) |
| `--img2 PATH` | 2-inch photo (413×579) |
| `-s {5,6}` | Paper size: 5 = 127×89 mm, 6 = 152×102 mm |
| `-m MODE` | Layout mode, see the layout table |
| `-o PATH` | Output path, default `排版输出.jpg`; format follows the extension |
| `--dry-run` | Compute coordinates and bounds-check only (recommended first) |
| `--export-layout-preview` | Export preview images for all layouts |

Exit codes:

| Code | Meaning |
| ---: | :--- |
| 0 | Success |
| 1 | Invalid arguments |
| 2 | File not found |
| 3 | Image decode failed |
| 4 | Pixel size mismatch (outside ±2 px) |
| 5 | Layout overflow |
| 6 | Output write failed |
| 9 | Unknown error |

## Layouts

Naming rule: `mix_{n2}x2in_{n1}x1in` = n2 copies of 2-inch + n1 copies of 1-inch.

| Mode | 5-inch | 6-inch | Description |
| :--- | ---: | ---: | :--- |
| `full_1` | 8 | 10 | All 1-inch upright, 4×2 / 5×2, block centered |
| `full_1h` | 9 | 12 | All 1-inch rotated, 3×3 / 4×3 |
| `full_2` | 4 | 4 | All 2-inch rotated, 2×2 |
| `mix_2x2in_4x1in` | 6 | — | 5-inch only: 2 rotated 2-inch + 4 upright 1-inch |
| `mix_2x2in_9x1in` | — | 11 | 6-inch only: 2× 2-inch + 1 upright 1-inch + 8 rotated 1-inch |
| `mix_5x2in_4x1in` | — | 9 | 6-inch only: 5× 2-inch + 4× 1-inch |
| `mix_4x2in_6x1in` | — | 10 | 6-inch only: 4× 2-inch + 6× 1-inch |

Constraint: mixed layouts require both the 1-inch and the 2-inch crop; `full_1` / `full_1h` need only the 1-inch, `full_2` only the 2-inch.

## Maintenance notes

- Both HTML files are **build artifacts** generated from the frontend source (the packaging scripts `build_idphoto_full.py` / `build_idphoto_lite.py` are kept locally and are not distributed in this repo). UI changes require a rebuild, and remember to copy the result over `docs/index.html` — that is what Pages serves.
- `id_photo.py` also has a local editing source that must stay in sync with the copy in this repo; edit both or they will diverge.
- This repository is the release channel for both. Before committing, run `--dry-run` once and click through "Load a sample" manually.

## License

MIT License, see [LICENSE](LICENSE). Questions and suggestions: open an issue on [GitHub Issues](https://github.com/z3h-sd/id-photo/issues), or leave a comment on the blog at <https://blog.csdn.net/z3h> (Chinese).