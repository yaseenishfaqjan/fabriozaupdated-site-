#!/usr/bin/env python
"""
FABRIOZA private portfolio - local media build.

Turns a folder of raw photos and clips into the exact file layout that
`dist/api/portfolio_lib.php::pf_categories()` scans, then tells you how to
upload it. Runs on THIS machine (Pillow + ffmpeg); the container has no image
or video tooling at all, which is why the build is local and only the output
ships.

    python tools/portfolio_build.py --src "C:/Users/PCL/Documents/FABRIOZA_PORTFOLIO"

Layout produced, per category folder:

    derived/<category-slug>/
        manifest.json          {"title": "...", "blurb": ""}   (created once, never overwritten)
        <stem>.webp            the tile AND what the lightbox opens   (<= --max-width)
        <stem>-400w.webp       srcset variants, picked by the browser
        <stem>-800w.webp
        <stem>-1600w.webp
        <clip>.mp4             H.264, <= 1080p, faststart, metadata stripped
        <clip>.webp            its poster frame - NOT rendered as a tile of its own

Rules this script keeps, and why:
  * EXIF is stripped from every image. Camera EXIF carries GPS, serial numbers
    and timestamps; a buyer downloading a product shot should not learn where
    and when it was taken. Orientation is APPLIED first (exif_transpose) - strip
    it without that and every portrait photo ships on its side.
  * The ICC colour profile is KEPT when it is small (<= 64 KB). It is not
    personal data, and dropping it shifts fabric colours - the one thing a
    clothing buyer judges from a photo.
  * The watermark goes on large renditions only (>= --watermark-from px wide).
    The grid loads 400w/800w, so tiles stay clean; the full-size image someone
    could save is the one that carries the mark.
  * Originals are NOT uploaded by default. They stay on this machine. The VPS
    disk is shared with other projects and raw camera files are large; pass
    --with-originals only if you deliberately want them on the server.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageStat
except ImportError:
    sys.exit("Pillow is not installed.  pip install pillow")

VARIANTS      = (400, 800, 1600)
IMAGE_EXT     = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}
VIDEO_EXT     = {".mp4", ".mov", ".m4v", ".avi", ".mkv", ".webm"}
# Pillow has no HEIC reader here and this ffmpeg build has no heif demuxer, so
# these cannot be converted on this machine. Reported, never silently skipped.
UNREADABLE_EXT = {".heic", ".heif"}
MAX_ICC_BYTES = 64 * 1024
# Sum of the three RGB channel means on the greyscale frame. Below this a
# poster is a black or near-black frame, not a picture of the work.
POSTER_MIN_LUMA = 18.0

# Folders that must NEVER reach the gallery, however they are ordered or
# numbered. A leading underscore is the convention for a working folder, and
# the words below are what an owner writes when they mean it. Measured on the
# real library: `_Duplicates_Safe_to_Delete` held 209 photos and 73 clips, and
# `99_INTERNAL_Not_for_Clients` said so in its own name.
#
# MATCHED ON A NORMALISED NAME, NOT WITH \b. The first version of this rule
# used `\binternal\b` and did NOT exclude `99_INTERNAL_Not_for_Clients`:
# underscore is a word character in Python regex, so there is no word boundary
# between `_` and `I`. The identical name written with hyphens matched fine -
# the rule worked on the shape it was tested against and not on the shape the
# library actually uses, and it built that folder's photos.
#
# "private" is deliberately absent: `07_Private_Label_Finishing` is a real
# section.
EXCLUDE_TOKENS = ("internal", "not-for-clients", "do-not-publish", "do-not-use",
                  "duplicate", "duplicates", "reject", "rejects", "wip", "scrap")


def is_excluded(name: str) -> bool:
    if name.startswith("_") or name.startswith("."):
        return True
    norm = "-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") + "-"
    return any(f"-{t}-" in norm for t in EXCLUDE_TOKENS)

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\arialbd.ttf",
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]

SMALL_WORDS = {"and", "or", "the", "of", "with", "in", "for", "to", "a", "an", "on", "by"}
ACRONYMS    = {"dtf": "DTF", "dtg": "DTG", "moq": "MOQ", "pvc": "PVC",
               "oem": "OEM", "uk": "UK", "usa": "USA"}


def pretty(slug: str) -> str:
    """Mirror of pf_pretty() in portfolio_lib.php. Kept identical on purpose:
    the PHP uses this when a category has no manifest, so a title written here
    must match what the page would have derived, or the two disagree."""
    t = re.sub(r"^\d+[-_]", "", slug)
    t = t.replace("-", " ").replace("_", " ").strip()
    words = [w for w in t.split() if w]
    out = []
    for i, w in enumerate(words):
        low = w.lower()
        if low in ACRONYMS:
            out.append(ACRONYMS[low])
        elif i > 0 and low in SMALL_WORDS:
            out.append(low)
        else:
            out.append(w[:1].upper() + w[1:].lower())
    return " ".join(out)


def slugify(name: str) -> str:
    s = name.strip().lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return re.sub(r"-{2,}", "-", s).strip("-")


def load_font(px: int):
    for p in FONT_CANDIDATES:
        if Path(p).is_file():
            try:
                return ImageFont.truetype(p, px)
            except Exception:
                pass
    return ImageFont.load_default()


def watermark(img: Image.Image, text: str = "FABRIOZA") -> Image.Image:
    """Bottom-right wordmark with a soft shadow, sized to the image."""
    w, h = img.size
    px   = max(14, int(w * 0.022))
    font = load_font(px)
    pad  = max(12, int(w * 0.018))

    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d     = ImageDraw.Draw(layer)
    box   = d.textbbox((0, 0), text, font=font)
    tw, th = box[2] - box[0], box[3] - box[1]
    x, y  = w - tw - pad, h - th - pad - box[1]

    d.text((x + 1, y + 1), text, font=font, fill=(0, 0, 0, 90))
    d.text((x, y), text, font=font, fill=(255, 255, 255, 165))

    base = img.convert("RGBA")
    return Image.alpha_composite(base, layer)


def save_webp(img: Image.Image, dest: Path, quality: int, icc: bytes | None) -> None:
    kw = {"quality": quality, "method": 6}
    if icc and len(icc) <= MAX_ICC_BYTES:
        kw["icc_profile"] = icc
    if img.mode == "RGBA":
        has_alpha = img.getchannel("A").getextrema()[0] < 255
        if not has_alpha:
            img = img.convert("RGB")
    elif img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    dest.parent.mkdir(parents=True, exist_ok=True)
    img.save(dest, "WEBP", **kw)


def exif_is_gone(path: Path) -> bool:
    with Image.open(path) as im:
        if "exif" in im.info:
            return False
        getter = getattr(im, "_getexif", None)
        return not (callable(getter) and getter())


def dhash(path, size=8):
    """64-bit difference hash. Scales to (size+1) x size grey, then records
    whether each pixel is brighter than the one to its right. Resolution,
    format and mild recompression do not change it, which is exactly the
    "same picture at a different size" case; a different photo of the same
    jacket does change it."""
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im).convert("L").resize((size + 1, size), Image.LANCZOS)
        px = list(im.getdata())
    bits = 0
    for row in range(size):
        for col in range(size):
            i = row * (size + 1) + col
            bits = (bits << 1) | (1 if px[i] > px[i + 1] else 0)
    return bits


def pixel_count(path):
    try:
        with Image.open(path) as im:
            return im.size[0] * im.size[1]
    except Exception:
        return 0


def drop_duplicates(paths, max_distance):
    """Exact bytes first (cheap, certain), then perceptual. Within a group the
    LARGEST image is kept - the point of the rule is that the same picture was
    saved at several sizes, and the big one is the usable one."""
    import hashlib
    by_sha = {}
    for p in paths:
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        by_sha.setdefault(h, []).append(p)
    exact_dropped = []
    uniq = []
    for group in by_sha.values():
        group.sort(key=pixel_count, reverse=True)
        uniq.append(group[0])
        exact_dropped.extend(group[1:])

    hashes = []
    for p in uniq:
        try:
            hashes.append((p, dhash(p)))
        except Exception:
            hashes.append((p, None))
    keep, near_dropped, used = [], [], [False] * len(hashes)
    for i, (p, h) in enumerate(hashes):
        if used[i]:
            continue
        group = [p]
        if h is not None:
            for j in range(i + 1, len(hashes)):
                q, g = hashes[j]
                if used[j] or g is None:
                    continue
                if bin(h ^ g).count("1") <= max_distance:
                    used[j] = True
                    group.append(q)
        group.sort(key=pixel_count, reverse=True)
        keep.append(group[0])
        near_dropped.extend(group[1:])
        used[i] = True
    keep.sort(key=lambda x: x.name.lower())
    return keep, exact_dropped, near_dropped


def build_image(src: Path, out_dir: Path, stem: str, args, log) -> int:
    written = 0
    with Image.open(src) as raw:
        if args.dry_run:
            # Planning only: read the dimensions without decoding the pixels.
            # exif_transpose() decodes, and doing that 1,335 times made a dry
            # run take ten minutes to report a plan.
            ow, oh = raw.size
            if (raw.getexif() or {}).get(274) in (5, 6, 7, 8):
                ow, oh = oh, ow
            img, icc = raw, None
        else:
            img = ImageOps.exif_transpose(raw)   # APPLY rotation before stripping it
            icc = raw.info.get("icc_profile")
            ow, oh = img.size

        targets = [("", min(ow, args.max_width))]
        targets += [(f"-{v}w", v) for v in VARIANTS if v <= ow or v == VARIANTS[0]]

        for suffix, width in targets:
            dest = out_dir / f"{stem}{suffix}.webp"
            if dest.exists() and not args.force and dest.stat().st_mtime >= src.stat().st_mtime:
                continue
            width = min(width, ow)
            scaled = img if width == ow else img.resize(
                (width, max(1, round(oh * width / ow))), Image.LANCZOS)
            # LONG edge, not width. 88% of the real library is portrait phone
            # photography - 900x1600 - whose WIDTH is 900. Keying on width, a
            # 1200px threshold watermarked none of it while looking correct on
            # the landscape test images it was built against.
            if max(width, round(oh * width / ow)) >= args.watermark_from:
                scaled = watermark(scaled)
            if args.dry_run:
                log.append(f"      would write {dest.name}  {width}px")
            else:
                save_webp(scaled, dest, args.quality, icc)
                if not exif_is_gone(dest):
                    raise RuntimeError(f"EXIF survived into {dest}")
                log.append(f"      {dest.name:<34} {width:>5}px  {dest.stat().st_size // 1024:>5} KB")
            written += 1
    return written


def ffprobe(path: Path) -> dict:
    cmd = ["ffprobe", "-v", "error", "-print_format", "json",
           "-show_streams", "-show_format", str(path)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip()[:200])
    return json.loads(r.stdout)


def build_video(src: Path, out_dir: Path, stem: str, args, log) -> int:
    meta   = ffprobe(src)
    vs     = next((s for s in meta["streams"] if s.get("codec_type") == "video"), None)
    if vs is None:
        raise RuntimeError("no video stream")
    has_audio = any(s.get("codec_type") == "audio" for s in meta["streams"])
    duration  = float(meta.get("format", {}).get("duration") or 0)
    height    = int(vs.get("height") or 0)
    vwidth    = int(vs.get("width") or 0)
    codec     = str(vs.get("codec_name") or "")
    bitrate   = int(meta.get("format", {}).get("bit_rate") or 0)

    # REMUX WHAT IS ALREADY FINE. Measured on the real library: the clips are
    # h264 already, median 1689 kbps, average 2.5 MB, and 85% are 1080p or
    # smaller - they have been through a phone or a messaging app already.
    # Re-encoding those at CRF 23 costs an hour and throws away quality to
    # produce a file no smaller. Only oversized or non-h264 sources are
    # actually encoded; the rest are copied, which is lossless and instant.
    # Both paths still strip metadata and move the index to the front.
    remux = (codec == "h264"
             and vwidth <= args.video_width
             and bitrate <= args.max_bitrate * 1000)

    mp4    = out_dir / f"{stem}.mp4"
    poster = out_dir / f"{stem}.webp"
    fresh  = (mp4.exists() and poster.exists() and not args.force
              and mp4.stat().st_mtime >= src.stat().st_mtime)
    if fresh:
        return 0
    if args.dry_run:
        how = "remux" if remux else "re-encode"
        log.append(f"      would {how} {mp4.name} ({vwidth}x{height}, audio={has_audio}) + poster")
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)
    # -map_metadata -1 drops the camera/phone metadata block, the video
    # equivalent of the EXIF strip above.
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(src),
           "-map_metadata", "-1", "-movflags", "+faststart"]
    if remux:
        cmd += ["-c", "copy"]
    else:
        cmd += ["-vf", f"scale='min({args.video_width},iw)':-2",
                "-c:v", "libx264", "-preset", args.preset, "-crf", str(args.crf),
                "-pix_fmt", "yuv420p"]
        cmd += ["-c:a", "aac", "-b:a", "128k"] if has_audio else ["-an"]
    cmd += [str(mp4)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip()[:300])

    # THE POSTER IS SAMPLED, NOT GUESSED. A fixed offset - frame 0, or "10% in"
    # - lands inside a fade-up or a black intro and ships a poster that reads
    # as a broken tile. Measured: a 5.2s clip with a 1.2s black head gave mean
    # luminance 0.0 at the 10% mark. Candidates are tried in order and the
    # first frame with real picture in it wins; if the whole clip is dark
    # (deliberately moody footage), the brightest candidate is kept rather
    # than failing the build.
    picked, best, best_luma = None, None, -1.0
    # A FRAGMENT HAS NO 10% MARK. Six real clips are 0.07-0.20s long, 4 to 16
    # frames - accidental taps. The old floor of 0.3s seeks PAST the end of
    # those, ffmpeg returns no frame, and the build shipped the mp4 with no
    # poster: a blank tile. Below a second the only safe seek is frame 0, and
    # 0.0 is appended to every list as a last resort.
    fractions = [0.10, 0.25, 0.45, 0.65, 0.85, 0.0] if duration > 1.0 else [0.0]
    for frac in fractions:
        # Never seek within 50ms of the end; there may be no frame there.
        at = min(duration * frac, max(0.0, duration - 0.05)) if duration else 0.0
        at = max(0.0, at)
        tmp = out_dir / f".{stem}-probe.png"
        r = subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{at:.2f}",
             "-i", str(mp4), "-frames:v", "1",
             "-vf", f"scale='min({args.max_width},iw)':-2", str(tmp)],
            capture_output=True, text=True)
        if r.returncode != 0 or not tmp.exists():
            continue
        with Image.open(tmp) as fr:
            luma = sum(ImageStat.Stat(fr.convert("L")).mean)
            if luma > best_luma:
                best_luma = luma
                best = fr.copy()
            if luma >= POSTER_MIN_LUMA:
                picked = (fr.copy(), at, luma)
        tmp.unlink(missing_ok=True)
        if picked:
            break

    frame = picked[0] if picked else best
    if frame is None:
        raise RuntimeError("poster extraction failed: ffmpeg produced no frame")
    save_webp(frame, poster, args.quality, None)
    at_note = f"{picked[1]:.1f}s" if picked else f"brightest of {len(fractions)}, dim clip"
    if duration and duration <= 1.0:
        at_note += f" (fragment, {duration:.2f}s)"

    log.append(f"      {mp4.name:<34} {mp4.stat().st_size // 1024:>5} KB"
               f"  {'copied' if remux else 'encoded'}  + poster @ {at_note}"
               f" ({poster.stat().st_size // 1024} KB)")
    return 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Build the private portfolio media tree.")
    ap.add_argument("--src", required=True, help="folder of category subfolders of raw media")
    ap.add_argument("--out", default=None, help="output root (default: <src>_BUILD)")
    ap.add_argument("--quality", type=int, default=82)
    ap.add_argument("--max-width", type=int, default=1600)
    ap.add_argument("--watermark-from", type=int, default=1200,
                    help="watermark renditions at least this wide; 0 disables")
    ap.add_argument("--video-width", type=int, default=1920)
    ap.add_argument("--crf", type=int, default=23)
    ap.add_argument("--max-bitrate", type=int, default=6000,
                    help="kbps; above this a clip is re-encoded rather than copied")
    ap.add_argument("--preset", default="medium",
                    help="x264 preset. 'slow' is ~2x the time for a few percent "
                         "smaller file - that trade is wrong across hundreds of clips.")
    ap.add_argument("--with-originals", action="store_true",
                    help="also stage originals for upload (off by default)")
    ap.add_argument("--force", action="store_true", help="rebuild even if output is current")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--dedupe", action="store_true",
                    help="drop exact and near-duplicate photos (same picture at another size)")
    ap.add_argument("--dupe-distance", type=int, default=3,
                    help="max dHash Hamming distance counted as the same picture (default 3)")
    ap.add_argument("--title", help="manifest title; overwrites an existing manifest.json")
    ap.add_argument("--blurb", help="manifest description shown under the heading")
    ap.add_argument("--alt",   help="alt-text stem; the photo number is appended per image")
    ap.add_argument("--parent", help="name of the section this one sits under, shown above the title")
    args = ap.parse_args()
    if args.watermark_from <= 0:
        args.watermark_from = 10 ** 9

    src = Path(args.src).expanduser().resolve()
    if not src.is_dir():
        return err(f"source folder not found: {src}")

    out_root = Path(args.out).expanduser().resolve() if args.out else src.parent / (src.name + "_BUILD")
    # The derived tree is PRIVATE media. dist/ is the published web root, so
    # writing there would put every client photo on the public site.
    repo_dist = Path(__file__).resolve().parent.parent / "dist"
    if repo_dist in out_root.parents or out_root == repo_dist:
        return err(f"refusing to write inside the public web root: {repo_dist}")

    derived   = out_root / "derived"
    originals = out_root / "originals"

    cats, excluded = [], []
    for d in sorted(p for p in src.iterdir() if p.is_dir() and not p.name.startswith(".")):
        (excluded if is_excluded(d.name) else cats).append(d)
    loose = [p for p in src.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXT | VIDEO_EXT]
    if loose:
        print(f"  NOTE: {len(loose)} file(s) sit directly in {src.name} and were ignored.")
        print("        Media must live in a category subfolder - the folder name becomes")
        print("        the gallery section heading.\n")
    if not cats:
        return err("no category subfolders found. Expected e.g. 01-cut-and-sew/, 02-embroidery/")

    if excluded:
        print(f"  EXCLUDED from the gallery ({len(excluded)}): " + ", ".join(e.name for e in excluded))
        print("  (leading underscore, or a name saying internal / not for clients)\n")
    print(f"  source : {src}")
    print(f"  output : {derived}")
    print(f"  mode   : {'DRY RUN - nothing written' if args.dry_run else 'building'}\n")

    totals = {"img": 0, "vid": 0, "files": 0, "bytes_in": 0, "bytes_out": 0}
    problems: list[str] = []

    for cat in cats:
        slug = slugify(cat.name)
        if slug != cat.name:
            print(f"  [{cat.name}] -> folder slug '{slug}'")
        out_dir = derived / slug
        log: list[str] = []
        n_img = n_vid = 0

        # rglob, not iterdir: the real library splits every section into
        # `Photos/` and `Videos/` subfolders, so a top-level-only scan found
        # ZERO files in all 17 sections. The output stays flat - one folder per
        # section is what pf_categories() scans.
        seen: dict = {}
        _files = [f for f in sorted(cat.rglob("*"))
                  if f.is_file() and not f.name.startswith(".")]

        if args.dedupe:
            _imgs   = [f for f in _files if f.suffix.lower() in IMAGE_EXT]
            _others = [f for f in _files if f.suffix.lower() not in IMAGE_EXT]
            _keep, _exact, _near = drop_duplicates(_imgs, args.dupe_distance)
            for d in _exact:
                log.append(f"      dropped (byte-identical)           {d.name}")
            for d in _near:
                log.append(f"      dropped (same picture, smaller)    {d.name}")
            if _exact or _near:
                log.append(f"      kept {len(_keep)} of {len(_imgs)} photos")
            _files = sorted(_keep + _others)

        for f in _files:
            if not f.is_file() or f.name.startswith("."):
                continue
            ext  = f.suffix.lower()
            stem = slugify(f.stem)
            if not stem:
                problems.append(f"{cat.name}/{f.name}: filename has no usable characters")
                continue
            # Flattening Photos/ and Videos/ into one folder can land two
            # different files on the same output name; the second would
            # silently overwrite the first.
            key = (stem, "vid" if ext in VIDEO_EXT else "img")
            if key in seen:
                problems.append(
                    f"{cat.name}/{f.relative_to(cat)}: output name '{stem}' already taken by "
                    f"{seen[key]} - rename one of them")
                continue
            seen[key] = str(f.relative_to(cat))
            totals["bytes_in"] += f.stat().st_size
            try:
                if ext in UNREADABLE_EXT:
                    problems.append(
                        f"{cat.name}/{f.name}: HEIC/HEIF cannot be read on this machine "
                        "(no pillow-heif, and this ffmpeg has no heif demuxer). "
                        "Export as JPEG, or run: pip install pillow-heif")
                elif ext in IMAGE_EXT:
                    if build_image(f, out_dir, stem, args, log):
                        n_img += 1
                elif ext in VIDEO_EXT:
                    if build_video(f, out_dir, stem, args, log):
                        n_vid += 1
                else:
                    problems.append(f"{cat.name}/{f.name}: unsupported extension {ext}")
                    continue
            except Exception as e:
                problems.append(f"{cat.name}/{f.name}: {e}")
                continue

            if args.with_originals and not args.dry_run and ext not in UNREADABLE_EXT:
                dst = originals / slug / f.name
                dst.parent.mkdir(parents=True, exist_ok=True)
                if args.force or not dst.exists():
                    shutil.copy2(f, dst)

        # manifest.json is COPY. Created once with the derived title and an
        # empty blurb for the owner to fill; never overwritten, so an edited
        # blurb survives every rebuild.
        man = out_dir / "manifest.json"
        if (n_img or n_vid) and not args.dry_run:
            out_dir.mkdir(parents=True, exist_ok=True)
            # Still COPY: an edited blurb survives every rebuild. But an
            # explicit --title/--blurb/--alt/--parent is an instruction, so it
            # overwrites - otherwise a correction could never be applied to a
            # section that already has a manifest.
            _given = {k: v for k, v in (("title", args.title), ("blurb", args.blurb),
                                        ("alt", args.alt), ("parent", args.parent))
                      if v is not None}
            if _given or not man.exists():
                _m = {}
                if man.exists():
                    try:
                        _m = json.loads(man.read_text(encoding="utf-8")) or {}
                    except Exception:
                        _m = {}
                _m.setdefault("title", pretty(slug))
                _m.setdefault("blurb", "")
                _m.update(_given)
                man.write_text(json.dumps(_m, indent=2, ensure_ascii=False) + "\n",
                               encoding="utf-8")
                log.append(f"      manifest.json                      (title: {_m['title']})")

        if n_img or n_vid or log:
            print(f"  {pretty(cat.name)}  [{slug}]  - {n_img} image(s), {n_vid} video(s)")
            for line in log:
                print(line)
            print()
        totals["img"] += n_img
        totals["vid"] += n_vid

    if derived.is_dir():
        for p in derived.rglob("*"):
            if p.is_file():
                totals["files"] += 1
                totals["bytes_out"] += p.stat().st_size

    mb = lambda b: f"{b / 1048576:.1f} MB"
    print("  " + "-" * 62)
    print(f"  {totals['img']} image(s), {totals['vid']} video(s) processed")
    print(f"  {totals['files']} file(s) in the derived tree, {mb(totals['bytes_out'])}"
          f"   (source {mb(totals['bytes_in'])})")

    if problems:
        print(f"\n  {len(problems)} file(s) NOT built:")
        for p in problems:
            print(f"    - {p}")

    if not args.dry_run and totals["files"]:
        print(f"""
  Upload (named docker volume, so it goes via the container):

    scp -r "{derived}" root@209.145.55.76:/tmp/pf-derived
    ssh root@209.145.55.76 "docker exec fabrioza-web mkdir -p /var/data/portfolio \\
      && docker cp /tmp/pf-derived/. fabrioza-web:/var/data/portfolio/derived/ \\
      && docker exec fabrioza-web chown -R www-data:www-data /var/data/portfolio \\
      && rm -rf /tmp/pf-derived"

  Then open https://fabrioza.com/portfolio - a password must be set first at
  /admin/portfolio.php, or nobody can see the gallery.""")
    return 1 if problems else 0


def err(msg: str) -> int:
    print(f"  ERROR: {msg}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
