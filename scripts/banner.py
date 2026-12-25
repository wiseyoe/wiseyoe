"""Draws assets/banner.svg: Michelangelo's The Creation of Adam in colored ASCII.

Source: Michelangelo, The Creation of Adam (c. 1512), Sistine Chapel. Public domain, via Wikimedia Commons.
Run: python scripts/banner.py   (needs numpy, pillow, scipy and internet for the font)
"""
import random
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from theme import C, font_face, out

SRC = Path(__file__).with_name("adam.jpg")
RAMP = " .,:;i1tfLCG08@"           # sparse -> dense; bright paint gets the dense glyphs
COLS = 240                         # characters per row
VW, X0, ART_W = 1000, 20, 960      # viewBox width, art left edge, art width
CW = ART_W / COLS                  # cell width
CH = CW * 1.6                      # cell height (monospace glyphs are ~0.6em wide)
Y0 = 34
PALETTE = 28                       # number of fill colors
GAP = (0.3785, 0.454)              # midpoint between Adam's and God's index fingertips

img = Image.open(SRC).convert("RGB")
ROWS = round(ART_W * img.height / img.width / CH)
ART_H = ROWS * CH
VH = round(Y0 + ART_H + 30)

# ---- 1. Separate the figures from the plaster ceiling --------------------------------------------
w = 1000
small = img.resize((w, round(img.height * w / img.width)), Image.LANCZOS)
a = np.asarray(small, float) / 255
hsv = np.asarray(small.convert("HSV"), float) / 255
H, W = a.shape[:2]

plaster1 = a[20:60, 300:440].reshape(-1, 3).mean(0)
plaster2 = a[int(H * 0.56):int(H * 0.66), int(W * 0.38):int(W * 0.44)].reshape(-1, 3).mean(0)
plaster3 = a[int(H * 0.48):int(H * 0.54), int(W * 0.30):int(W * 0.34)].reshape(-1, 3).mean(0)
d1 = np.sqrt(((a - plaster1) ** 2).sum(-1))
d2 = np.sqrt(((a - plaster2) ** 2).sum(-1))
d3 = np.sqrt(((a - plaster3) ** 2).sum(-1))
rg_diff = a[..., 0] - a[..., 1]

yy, xx = np.mgrid[0:H, 0:W]
hands_zone = (
    ((xx > W * 0.372) & (xx < W * 0.50) & (yy > H * 0.37) & (yy < H * 0.55))
    | ((xx > W * 0.29) & (xx <= W * 0.378) & (yy > H * 0.38) & (yy < H * 0.485))
)

bg_normal = (d1 < 0.145) | (d3 < 0.095) | ((hsv[..., 1] < 0.19) & (hsv[..., 2] > 0.72))
# Skin highlights are warmer (higher R-G) than plaster; keep hands & fingers sharp
bg_hands = ((d1 < 0.14) | (d2 < 0.13) | (d3 < 0.085) | ((hsv[..., 1] < 0.18) & (hsv[..., 2] > 0.72))) & (rg_diff < 0.062)
bg = np.where(hands_zone, bg_hands, bg_normal)

bg = ndi.binary_opening(bg, iterations=1)
lab, n = ndi.label(bg)
sizes = ndi.sum(bg, lab, range(n + 1))
edge = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1])
bg = np.isin(lab, [i for i in range(1, n + 1) if i in edge or sizes[i] > 1600])
fg = ndi.binary_fill_holes(~bg)            # God's pale robe is enclosed by figures, so it stays
lab, n = ndi.label(fg)
sizes = ndi.sum(fg, lab, range(n + 1))
fg = np.isin(lab, [i for i in range(1, n + 1) if sizes[i] > fg.size * 0.004])
fg[: int(H * 0.06), int(W * 0.93):] = False   # gilded frame corners
fg[int(H * 0.9):, : int(W * 0.04)] = False

# Preserve slender fingertips cleanly when downsampling to character grid
fg_grid = np.asarray(Image.fromarray((fg * 255).astype(np.uint8)).resize((COLS, ROWS), Image.BOX), float) / 255
ry, rx = np.mgrid[0:ROWS, 0:COLS]
hands_cells = (rx > COLS * 0.33) & (rx < COLS * 0.48) & (ry > ROWS * 0.40) & (ry < ROWS * 0.52)
mask = np.where(hands_cells, fg_grid > 0.32, fg_grid > 0.45)

# ---- 2. Sample each character cell ---------------------------------------------------------------
cells = np.asarray(img.resize((COLS, ROWS), Image.BOX), float) / 255
lum = cells @ [0.2126, 0.7152, 0.0722]
lum = lum + 0.75 * (lum - ndi.gaussian_filter(lum, 1.5))          # unsharp: keeps faces and fingers legible
lo, hi = np.percentile(lum[mask], [3, 99])
level = np.clip((lum - lo) / (hi - lo), 0, 1) ** 0.88
idx = np.where(mask, 1 + np.round(level * (len(RAMP) - 2)).astype(int), 0)

