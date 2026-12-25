"""Builds assets/typing.svg, assets/stack.svg and assets/link-*.svg.

Run: python scripts/icons.py   (needs internet for Google Fonts and Simple Icons)
Logos come from Simple Icons (CC0).
"""
import re

from theme import C, fetch, font_face, out

TAGLINE = "doing better"
STACK = [  # (Simple Icons slug, label, tile color, optional logo color)
    ("go", "Go", "#00a0c6", "#fff"),
    ("python", "Python", "#3776ab", "#fff"),
    ("openjdk", "Java", "#e76f00", "#fff"),
    ("springboot", "Spring Boot", "#5a9e32", "#fff"),
    ("javascript", "JavaScript", "#f7df1e", "#1b1b1b"),
    ("react", "React", "#20232a", "#61dafb"),
    ("vite", "Vite", "#646cff", "#fff"),
    ("tensorflow", "TensorFlow", "#ff6f00", "#fff"),
    ("scikitlearn", "Scikit-Learn", "#f7931e", "#fff"),
    ("streamlit", "Streamlit", "#ff4b4b", "#fff"),
    ("mysql", "MySQL", "#4479a1", "#fff"),
    ("c", "C", "#00599c", "#fff"),
    ("unity", "Unity", "#222c37", "#fff"),
    ("git", "Git", "#f05032", "#fff"),
]
LINKS = {
    "github": (
        "#24292f",
        '<path d="M9 19c-4.5 1.5-4.5-2.5-6-3m12 6v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12.3 12.3 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V22"/>',
    ),
    "linkedin": (
        "#0a66c2",
        '<path d="M5.5 10v9M10.5 19v-9M10.5 14c0-5 8-5 8 0v5"/><path d="M5.5 5.5h0" stroke-width="3"/>',
    ),
    "portfolio": (
        "#c88a2e",
        '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c5 5 5 13 0 18M12 3c-5 5-5 13 0 18"/>',
    ),
    "email": (
        "#0f8f7f",
        '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M3.5 7.5L12 13.5l8.5-6"/>',
    ),
}

# ---- Typing SVG ("doing better") -----------------------------------------------------------------
mono = font_face("M", "JetBrains+Mono", 500, TAGLINE)
ADV = 18
n = len(TAGLINE)
w = n * ADV
x0 = (700 - w) / 2
out(
    "typing.svg",
    f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 60" role="img" aria-label="{TAGLINE}">
<style>
{mono}
text{{font:500 30px M,ui-monospace,Consolas,monospace;fill:{C["muted"]}}}
.r{{animation:type 6s infinite}}
@keyframes type{{
  0%,6%{{width:0;animation-timing-function:steps({n})}}
  34%,78%{{width:{w}px;animation-timing-function:steps({n})}}
  94%,100%{{width:0}}
}}
.cur{{fill:{C["accent"]};animation:move 6s infinite,blink 1s step-end infinite}}
@keyframes move{{
  0%,6%{{transform:translateX(0);animation-timing-function:steps({n})}}
  34%,78%{{transform:translateX({w}px);animation-timing-function:steps({n})}}
  94%,100%{{transform:translateX(0)}}
}}
@keyframes blink{{0%,50%{{opacity:1}}50.01%,100%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.r,.cur{{animation:none!important}}.r{{width:{w}px}}.cur{{display:none}}}}
</style>
<clipPath id="c"><rect class="r" x="{x0:.0f}" y="0" width="{w}" height="60"/></clipPath>
<text x="{x0:.0f}" y="40" clip-path="url(#c)">{TAGLINE}</text>
<rect class="cur" x="{x0 + 3:.0f}" y="14" width="3" height="32" rx="1.5"/>
</svg>''',
)

# ---- Tech Stack SVG (two rows of 7 labelled tiles) -----------------------------------------------
sans = font_face("S", "Bricolage+Grotesque", 600, "".join(s[1] for s in STACK))
tiles = []
for i, (slug, label, bg, fg) in enumerate(STACK):
    svg_txt = fetch(f"https://cdn.jsdelivr.net/npm/simple-icons@15/icons/{slug}.svg").decode()
    m = re.search(r' d="([^"]+)"', svg_txt)
    if not m:
        raise RuntimeError(f"No path in icon {slug}")
    x = 16 + (i % 7) * 140
    y = 8 + (i // 7) * 146
    tiles.append(
        f'<g transform="translate({x + 21} {y})">'
        f'<rect width="86" height="86" rx="21" fill="{bg}"/>'
        f'<path transform="translate(19 19) scale(2)" fill="{fg}" d="{m.group(1)}"/>'
        f'<text x="43" y="114">{label}</text></g>'
    )

out(
    "stack.svg",
    f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 282" role="img" aria-label="{", ".join(s[1] for s in STACK)}">
<style>{sans}text{{font:600 19px S,system-ui,sans-serif;fill:{C["muted"]};text-anchor:middle}}</style>
{chr(10).join(tiles)}
</svg>''',
)

# ---- Link buttons --------------------------------------------------------------------------------
for name, (bg, icon) in LINKS.items():
    out(
        f"link-{name}.svg",
        f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 86 86" role="img" aria-label="{name}">
<rect width="86" height="86" rx="21" fill="{bg}"/>
<g transform="translate(17 17) scale(2.17)" fill="none" stroke="#fff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{icon}</g>
</svg>''',
    )
