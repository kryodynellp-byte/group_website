#!/usr/bin/env python3
"""Build the Kryodyne Group static site.

Usage:  python3 build.py            -> writes the finished site to ./public

The main group site lives in src/ (layout.html + pages/). Each microsite
(/unmanned, /ems, /peng) lives in src/sites/<name>/ with its own layout.html,
site.json (menu) and pages/. Each file in a pages/ folder is one page. It starts with a JSON metadata comment:

    <!--meta {"title": "...", "description": "...", "path": "/about/", "nav": "about"} -->

followed by the page's <main> content. The shared header and footer live in
src/layout.html. Everything in static/ is copied into public/ unchanged.
No third-party packages are needed (Python 3.8+).
"""
import json
import re
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
OUT = ROOT / "public"
SITE_URL = "https://kryodyne.com"  # live server redirects www to apex

NAV = [
    ("capabilities", "/capabilities/", "Capabilities"),
    ("industries", "/industries/", "Industries"),
    ("quality", "/quality/", "Quality"),
    ("about", "/about/", "About"),
]


def sites():
    """The main site first, then every microsite in src/sites/."""
    yield SRC / "layout.html", SRC / "pages", NAV
    for d in sorted((SRC / "sites").glob("*/")):
        cfg = json.loads((d / "site.json").read_text(encoding="utf-8"))
        yield d / "layout.html", d / "pages", [tuple(n) for n in cfg["nav"]]

META_RE = re.compile(r"\A\s*<!--meta\s+(\{.*?\})\s*-->\s*", re.S)


def nav_html(active, nav):
    links = []
    for key, href, label in nav:
        cur = ' aria-current="page"' if key == active else ""
        links.append(f'<a href="{href}"{cur}>{label}</a>')
    return "".join(links)


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)
    urls = []
    pages = []
    for layout_file, pages_dir, nav in sites():
        layout = layout_file.read_text(encoding="utf-8")
        pages += [(p, layout, nav) for p in sorted(pages_dir.glob("*.html"))]
    for page, layout, nav in pages:
        text = page.read_text(encoding="utf-8")
        m = META_RE.match(text)
        if not m:
            raise SystemExit(f"{page.name}: missing <!--meta {{...}} --> header")
        meta = json.loads(m.group(1))
        body = text[m.end():]
        path = meta["path"]
        html = layout
        repl = {
            "{{title}}": meta["title"],
            "{{description}}": meta["description"],
            "{{canonical}}": SITE_URL + path,
            "{{nav}}": nav_html(meta.get("nav", ""), nav),
            "{{header_class}}": meta.get("header", ""),
            "{{head_extra}}": meta.get("head_extra", ""),
            "{{content}}": body,
            "{{year}}": str(date.today().year),
        }
        for k, v in repl.items():
            html = html.replace(k, v)
        dest = OUT / (path.strip("/") + "/index.html" if path.strip("/") else "index.html")
        if path.endswith(".html"):
            dest = OUT / path.strip("/")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(html, encoding="utf-8")
        if not meta.get("noindex"):
            urls.append(path)
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sitemap += [f"  <url><loc>{SITE_URL}{u}</loc></url>" for u in urls]
    sitemap.append("</urlset>\n")
    (OUT / "sitemap.xml").write_text("\n".join(sitemap), encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    print(f"Built {len(list(OUT.rglob('*.html')))} pages into {OUT}")


if __name__ == "__main__":
    build()
