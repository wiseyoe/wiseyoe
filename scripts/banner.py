"""Draws assets/banner.svg: Michelangelo's The Creation of Adam in colored ASCII
over the original Sistine Chapel fresco plaster background.

Source: Michelangelo, The Creation of Adam (c. 1512), Sistine Chapel. Public domain, via Wikimedia Commons.
Run: python scripts/banner.py   (needs numpy, pillow, scipy and internet for the font)
"""
import base64
import io
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from theme import C, font_face, out

SRC = Path(__file__).with_name("adam.jpg")
RAMP = " .,:;i1tfLCG08@"           # sparse -> dense; bright paint gets the dense glyphs
COLS = 250                         # characters per row (full-bleed edge-to-edge)
VW, X0, ART_W = 1000, 0, 1000      # full-width viewBox, zero side margins
CW = ART_W / COLS                  # cell width (4.0)
CH = CW * 1.6                      # cell height (6.4)
Y0 = 0                             # true edge-to-edge top-to-bottom framing
PALETTE = 28                       # number of fill colors

# Trim the tiny gilded architectural border on the outer edges of the Wikimedia scan
raw = Image.open(SRC).convert("RGB")
rw, rh = raw.size
img = raw.crop((int(rw * 0.015), int(rh * 0.022), int(rw * 0.982), int(rh * 0.985)))

ROWS = round(ART_W * img.height / img.width / CH)
ART_H = ROWS * CH
VH = round(ART_H)                  # exact full-bleed canvas, zero empty top/bottom bars

# ---- 1. Separate the figures from the Sistine Chapel plaster background --------------------------
w = 1000
small = img.resize((w, round(img.height * w / img.width)), Image.LANCZOS)
a = np.asarray(small, float) / 255
hsv = np.asarray(small.convert("HSV"), float) / 255
H, W = a.shape[:2]

plaster1 = a[15:55, 290:430].reshape(-1, 3).mean(0)
plaster2 = a[int(H * 0.56):int(H * 0.66), int(W * 0.37):int(W * 0.43)].reshape(-1, 3).mean(0)
plaster3 = a[int(H * 0.48):int(H * 0.54), int(W * 0.29):int(W * 0.33)].reshape(-1, 3).mean(0)
d1 = np.sqrt(((a - plaster1) ** 2).sum(-1))
d2 = np.sqrt(((a - plaster2) ** 2).sum(-1))
d3 = np.sqrt(((a - plaster3) ** 2).sum(-1))
rg_diff = a[..., 0] - a[..., 1]

