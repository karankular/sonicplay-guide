"""Builds the SonicPlay guide pages.

Each guide's content lives in _src/<slug>.html with a small header comment
(slug, title, h1, description, crumb). This script wraps it in the shared page
shell and writes <slug>/index.html, plus the sitemap.

GitHub Pages runs Jekyll, which ignores folders starting with "_", so this
folder is never published.

Run from anywhere:  python _src/build.py
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "_src")
SITE = "https://sonicplay.app"
PLAY = "https://play.google.com/store/apps/details?id=com.sonicwave.player"
UPDATED = "2026-12-13"

# Order matters: it is the order of the "More guides" lists.
GUIDES = ["usb-dac-android", "dsd-on-android", "formats"]
# The original explainer is hand-made and stays outside the generator,
# but it is listed alongside the guides.
EXPLAINER = {
    "url": "/bit-perfect.html",
    "title": "Why your DAC shows 48 kHz on Android",
    "blurb": "What bit-perfect means and what Android does to the sound.",
}
BLURBS = {
    "usb-dac-android": "Cables, permission, bit-perfect mode and volume.",
    "dsd-on-android": "Native DSD, DoP or PCM, and playing any song as DSD.",
    "formats": "FLAC, ALAC, APE, WavPack, DSD and hi-res limits.",
}

LOGO = ('<svg viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="16" fill="#1A73E8"/>'
        '<path transform="translate(9 4)" fill="#fff" d="M30 8v22.5c-1.2-.7-2.6-1.1-4.1-1.1-4.3 0-7.8 3.5-7.8 7.8s3.5 '
        '7.8 7.8 7.8 7.8-3.5 7.8-7.8V14h5.2V8z"/></svg>')


def read_guide(slug):
    text = open(os.path.join(SRC, slug + ".html"), encoding="utf-8").read()
    head = re.match(r"\s*<!--(.*?)-->", text, re.S)
    meta = dict(
        (k.strip(), v.strip())
        for k, v in (line.split(":", 1) for line in head.group(1).strip().splitlines())
    )
    meta["body"] = text[head.end():].strip()
    meta["url"] = f"/{slug}/"
    return meta


def related(current, guides):
    items = [EXPLAINER] + [
        {"url": g["url"], "title": g["h1"][0].upper() + g["h1"][1:], "blurb": BLURBS[g["slug"]]}
        for g in guides
    ]
    links = "\n".join(
        f'    <a href="{i["url"]}">{html.escape(i["title"])}<span>{html.escape(i["blurb"])}</span></a>'
        for i in items if i["url"] != current
    )
    return f'<section class="related">\n  <h2>More guides</h2>\n  <div class="related-list">\n{links}\n  </div>\n</section>'


def page(g, guides):
    url = SITE + g["url"]
    title = html.escape(g["title"])
    desc = html.escape(g["description"])
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": g["title"],
                "description": g["description"],
                "url": url,
                "mainEntityOfPage": url,
                "image": SITE + "/og-image.jpg",
                "datePublished": UPDATED,
                "dateModified": UPDATED,
                "inLanguage": "en",
                "author": {"@type": "Person", "name": "Karan Kular"},
                "publisher": {"@type": "Organization", "name": "SonicPlay", "url": SITE + "/",
                              "logo": {"@type": "ImageObject", "url": SITE + "/icon-512.png"}},
                "about": {"@id": SITE + "/#app"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "SonicPlay", "item": SITE + "/"},
                    {"@type": "ListItem", "position": 2, "name": g["crumb"], "item": url},
                ],
            },
        ],
    }
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="SonicPlay">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{SITE}/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="SonicPlay: Hear the file, not the phone. A USB DAC display showing 44.1 kHz.">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{SITE}/og-image.jpg">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#1A73E8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,700;12..96,800&family=Instrument+Sans:wght@400;500;600&family=JetBrains+Mono:wght@500;700&display=swap">
<link rel="stylesheet" href="/guide.css">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1)}
</script>
</head>
<body>
<header class="top">
  <div class="in">
    <a class="brand" href="/" aria-label="SonicPlay home">{LOGO}SonicPlay</a>
    <nav aria-label="Site">
      <a href="/#features">Features</a>
      <a href="/#guides">Guides</a>
      <a href="/#reviews">Reviews</a>
    </nav>
    <a class="btn" href="{PLAY}">Get the app</a>
  </div>
</header>
<main class="article">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">SonicPlay</a><span aria-hidden="true">/</span><span>{html.escape(g["crumb"])}</span></nav>
  <h1>{html.escape(g["h1"])}</h1>
  <p class="meta">Updated December 2026 &middot; by Karan Kular, developer of SonicPlay</p>
{g["body"]}

<section class="cta">
  <h2>Try it with your own DAC</h2>
  <p>SonicPlay is free on Google Play for Android 10 and newer. No ads, no account.</p>
  <a class="btn" href="{PLAY}">Get it on Google Play</a>
</section>

{related(g["url"], guides)}
</main>
<footer>
  <div class="in">
    <span>SonicPlay &middot; made by Karan Kular</span>
    <span><a href="/">Home</a> &nbsp;&middot;&nbsp; <a href="mailto:kbkular.inf@gmail.com">Contact</a> &nbsp;&middot;&nbsp; <a href="{PLAY}">Google Play</a></span>
  </div>
</footer>
</body>
</html>
"""


def main():
    guides = []
    for slug in GUIDES:
        g = read_guide(slug)
        assert g["slug"] == slug, slug
        guides.append(g)
    for g in guides:
        out_dir = os.path.join(ROOT, g["slug"])
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8", newline="\n") as f:
            f.write(page(g, guides))
    urls = ["/", EXPLAINER["url"]] + [g["url"] for g in guides]
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sitemap += [f"  <url><loc>{SITE}{u}</loc><lastmod>{UPDATED}</lastmod></url>" for u in urls]
    sitemap.append("</urlset>")
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(sitemap) + "\n")
    print("built:", ", ".join(g["url"] for g in guides))


if __name__ == "__main__":
    main()
