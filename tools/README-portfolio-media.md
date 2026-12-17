# Private portfolio - media build

The container that serves fabrioza.com has **no image or video tooling at all**
(no GD, no Imagick, no ffmpeg, no cwebp). So the portfolio's photos and clips
are processed **on this machine** and only the finished files are uploaded.

## Folder you prepare

One folder, one subfolder per gallery section. The subfolder name becomes the
section heading, so name it for the WORK, never for a client:

    FABRIOZA_PORTFOLIO/
        01-cut-and-sew/          -> "Cut and Sew"
        02-dtf-printing/         -> "DTF Printing"
        03-factory-floor/        -> "Factory Floor"

A leading number is for ordering only and is stripped from the heading. Files
loose in the top folder are ignored and reported.

## Build

```
python tools/portfolio_build.py --src "C:/Users/PCL/Documents/FABRIOZA_PORTFOLIO"
```

Output goes to `<src>_BUILD/derived`. Add `--dry-run` to see the plan first.
Re-running only rebuilds what changed; `--force` redoes everything.

The script prints the exact `scp` + `docker cp` commands at the end. `/var/data`
is a **named Docker volume** (`crm_data` in `docker-compose.yml`), so files go in
through the container, not by writing to a host path.

## What it does to each file, and why

| | |
|---|---|
| WebP at 400/800/1600px | the grid loads a small one, the lightbox the large one |
| EXIF stripped | camera EXIF carries GPS, serial numbers and timestamps |
| Orientation **applied first** | strip EXIF without this and portrait photos ship sideways |
| ICC profile kept (<= 64 KB) | dropping it shifts fabric colour, the thing a buyer judges |
| Watermark at >= 1200px only | tiles stay clean; the saveable full-size one carries the mark |
| H.264 <= 1080p, faststart | plays everywhere, starts before it finishes downloading |
| Video metadata stripped | `-map_metadata -1`, the video equivalent of the EXIF strip |
| `manifest.json` written once | `{"title", "blurb"}` - **an edited blurb survives a rebuild** |

## Things that have bitten this already

**The poster frame is sampled, not guessed.** A fixed offset - frame 0, or "10%
in" - lands inside a fade-up or a black intro. Measured on a 5.2s clip with a
1.2s black head: the 10% mark gave mean luminance **0.0**, a black tile that
reads as broken. Candidates are tried in order and the first frame with real
picture wins.

**The manifest title is derived from the SLUG, not the folder name.** PHP's
`pf_pretty()` sees the directory on disk, so `03 Factory Floor` (slug
`03-factory-floor`) must be titled "Factory Floor". Deriving from the original
name wrote "03 Factory Floor" and put the ordering number in the heading.

**HEIC/HEIF cannot be converted on this machine.** Pillow has no HEIC reader
here and this ffmpeg build has no heif demuxer, so iPhone photos are REPORTED,
never silently skipped. Export as JPEG, or `pip install pillow-heif`.

**The output must never land in `dist/`.** That is the public web root; writing
there would publish every photo. The script refuses an `--out` inside it.

**Originals are not uploaded** unless you pass `--with-originals`. The VPS disk
is shared with ~20 projects.

## After uploading

Nothing is visible until an access password is set at `/admin/portfolio.php`.
