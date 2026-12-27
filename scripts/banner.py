"""Draws assets/banner.svg: Michelangelo's The Creation of Adam in luminous ASCII
floating over Vincent van Gogh's animated The Starry Night sky.

Sources (public domain, via Wikimedia Commons):
- Foreground: Michelangelo, The Creation of Adam (c. 1512), Sistine Chapel.
- Background: Vincent van Gogh, The Starry Night (1889), MoMA.
Run: python scripts/banner.py   (needs numpy, pillow, scipy and internet for the font)
"""
import base64
import io
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from theme import C, font_face, out

ADAM_SRC = Path(__file__).with_name("adam.jpg")
STARRY_SRC = Path(__file__).with_name("starry_night.jpg")

RAMP = " .,:;i1tfLCG08@"           # sparse -> dense; bright paint gets dense glyphs
COLS = 248                         # characters per row (full-bleed edge-to-edge)
VW, X0, ART_W = 1000, 0, 1000      # full-width viewBox, zero side margins
CW = ART_W / COLS                  # cell width (~4.03)
CH = CW * 1.6                      # cell height (~6.45)
Y0 = 128                           # leaves room at top for Starry Night's crescent moon & sky swirls

# ---- 1. Load & crop Creation of Adam (trim gilded frame border) ----------------------------------
raw_adam = Image.open(ADAM_SRC).convert("RGB")
rw, rh = raw_adam.size
img = raw_adam.crop((int(rw * 0.015), int(rh * 0.022), int(rw * 0.982), int(rh * 0.985)))

ROWS = round(ART_W * img.height / img.width / CH)
ART_H = ROWS * CH
VH = round(Y0 + ART_H)             # ~570px cinematic hero canvas

# Separate Adam & God from the Sistine Chapel plaster background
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
bg_hands = ((d1 < 0.14) | (d2 < 0.13) | (d3 < 0.085) | ((hsv[..., 1] < 0.18) & (hsv[..., 2] > 0.72))) & (rg_diff < 0.062)
bg = np.where(hands_zone, bg_hands, bg_normal)

bg = ndi.binary_opening(bg, iterations=1)
lab, n = ndi.label(bg)
sizes = ndi.sum(bg, lab, range(n + 1))
edge = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1])
bg = np.isin(lab, [i for i in range(1, n + 1) if i in edge or sizes[i] > 1600])
fg = ndi.binary_fill_holes(~bg)
lab, n = ndi.label(fg)
sizes = ndi.sum(fg, lab, range(n + 1))
fg = np.isin(lab, [i for i in range(1, n + 1) if sizes[i] > fg.size * 0.004])

# High-res split of Adam vs God & exact fingertip midpoint for the divine spark
hlab, hn = ndi.label(fg)
god_hi = np.zeros_like(fg)
for i in range(1, hn + 1):
    xs = np.nonzero(hlab == i)[1]
    if xs.mean() > W * 0.45:
        god_hi |= hlab == i
adam_hi = fg & ~god_hi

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


# ---- 2. Prepare The Starry Night animated sky background -----------------------------------------
# Frame the top ~73% of Starry Night (all 11 stars, golden crescent moon, central sky swirls,
# cypress silhouette, rolling hills & church steeple) to fit the hero canvas without distortion.
raw_starry = Image.open(STARRY_SRC).convert("RGB")
sw, sh = raw_starry.size
sky_crop_h = min(sh - int(sh * 0.012), round((sw * 0.986) * VH / VW))
starry_crop = raw_starry.crop((int(sw * 0.006), int(sh * 0.006), int(sw * 0.992), int(sh * 0.006) + sky_crop_h))
starry_resized = starry_crop.resize((VW, VH), Image.LANCZOS)

# Slight atmospheric grading so Starry Night glows vividly yet lets the foreground ASCII shine
sa = np.asarray(starry_resized, float) / 255
sa = np.clip((sa ** 1.12) * 0.88, 0, 1)
starry_webp = to_webp_b64(Image.fromarray((sa * 255).astype(np.uint8)), quality=74)

