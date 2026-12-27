"""Draws assets/banner.svg: Vincent van Gogh's The Starry Night (full painting) in colored ASCII
with gently pulsing starlight halos and a smooth dark-mode bottom fade.

Source: Vincent van Gogh, The Starry Night (1889), MoMA. Public domain, via Wikimedia Commons.
Run: python scripts/banner.py   (needs numpy, pillow, scipy and internet for the font)
"""
import base64
import io
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from theme import C, font_face, out

SRC = Path(__file__).with_name("starry_night.jpg")
RAMP = ".,:;i1tfLCG08@"            # full-bleed ASCII (every cell gets a character, sparse -> dense)
COLS = 210                         # characters per row across full width
VW = 1000                          # viewBox width
CW = VW / COLS                     # cell width (~4.76)
CH = CW * 1.56                     # cell height (~7.43)
PALETTE = 20                       # Van Gogh palette size (compact SVG, rich color)

# Trim only the tiny ~0.6% raw canvas border on the Wikimedia scan while keeping 100% of the painting
raw = Image.open(SRC).convert("RGB")
rw, rh = raw.size
img = raw.crop((int(rw * 0.006), int(rh * 0.006), int(rw * 0.992), int(rh * 0.994)))

ROWS = round(VW * img.height / img.width / CH)
VH = round(ROWS * CH)


def to_webp_b64(pil_img, quality=72):
    buf = io.BytesIO()
    pil_img.save(buf, format="WEBP", quality=quality, method=6)
    return base64.b64encode(buf.getvalue()).decode()