hsvc = np.asarray(Image.fromarray((cells * 255).astype(np.uint8)).convert("HSV"), float)
hsvc[..., 1] = np.clip(hsvc[..., 1] * 1.22, 0, 255)
hsvc[..., 2] = 92 + hsvc[..., 2] * 0.64                           # lift dark paint so it reads on #0d1117
lifted = Image.fromarray(hsvc.astype(np.uint8), "HSV").convert("RGB")
fgpix = np.asarray(lifted)[mask][None]
q = Image.fromarray(fgpix).quantize(PALETTE, method=Image.Quantize.MEDIANCUT)
pal = np.array(q.getpalette()[: PALETTE * 3]).reshape(-1, 3)
color = np.full((ROWS, COLS), -1)
color[mask] = np.asarray(q)[0]

# ---- 3. Split Adam from God so they can drift toward each other ---------------------------------
glab, gn = ndi.label(mask)
god = np.zeros_like(mask)
for i in range(1, gn + 1):
    cs = np.nonzero(glab == i)[1]
    if cs.mean() > COLS * 0.45:
        god |= glab == i
gx, gy = X0 + GAP[0] * ART_W, Y0 + GAP[1] * ART_H


def layer(sel):
    """Emit one <text> per row with contiguous same-color <tspan>s (no internal spaces)."""
    rows = []
    for r in range(ROWS):
        y = Y0 + (r + 1) * CH - CH * 0.22
        spans = []
        c = 0
        while c < COLS:
            if not (sel[r, c] and idx[r, c] > 0):
                c += 1
                continue
            k = color[r, c]
            c0 = c
            chars = []
            while c < COLS and sel[r, c] and idx[r, c] > 0 and color[r, c] == k:
                chars.append(RAMP[idx[r, c]])
                c += 1
            s = "".join(chars)
            tl = f' textLength="{len(s) * CW:.1f}"' if len(s) > 1 else ""
            spans.append(f'<tspan class="c{k}" x="{X0 + c0 * CW:.1f}"{tl}>{s}</tspan>')
        if spans:
            rows.append(f'<text y="{y:.1f}">{"".join(spans)}</text>')
    return "".join(rows)


random.seed(7)
stars = []
dilated = ndi.binary_dilation(mask, iterations=3)
for _ in range(110):
    x, y = random.uniform(10, VW - 10), random.uniform(8, VH - 8)
    c, r = int((x - X0) / CW), int((y - Y0) / CH)
    if 0 <= c < COLS and 0 <= r < ROWS and dilated[r, c]:
        continue
    tw = ' class="tw"' if random.random() < 0.25 else ""
    stars.append(
        f'<circle{tw} cx="{x:.0f}" cy="{y:.0f}" r="{random.choice([0.6, 0.8, 1, 1.3])}" '
        f'fill="#fff" opacity="{random.uniform(0.15, 0.55):.2f}" '
        f'style="animation-delay:{random.uniform(0, 5):.1f}s"/>'
    )

font = font_face("A", "JetBrains+Mono", 700, RAMP.strip())
fills = "".join(f".c{k}{{fill:#{r:02x}{g:02x}{b:02x}}}" for k, (r, g, b) in enumerate(pal))
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}" role="img" aria-label="The Creation of Adam by Michelangelo, drawn in colored ASCII characters: God reaches out to Adam, their fingers almost touching, with a soft golden light between them">
<!-- Michelangelo, The Creation of Adam (c. 1512). Public domain, via Wikimedia Commons. Generated by scripts/banner.py -->
<defs>
<radialGradient id="glow" gradientUnits="userSpaceOnUse" cx="{gx:.1f}" cy="{gy:.1f}" r="130"><stop stop-color="#fff8e1" stop-opacity=".95"/><stop offset=".1" stop-color="#ffd98a" stop-opacity=".6"/><stop offset=".42" stop-color="#e3a13f" stop-opacity=".18"/><stop offset="1" stop-color="#e3a13f" stop-opacity="0"/></radialGradient>
<radialGradient id="halo" gradientUnits="userSpaceOnUse" cx="{gx:.1f}" cy="{gy:.1f}" r="560"><stop stop-color="#2a2312"/><stop offset=".6" stop-color="{C['bg']}" stop-opacity="0"/></radialGradient>
</defs>
<style>
{font}
text{{font:700 7px A,ui-monospace,Consolas,monospace}}
{fills}
.god{{animation:god 6s ease-in-out infinite}}@keyframes god{{50%{{transform:translateX(-4px)}}}}
.adam{{animation:adam 6s ease-in-out infinite}}@keyframes adam{{50%{{transform:translateX(2px)}}}}
.glow{{transform-box:view-box;transform-origin:{gx:.1f}px {gy:.1f}px;opacity:.55;animation:glow 6s ease-in-out infinite}}@keyframes glow{{50%{{opacity:1;transform:scale(1.35)}}}}
.tw{{animation:tw 4s ease-in-out infinite}}@keyframes tw{{50%{{opacity:.05}}}}
@media (prefers-reduced-motion:reduce){{.god,.adam,.glow,.tw{{animation:none}}}}
</style>
<rect width="{VW}" height="{VH}" rx="14" fill="{C['bg']}"/>
<rect width="{VW}" height="{VH}" rx="14" fill="url(#halo)"/>
<g>{"".join(stars)}</g>
<circle class="glow" cx="{gx:.1f}" cy="{gy:.1f}" r="130" fill="url(#glow)"/>
<g class="adam">{layer(mask & ~god)}</g>
<g class="god">{layer(god)}</g>
</svg>
'''
out("banner.svg", svg)
print(f"{COLS}x{ROWS} cells, {int(mask.sum())} drawn, god cells {int(god.sum())}, adam cells {int((mask & ~god).sum())}")
