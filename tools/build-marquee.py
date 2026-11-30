# -*- coding: utf-8 -*-
"""Inject the capability marquee - the scrolling black strip.

    python -I tools/build-marquee.py            # dry run
    python -I tools/build-marquee.py --apply

Placement. The homepage is a React app in <div id="root"> with hand-written
static sections AFTER it (the custom-fabric section, the duty guarantee, the
trust line, the language bar, the policy footer). Anything placed INSIDE the
root is wiped the moment React hydrates, so the strip goes immediately after
the root's closing tag: visually it lands under the product collections and
above the custom-fabric section, which is where a capability bar belongs.

Every item links to a page that EXISTS. The list was checked against the
directories in dist/ before being written here, not taken from the site this
was modelled on - copying someone else's service list would advertise
processes we may not run, and link to pages we do not have. A side effect
worth having: these twelve service pages each gain an inbound link from the
most-visited page on the site.

As with build-footer.py and build-popup.py: the block is injected as a SINGLE
LINE with no newline of its own, so no file's line endings change and no diff
balloons. Sentinel-wrapped, so a re-run replaces rather than stacks.
"""
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
DIST = REPO / "dist"
APPLY = "--apply" in sys.argv

OPEN, CLOSE = "<!--fab-marquee-->", "<!--/fab-marquee-->"

# Bump when fab-marquee.js changes: dist/assets is served immutable for a year.
SCRIPT = '<script src="/assets/fab-marquee.js?v=20261130" defer></script>'
SCRIPT_MARK = "/assets/fab-marquee.js"

# label -> href. Every href is verified to exist in dist/ by main().
ITEMS = [
    ("Teamwear",       "/custom-teamwear/"),
    ("Private Label",  "/private-label-clothing-manufacturer/"),
    ("Sublimation",    "/sublimation-printing/"),
    ("Embroidery",     "/embroidery-digitizing/"),
    ("Puff Print",     "/puff-print-streetwear/"),
    ("Custom Patches", "/custom-patches/"),
    ("Cut &amp; Sew",  "/cut-and-sew-manufacturer/"),
    ("Streetwear",     "/streetwear-manufacturer/"),
    ("Activewear",     "/activewear-manufacturer/"),
    ("Custom Fabric",  "/custom-fabric-development/"),
    ("Kit Designer",   "/team-designer/"),
    ("Sportswear",     "/sportswear-catalog/"),
]

# Inline so it needs no extra request and cannot 404. Brand green on black.
SEP = ('<span class="fab-mq__sep" aria-hidden="true">'
       '<svg width="14" height="14" viewBox="0 0 14 14" fill="none">'
       '<path d="M7 0.8 13.2 7 7 13.2 0.8 7Z" stroke="#4A7C59" '
       'stroke-width="1.6" stroke-linejoin="round"/></svg></span>')


def one_set(hidden):
    """One pass of the item list. The duplicate is aria-hidden so a screen
    reader does not read twelve links twice."""
    attr = ' aria-hidden="true"' if hidden else ""
    links = "".join(
        f'<a href="{href}">{label}</a>{SEP}' for label, href in ITEMS)
    return f'<div class="fab-mq__set"{attr}>{links}</div>'


def block():
    return (OPEN
            + '<div class="fab-mq" role="complementary" '
              'aria-label="What we manufacture">'
            + '<div class="fab-mq__track">'
            + one_set(False) + one_set(True)
            + '</div></div>'
            + CLOSE)


def root_end(h):
    """Index just past the </div> that closes <div id="root">.

    Counted by walking the tags rather than taking the first </div>, because
    the server-rendered hero inside the root contains several nested divs and
    the naive answer puts the strip in the middle of the hero.
    """
    i = h.find('<div id="root"')
    if i < 0:
        return -1
    depth = 0
    for m in re.finditer(r"<div\b[^>]*>|</div>", h[i:]):
        depth += 1 if m.group(0).startswith("<div") else -1
        if depth == 0:
            return i + m.end()
    return -1


def main():
    print(f"mode: {'APPLY' if APPLY else 'DRY RUN'}\n")

    missing = [h for _, h in ITEMS
               if not (DIST / h.strip("/") / "index.html").exists()]
    if missing:
        sys.exit("FATAL: these marquee targets do not exist:\n  "
                 + "\n  ".join(missing))
    print(f"all {len(ITEMS)} link targets exist\n")

    p = DIST / "index.html"
    raw = p.read_bytes()
    crlf = raw.count(b"\r\n")
    h = raw.decode("utf-8")

    if OPEN in h:
        a, b = h.index(OPEN), h.index(CLOSE) + len(CLOSE)
        out_s = h[:a] + block() + h[b:]
        action = "REPLACED"
    else:
        i = root_end(h)
        if i < 0:
            sys.exit("FATAL: could not find the end of <div id=\"root\">.")
        out_s = h[:i] + block() + h[i:]
        action = "ADDED"

    # The strip ships in the document where it can legally go (after the
    # React root). This script moves it under the hero once React mounts -
    # see dist/assets/fab-marquee.js for why that cannot be done statically.
    if SCRIPT_MARK not in out_s:
        k = out_s.rfind("</body>")
        if k < 0:
            sys.exit("FATAL: no </body> to attach the marquee script to.")
        out_s = out_s[:k] + SCRIPT + out_s[k:]

    out = out_s.encode("utf-8")
    if out.count(b"\r\n") != crlf:
        sys.exit("FATAL: index.html line endings changed. Refusing to write.")
    if out_s.count(SCRIPT_MARK) != 1:
        sys.exit("FATAL: marquee script tag count wrong.")
    if out_s.count('<div id="root"') != 1:
        sys.exit("FATAL: root div count changed.")
    if out_s.count(OPEN) != 1 or out_s.count(CLOSE) != 1:
        sys.exit("FATAL: sentinel count wrong.")

    if APPLY:
        p.write_bytes(out)
    print(f"  {action}  /index.html  ({len(out) - len(raw):+d} bytes, "
          f"{len(ITEMS)} items x2)")
    if not APPLY:
        print("\nDry run. Re-run with --apply to write.")


main()