# ---- 1. Subtle darkened impasto underlay so gaps between glyphs glow with Van Gogh's oil tones ----
underlay_im = img.resize((VW // 2, VH // 2), Image.LANCZOS)
ua = np.asarray(underlay_im, float) / 255
ua = np.clip((ua ** 1.25) * 0.36, 0, 1)
underlay_webp = to_webp_b64(Image.fromarray((ua * 255).astype(np.uint8)), quality=70)

# ---- 2. Sample full painting into ASCII grid -----------------------------------------------------
cells = np.asarray(img.resize((COLS, ROWS), Image.BOX), float) / 255
lum = cells @ [0.2126, 0.7152, 0.0722]
# Unsharp mask brings out Van Gogh's swirling brushstrokes, cypress flames, and church steeple
lum_sharp = lum + 0.95 * (lum - ndi.gaussian_filter(lum, 1.4))
lo, hi = np.percentile(lum_sharp, [2, 99])
level = np.clip((lum_sharp - lo) / (hi - lo), 0, 1) ** 0.92
idx = np.round(level * (len(RAMP) - 1)).astype(int)

# Mildly smooth color channels before quantization so consecutive glyphs along a brushstroke
# share palette entries -> far fewer <tspan> splits and cleaner color flow
smooth_rgb = np.stack([ndi.gaussian_filter(cells[..., ch], 0.55) for ch in range(3)], axis=-1)
hsvc = np.asarray(Image.fromarray((np.clip(smooth_rgb, 0, 1) * 255).astype(np.uint8)).convert("HSV"), float)
hsvc[..., 1] = np.clip(hsvc[..., 1] * 1.25, 0, 255)   # rich cobalt blues & golden yellows
hsvc[..., 2] = 68 + hsvc[..., 2] * 0.73               # keep dark cypress/shadows readable on #0d1117
lifted = Image.fromarray(hsvc.astype(np.uint8), "HSV").convert("RGB")
q = lifted.quantize(PALETTE, method=Image.Quantize.MEDIANCUT)
pal = np.array(q.getpalette()[: PALETTE * 3]).reshape(-1, 3)
color = np.asarray(q)

# ---- 3. Emit contiguous same-color <tspan> runs per row ------------------------------------------
rows_svg = []
for r in range(ROWS):
    y = (r + 1) * CH - CH * 0.2
    spans = []
    c = 0
    while c < COLS:
        k = color[r, c]
        c0 = c
        chars = []
        while c < COLS and color[r, c] == k:
            chars.append(RAMP[idx[r, c]])
            c += 1
        s = "".join(chars)
        tl = f' textLength="{len(s) * CW:.1f}"' if len(s) > 1 else ""
        spans.append(f'<tspan class="c{k}" x="{c0 * CW:.1f}"{tl}>{s}</tspan>')
    rows_svg.append(f'<text y="{y:.1f}">{"".join(spans)}</text>')

# ---- 4. Soft animated halos on the crescent moon and major stars ---------------------------------
# Coordinates as (x_frac, y_frac, radius_px, anim_delay_s, peak_opacity)
STARS = [
    (0.895, 0.165, 135, 0.0, 0.50),  # Crescent moon
    (0.348, 0.520, 92, 1.2, 0.44),   # Brightest star (Venus)
    (0.606, 0.088, 72, 2.4, 0.40),   # Top-right-center star
    (0.710, 0.224, 64, 0.8, 0.38),   # Mid-right star
    (0.105, 0.048, 66, 3.1, 0.38),   # Top-left star
    (0.233, 0.175, 58, 1.9, 0.38),   # Upper-left star near cypress tip
    (0.343, 0.038, 52, 4.0, 0.34),   # Top-center-left star
    (0.412, 0.062, 44, 2.8, 0.32),   # Small upper-center star
    (0.326, 0.326, 44, 0.4, 0.34),   # Inner swirl star
    (0.130, 0.474, 48, 3.6, 0.34),   # Mid-left star
    (0.044, 0.452, 36, 1.5, 0.30),   # Far-left star
]
glows_svg = "".join(
    f'<circle class="st" cx="{fx * VW:.1f}" cy="{fy * VH:.1f}" r="{rad}" '
    f'fill="url(#sg)" opacity="{op:.2f}" style="animation-delay:{delay:.1f}s"/>'
    for fx, fy, rad, delay, op in STARS
)

font = font_face("A", "JetBrains+Mono", 700, RAMP)
fills = "".join(f".c{k}{{fill:#{r:02x}{g:02x}{b:02x}}}" for k, (r, g, b) in enumerate(pal))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}" role="img" aria-label="The Starry Night by Vincent van Gogh, rendered in full colored ASCII characters with softly glowing stars and crescent moon">
<!-- Vincent van Gogh, The Starry Night (1889). Public domain, via Wikimedia Commons. Generated by scripts/banner.py -->
<defs>
<radialGradient id="sg"><stop stop-color="#fff7cc" stop-opacity=".85"/><stop offset=".35" stop-color="#ffd56b" stop-opacity=".32"/><stop offset="1" stop-color="#ffd56b" stop-opacity="0"/></radialGradient>
<linearGradient id="edgefade" x2="0" y2="1"><stop stop-color="#fff"/><stop offset=".91" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="ef"><rect width="{VW}" height="{VH}" fill="url(#edgefade)"/></mask>
<clipPath id="r"><path d="M0 14A14 14 0 0 1 14 0H{VW - 14}A14 14 0 0 1 {VW} 14V{VH}H0Z"/></clipPath>
</defs>
<style>
{font}
text{{font:700 8.2px A,ui-monospace,Consolas,monospace}}
{fills}
.st{{animation:st 5.5s ease-in-out infinite}}@keyframes st{{50%{{opacity:.08}}}}
@media (prefers-reduced-motion:reduce){{.st{{animation:none}}}}
</style>
<path d="M0 14A14 14 0 0 1 14 0H{VW - 14}A14 14 0 0 1 {VW} 14V{VH}H0Z" fill="{C['bg']}"/>
<g clip-path="url(#r)" mask="url(#ef)">
<image width="{VW}" height="{VH}" preserveAspectRatio="none" href="data:image/webp;base64,{underlay_webp}"/>
{"".join(rows_svg)}
{glows_svg}
</g>
</svg>
'''
out("banner.svg", svg)
print(f"{COLS}x{ROWS} cells ({COLS * ROWS} chars), viewBox 0 0 {VW} {VH}")