# Major star & crescent moon coordinates relative to full Starry Night height -> mapped into crop
crop_frac_y = sky_crop_h / sh
STARS_FULL = [
    (0.895, 0.165, 118, 0.0, 0.58),  # Crescent moon
    (0.348, 0.520, 80, 1.2, 0.50),   # Venus (brightest star)
    (0.606, 0.088, 64, 2.4, 0.48),   # Upper-right-center star
    (0.710, 0.224, 56, 0.8, 0.44),   # Mid-right star
    (0.105, 0.048, 60, 3.1, 0.46),   # Top-left star
    (0.233, 0.175, 54, 1.9, 0.44),   # Upper-left star
    (0.343, 0.038, 48, 4.0, 0.40),   # Top-center-left star
    (0.412, 0.062, 40, 2.8, 0.38),   # Small upper-center star
    (0.326, 0.326, 42, 0.4, 0.40),   # Inner swirl star
    (0.130, 0.474, 44, 3.6, 0.40),   # Mid-left star
    (0.044, 0.452, 34, 1.5, 0.36),   # Far-left star
]
star_glows = []
for fx, fy, rad, delay, op in STARS_FULL:
    y_norm = (fy - 0.006) / crop_frac_y
    if 0 <= y_norm <= 1.0:
        star_glows.append(
            f'<circle class="st" cx="{fx * VW:.1f}" cy="{y_norm * VH:.1f}" r="{rad}" '
            f'fill="url(#sg)" opacity="{op:.2f}" style="animation-delay:{delay:.1f}s"/>'
        )


