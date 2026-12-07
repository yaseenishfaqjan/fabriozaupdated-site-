# -*- coding: utf-8 -*-
"""Assemble Greek pages from the LIVE site's own parts.

The header, the CSS and the quote-form tail are sliced out of an existing
page (fabric-library) rather than retyped, so these pages cannot drift from
the rest of the site. Same trap as the two nav files in Storehouse: a second
hand-written copy is a copy that goes stale.

Line endings: fabric-library is LF. We write LF. Check before copying this
pattern to a CRLF page.
"""
import io, pathlib

ROOT  = pathlib.Path(r"C:/Users/PCL/Downloads/fabrioza-deployment-v3")
PARTS = ROOT/".build"/"greek"/"parts"
DIST  = ROOT/"dist"

HEADER = io.open(PARTS/"header.html", encoding="utf-8").read()
STYLE  = io.open(PARTS/"style.html",  encoding="utf-8").read()
TAIL   = io.open(PARTS/"tail.html",   encoding="utf-8").read()

EXTRA_CSS = """
<style>
.g-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:18px;margin:26px 0}
.g-card{background:#fff;border:1px solid #E3E3DF;border-radius:10px;overflow:hidden;display:flex;flex-direction:column}
.g-card img{width:100%;aspect-ratio:4/5;object-fit:cover;background:#EEE;display:block}
.g-card .b{padding:14px 15px 16px}
.g-card h3{font-size:.98rem;margin:0 0 4px;line-height:1.3}
.g-card p{font-size:.82rem;color:#5A5F5C;margin:0}
.g-card .sku{font-size:.7rem;letter-spacing:.06em;color:#5F6663;text-transform:uppercase;margin-bottom:6px}
.g-note{background:#F0F4F1;border-left:3px solid #4A7C59;padding:14px 18px;border-radius:0 6px 6px 0;margin:22px 0;font-size:.92rem}
.g-warn{background:#FBF3E8;border-left:3px solid #B8860B;padding:14px 18px;border-radius:0 6px 6px 0;margin:22px 0;font-size:.92rem}
.g-pill{display:inline-block;background:#EFEFEC;border-radius:20px;padding:4px 12px;font-size:.76rem;margin:0 6px 6px 0;color:#414744}
.g-two{display:grid;grid-template-columns:1fr 1fr;gap:26px;margin:24px 0}
@media(max-width:700px){.g-two{grid-template-columns:1fr}}
</style>
"""

def page(*, slug, title, desc, h1, tag, meta_bits, body, noindex=False,
         schema=None, crumb=None, cta_h=None, cta_p=None, cta_btn=None):
    url = f"https://fabrioza.com/{slug}"
    robots = "noindex, follow" if noindex else "index, follow"
    canon = "" if noindex else f'\n<link rel="canonical" href="{url}">'
    ld = ""
    if schema:
        import json
        ld = '\n<script type="application/ld+json">\n' + json.dumps(schema, indent=1) + '\n</script>'
    metas = "".join(f"<span>{m}</span><span>&middot;</span>" for m in meta_bits)
    metas = metas.rstrip("<span>&middot;</span>") if metas else ""
    metas = "".join(f"<span>{m}</span>" + ("<span>&middot;</span>" if i < len(meta_bits)-1 else "")
                    for i, m in enumerate(meta_bits))
    crumb = crumb or h1
    tail = TAIL
    if cta_h:
        import re
        tail = re.sub(r'<h2>Specify Your Fabric</h2>', f'<h2>{cta_h}</h2>', tail, count=1)
        tail = re.sub(r'<p>Send your design today[^<]*</p>', f'<p>{cta_p}</p>', tail, count=1)
        tail = re.sub(r'<a href="/\?from=/fabric-library#contact" class="btn-primary">[^<]*</a>',
                      f'<a href="/?from=/{slug}#contact" class="btn-primary">{cta_btn}</a>', tail, count=1)
    tail = tail.replace("source_page:'/fabric-library'", f"source_page:'/{slug}'")
    tail = tail.replace("?from=/fabric-library", f"?from=/{slug}")
    tail = tail.replace("/fabric-library", f"/{slug}") if False else tail

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">{canon}
<link rel="icon" type="image/jpeg" href="/images/fabrioza-logo-sm.jpg">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://fabrioza.com/images/fabrioza-logo.jpg">
<meta property="og:site_name" content="FABRIOZA">{ld}
{STYLE}{EXTRA_CSS}<link rel="stylesheet" href="/assets/site-nav.css?v=20261203"><link rel="stylesheet" href="/assets/site-motion.css?v=20261203">  <link rel="stylesheet" href="/assets/typography.css?v=20261207c">
</head>
{HEADER}

<section class="hero">
  <div class="container">
    <div class="category-tag">{tag}</div>
    <h1>{h1}</h1>
    <div class="meta">{metas}</div>
  </div>
</section>

<div class="content">
  <div class="container">
    <div class="breadcrumb"><a href="/">Home</a> &rsaquo; <span>{crumb}</span></div>
{body}
  </div>
</div>

{tail}"""
    d = DIST/slug
    d.mkdir(parents=True, exist_ok=True)
    io.open(d/"index.html","w",encoding="utf-8",newline="").write(html)
    return len(html)