yy, xx = np.mgrid[0:H, 0:W]
hands_zone = (
    ((xx > W * 0.365) & (xx < W * 0.50) & (yy > H * 0.36) & (yy < H * 0.55))
    | ((xx > W * 0.28) & (xx <= W * 0.372) & (yy > H * 0.37) & (yy < H * 0.485))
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

# High-res split of Adam vs God & exact fingertip midpoint for the golden spark
hlab, hn = ndi.label(fg)
god_hi = np.zeros_like(fg)
for i in range(1, hn + 1):
    xs = np.nonzero(hlab == i)[1]
    if xs.mean() > W * 0.45:
        god_hi |= hlab == i
adam_hi = fg & ~god_hi

# Auto-locate midpoint between Adam's and God's outstretched fingertips
ay, ax = np.nonzero(adam_hi & (yy > H * 0.39) & (yy < H * 0.52))
gy_pts, gx_pts = np.nonzero(god_hi & (yy > H * 0.39) & (yy < H * 0.52))
adam_tip_x = ax.max()
adam_tip_y = ay[ax == adam_tip_x].mean()
god_tip_x = gx_pts.min()
god_tip_y = gy_pts[gx_pts == god_tip_x].mean()
gx = X0 + ((adam_tip_x + god_tip_x) / 2 / W) * ART_W
gy = Y0 + ((adam_tip_y + god_tip_y) / 2 / H) * ART_H


def to_webp_b64(pil_img, quality=74):
    buf = io.BytesIO()
    pil_img.save(buf, format="WEBP", quality=quality, method=6)
    return base64.b64encode(buf.getvalue()).decode()


# ---- 2. Build the full-bleed Sistine Chapel fresco plaster background ----------------------------
# Keep the authentic plaster & cracks outside the figures; smoothly inpaint behind the figures
# so drifting figures never reveal dark halos or double edges.
inpaint_mask = ndi.binary_dilation(fg, iterations=4)
_, nearest = ndi.distance_transform_edt(inpaint_mask, return_indices=True)
plaster_filled = a[nearest[0], nearest[1]]
smooth_fill = np.stack([ndi.gaussian_filter(plaster_filled[..., ch], 8) for ch in range(3)], axis=-1)
blend = ndi.gaussian_filter(inpaint_mask.astype(float), 3)
bg_fresco = a * (1 - blend[..., None]) + smooth_fill * blend[..., None]

# Subtly mood-grade the plaster for dark mode (keeps authentic warm fresco tones & cracks)
bg_graded = np.clip((bg_fresco ** 1.12) * np.array([0.85, 0.82, 0.77]), 0, 1)
bg_webp = to_webp_b64(
    Image.fromarray((bg_graded * 255).astype(np.uint8)).resize((VW, VH), Image.LANCZOS),
    quality=74,
)


def make_silhouette(mask_hi):
    """Soft dark backing behind ASCII figures (moves with them, keeps ASCII crisp on plaster)."""
    alpha = ndi.gaussian_filter(ndi.binary_dilation(mask_hi, iterations=3).astype(float), 4.5)
    alpha = np.clip(alpha * 1.18, 0, 1) * 0.85
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgba[..., 0] = 13
    rgba[..., 1] = 17
    rgba[..., 2] = 23
    rgba[..., 3] = (alpha * 255).astype(np.uint8)
    return to_webp_b64(Image.fromarray(rgba, "RGBA").resize((W // 2, H // 2), Image.LANCZOS), quality=75)


adam_sil_webp = make_silhouette(adam_hi)
god_sil_webp = make_silhouette(god_hi)

# ---- 3. Sample each character cell for full-bleed ASCII ------------------------------------------
fg_grid = np.asarray(Image.fromarray((fg * 255).astype(np.uint8)).resize((COLS, ROWS), Image.BOX), float) / 255
ry, rx = np.mgrid[0:ROWS, 0:COLS]
hands_cells = (rx > COLS * 0.32) & (rx < COLS * 0.48) & (ry > ROWS * 0.39) & (ry < ROWS * 0.52)
mask = np.where(hands_cells, fg_grid > 0.32, fg_grid > 0.45)

cells = np.asarray(img.resize((COLS, ROWS), Image.BOX), float) / 255
lum = cells @ [0.2126, 0.7152, 0.0722]
lum = lum + 0.75 * (lum - ndi.gaussian_filter(lum, 1.5))          # unsharp: keeps faces and fingers legible
lo, hi = np.percentile(lum[mask], [3, 99])
level = np.clip((lum - lo) / (hi - lo), 0, 1) ** 0.86
idx = np.where(mask, 1 + np.round(level * (len(RAMP) - 2)).astype(int), 0)

hsvc = np.asarray(Image.fromarray((cells * 255).astype(np.uint8)).convert("HSV"), float)
hsvc[..., 1] = np.clip(hsvc[..., 1] * 1.24, 0, 255)
hsvc[..., 2] = 104 + hsvc[..., 2] * 0.59                          # vibrant paint tones on dark backing
lifted = Image.fromarray(hsvc.astype(np.uint8), "HSV").convert("RGB")
fgpix = np.asarray(lifted)[mask][None]
q = Image.fromarray(fgpix).quantize(PALETTE, method=Image.Quantize.MEDIANCUT)
pal = np.array(q.getpalette()[: PALETTE * 3]).reshape(-1, 3)
color = np.full((ROWS, COLS), -1)
color[mask] = np.asarray(q)[0]

# Split ASCII cells into Adam vs God
glab, gn = ndi.label(mask)
god = np.zeros_like(mask)
for i in range(1, gn + 1):
    cs = np.nonzero(glab == i)[1]
    if cs.mean() > COLS * 0.45:
        god |= glab == i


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


font = font_face("A", "JetBrains+Mono", 700, RAMP.strip())
fills = "".join(f".c{k}{{fill:#{r:02x}{g:02x}{b:02x}}}" for k, (r, g, b) in enumerate(pal))
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}" role="img" aria-label="The Creation of Adam by Michelangelo, drawn in colored ASCII characters against the Sistine Chapel fresco plaster background">
<!-- Michelangelo, The Creation of Adam (c. 1512). Public domain, via Wikimedia Commons. Generated by scripts/banner.py -->
<defs>
<radialGradient id="glow" gradientUnits="userSpaceOnUse" cx="{gx:.1f}" cy="{gy:.1f}" r="145"><stop stop-color="#fff9e6" stop-opacity=".95"/><stop offset=".14" stop-color="#ffd98a" stop-opacity=".62"/><stop offset=".48" stop-color="#e3a13f" stop-opacity=".22"/><stop offset="1" stop-color="#e3a13f" stop-opacity="0"/></radialGradient>
<linearGradient id="dusk" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".96"/><stop offset=".68" stop-color="#fff" stop-opacity=".92"/><stop offset=".9" stop-color="#fff" stop-opacity=".42"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="d"><rect width="{VW}" height="{VH}" fill="url(#dusk)"/></mask>
<linearGradient id="edgefade" x2="0" y2="1"><stop stop-color="#fff"/><stop offset=".88" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="ef"><rect width="{VW}" height="{VH}" fill="url(#edgefade)"/></mask>
<clipPath id="r"><path d="M0 14A14 14 0 0 1 14 0H{VW - 14}A14 14 0 0 1 {VW} 14V{VH}H0Z"/></clipPath>
</defs>
<style>
{font}
text{{font:700 7px A,ui-monospace,Consolas,monospace}}
{fills}
.god{{animation:god 6s ease-in-out infinite}}@keyframes god{{50%{{transform:translateX(-4px)}}}}
.adam{{animation:adam 6s ease-in-out infinite}}@keyframes adam{{50%{{transform:translateX(2px)}}}}
.glow{{transform-box:view-box;transform-origin:{gx:.1f}px {gy:.1f}px;opacity:.6;animation:glow 6s ease-in-out infinite}}@keyframes glow{{50%{{opacity:1;transform:scale(1.3)}}}}
@media (prefers-reduced-motion:reduce){{.god,.adam,.glow{{animation:none}}}}
</style>
<path d="M0 14A14 14 0 0 1 14 0H{VW - 14}A14 14 0 0 1 {VW} 14V{VH}H0Z" fill="{C['bg']}"/>
<image clip-path="url(#r)" mask="url(#d)" width="{VW}" height="{VH}" preserveAspectRatio="none" href="data:image/webp;base64,{bg_webp}"/>
<g clip-path="url(#r)" mask="url(#ef)">
<g class="adam">
<image x="{X0}" y="{Y0}" width="{ART_W}" height="{ART_H:.1f}" preserveAspectRatio="none" href="data:image/webp;base64,{adam_sil_webp}"/>
{layer(mask & ~god)}
</g>
<g class="god">
<image x="{X0}" y="{Y0}" width="{ART_W}" height="{ART_H:.1f}" preserveAspectRatio="none" href="data:image/webp;base64,{god_sil_webp}"/>
{layer(god)}
</g>
<circle class="glow" cx="{gx:.1f}" cy="{gy:.1f}" r="145" fill="url(#glow)"/>
</g>
</svg>
'''
out("banner.svg", svg)
print(f"{COLS}x{ROWS} cells, {int(mask.sum())} drawn, viewBox 0 0 {VW} {VH}, spark=({gx:.1f}, {gy:.1f})")
