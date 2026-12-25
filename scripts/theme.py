"""Shared colors and font helper for the README images."""
import base64
import re
import urllib.parse
import urllib.request
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
C = {"bg": "#0d1117", "line": "#30363d", "fg": "#f0f6fc", "muted": "#8b949e", "accent": "#e3b766"}
UA = {"User-Agent": "Mozilla/5.0 Chrome/130.0 Safari/537.36"}


def fetch(url, headers=UA):
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return r.read()


def font_face(name, family, weight, text):
    """README images can't load web fonts, so inline one. Google returns only the glyphs we ask for."""
    chars = "".join(sorted(set(text)))
    url = f"https://fonts.googleapis.com/css2?family={family}:wght@{weight}&text={urllib.parse.quote(chars)}"
    css = fetch(url).decode()
    m = re.search(r"url\((https:[^)]+)\)", css)
    if not m:
        raise RuntimeError(f"No font file for {family}")
    data = base64.b64encode(fetch(m.group(1))).decode()
    return f"@font-face{{font-family:{name};src:url(data:font/woff2;base64,{data})}}"


def out(name, svg):
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / name).write_text(svg, encoding="utf-8", newline="\n")
    print("wrote", name, f"{len(svg.encode()) / 1024:.0f} KB")