def make_silhouette(mask_hi):
    """Soft dark navy-black halo backing behind ASCII figures so they pop off Starry Night."""
    alpha = ndi.gaussian_filter(ndi.binary_dilation(mask_hi, iterations=4).astype(float), 5.5)
    alpha = np.clip(alpha * 1.22, 0, 1) * 0.86
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgba[..., 0] = 10
    rgba[..., 1] = 14
    rgba[..., 2] = 24
    rgba[..., 3] = (alpha * 255).astype(np.uint8)
    return to_webp_b64(Image.fromarray(rgba, "RGBA").resize((W // 2, H // 2), Image.LANCZOS), quality=75)


adam_sil_webp = make_silhouette(adam_hi)
god_sil_webp = make_silhouette(god_hi)

# ---- 3. Sample Creation of Adam into ASCII grid --------------------------------------------------
fg_grid = np.asarray(Image.fromarray((fg * 255).astype(np.uint8)).resize((COLS, ROWS), Image.BOX), float) / 255
ry, rx = np.mgrid[0:ROWS, 0:COLS]
hands_cells = (rx > COLS * 0.32) & (rx < COLS * 0.48) & (ry > ROWS * 0.39) & (ry < ROWS * 0.52)
mask = np.where(hands_cells, fg_grid > 0.32, fg_grid > 0.45)

cells = np.asarray(img.resize((COLS, ROWS), Image.BOX), float) / 255
lum = cells @ [0.2126, 0.7152, 0.0722]
lum = lum + 0.85 * (lum - ndi.gaussian_filter(lum, 1.5))
lo, hi = np.percentile(lum[mask], [3, 99])
level = np.clip((lum - lo) / (hi - lo), 0, 1) ** 0.86
idx = np.where(mask, 1 + np.round(level * (len(RAMP) - 2)).astype(int), 0)

tone = np.full((ROWS, COLS), -1)
tone[mask] = np.clip((level[mask] * 5).astype(int), 0, 4)

glab, gn = ndi.label(mask)
god = np.zeros_like(mask)
for i in range(1, gn + 1):
    cs = np.nonzero(glab == i)[1]
    if cs.mean() > COLS * 0.45:
        god |= glab == i


def layer(sel):
    """Emit one <text> per row with contiguous same-tone <tspan>s (no internal spaces)."""
    rows = []
    for r in range(ROWS):
        y = Y0 + (r + 1) * CH - CH * 0.22
        spans = []
        c = 0
        while c < COLS:
            if not (sel[r, c] and idx[r, c] > 0):
                c += 1
                continue
            k = tone[r, c]
            c0 = c
            chars = []
            while c < COLS and sel[r, c] and idx[r, c] > 0 and tone[r, c] == k:
                chars.append(RAMP[idx[r, c]])
                c += 1
            s = "".join(chars)
            tl = f' textLength="{len(s) * CW:.1f}"' if len(s) > 1 else ""
            spans.append(f'<tspan class="t{k}" x="{X0 + c0 * CW:.1f}"{tl}>{s}</tspan>')
        if spans:
            rows.append(f'<text y="{y:.1f}">{"".join(spans)}</text>')
    return "".join(rows)


# 5 radial tones: warm Van Gogh starlight-gold near the fingertips -> cool moonlight-silver far away
TONES = [
    ("#a87b32", "#475973"),
    ("#d4a24c", "#6f86a6"),
    ("#f2ca74", "#9fb4d1"),
    ("#ffe4a3", "#d0def2"),
    ("#fff8de", "#f4f8ff"),
]
grads = "\n".join(
    f'<radialGradient id="t{i}" gradientUnits="userSpaceOnUse" cx="{gx:.1f}" cy="{gy:.1f}" r="500">'
    f'<stop offset=".08" stop-color="{near}"/><stop offset="1" stop-color="{far}"/></radialGradient>'
    for i, (near, far) in enumerate(TONES)
)
fills = "".join(f".t{i}{{fill:url(#t{i})}}" for i in range(len(TONES)))
font = font_face("A", "JetBrains+Mono", 700, RAMP.strip())

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}" role="img" aria-label="Michelangelo's The Creation of Adam in glowing ASCII floating over Vincent van Gogh's animated The Starry Night sky">
<!-- Foreground: Michelangelo, The Creation of Adam (c. 1512). Background: Vincent van Gogh, The Starry Night (1889). Public domain, via Wikimedia Commons. Generated by scripts/banner.py -->
<defs>
<radialGradient id="sg"><stop stop-color="#fff8d4" stop-opacity=".9"/><stop offset=".35" stop-color="#ffd56b" stop-opacity=".34"/><stop offset="1" stop-color="#ffd56b" stop-opacity="0"/></radialGradient>
<radialGradient id="glow" gradientUnits="userSpaceOnUse" cx="{gx:.1f}" cy="{gy:.1f}" r="145"><stop stop-color="#fffbe6" stop-opacity=".96"/><stop offset=".16" stop-color="#ffd978" stop-opacity=".64"/><stop offset=".5" stop-color="#e39d3b" stop-opacity=".22"/><stop offset="1" stop-color="#e39d3b" stop-opacity="0"/></radialGradient>
{grads}
<linearGradient id="dusk" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".95"/><stop offset=".65" stop-color="#fff" stop-opacity=".86"/><stop offset=".88" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="d"><rect width="{VW}" height="{VH}" fill="url(#dusk)"/></mask>
<linearGradient id="edgefade" x2="0" y2="1"><stop stop-color="#fff"/><stop offset=".88" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="ef"><rect width="{VW}" height="{VH}" fill="url(#edgefade)"/></mask>
<clipPath id="r"><path d="M0 14A14 14 0 0 1 14 0H{VW - 14}A14 14 0 0 1 {VW} 14V{VH}H0Z"/></clipPath>
</defs>
<style>
{font}
text{{font:700 7px A,ui-monospace,Consolas,monospace}}
{fills}
.sky{{transform-box:view-box;transform-origin:500px {VH / 2:.0f}px;animation:sky 16s ease-in-out infinite}}
@keyframes sky{{0%,100%{{transform:scale(1.06) translate(0px,0px)}}50%{{transform:scale(1.1) translate(-18px,-8px)}}}}
.st{{animation:st 5s ease-in-out infinite}}@keyframes st{{50%{{opacity:.1}}}}
.adam{{animation:adam 7s ease-in-out infinite}}@keyframes adam{{0%,100%{{transform:translate(-6px,5px)}}50%{{transform:translate(0px,-2px)}}}}
.god{{animation:god 7s ease-in-out infinite}}@keyframes god{{0%,100%{{transform:translate(8px,-4px)}}50%{{transform:translate(0px,3px)}}}}
.glow{{transform-box:view-box;transform-origin:{gx:.1f}px {gy:.1f}px;opacity:.45;animation:glow 7s ease-in-out infinite}}@keyframes glow{{50%{{opacity:1;transform:scale(1.4)}}}}
@media (prefers-reduced-motion:reduce){{.sky,.st,.adam,.god,.glow{{animation:none}}}}
</style>
<path d="M0 14A14 14 0 0 1 14 0H{VW - 14}A14 14 0 0 1 {VW} 14V{VH}H0Z" fill="{C['bg']}"/>
<g clip-path="url(#r)" mask="url(#d)">
  <g class="sky">
    <image width="{VW}" height="{VH}" preserveAspectRatio="none" href="data:image/webp;base64,{starry_webp}"/>
    {"".join(star_glows)}
  </g>
</g>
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
