"""Draws assets/stats.svg and assets/activity.svg from the public GitHub contribution calendar.

Run: python scripts/stats.py [username]
The GitHub Actions workflow runs this every day using only the Python standard library.
"""
import datetime
import math
import os
import re
import sys

from theme import C, fetch, font_face, out

USER = (sys.argv[1] if len(sys.argv) > 1 else None) or os.environ.get("GITHUB_REPOSITORY_OWNER") or "wiseyoe"
html = fetch(f"https://github.com/users/{USER}/contributions").decode("utf-8")

counts = {
    m.group(1): int(m.group(2).replace(",", ""))
    for m in re.finditer(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>\s*([\d,]+) contributions?', html)
}
days = sorted(
    (
        {"date": m.group(1), "n": counts.get(m.group(2), 0)}
        for m in re.finditer(r'<td[^>]*data-date="([\d-]+)"[^>]*\bid="([^"]+)"', html)
    ),
    key=lambda d: d["date"],
)
total_m = re.search(r"([\d,]+)\s+contributions?\s+in the last year", html)
total = int(total_m.group(1).replace(",", "")) if total_m else -1
total_counted = sum(d["n"] for d in days)
if len(days) < 300 or total_counted != total:
    raise RuntimeError(f"Unexpected page: {len(days)} days, {total_counted} counted, {total} stated")

run = streak = 0
for d in days:
    run = run + 1 if d["n"] else 0
    streak = max(streak, run)
active = sum(1 for d in days if d["n"])

font = font_face(
    "S",
    "Bricolage+Grotesque",
    600,
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ",
)
panel = lambda w, h: f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="13" fill="{C["bg"]}" stroke="{C["line"]}" stroke-width="2"/>'

# ---- Stats card ----------------------------------------------------------------------------------
LEN = 2 * math.pi * 58
share = active / len(days)
out(
    "stats.svg",
    f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 220" role="img" aria-label="{total} contributions in the last year, {active} active days, longest streak {streak} days">
<style>
{font}
text{{font:600 19px S,system-ui,sans-serif;fill:{C["muted"]};text-anchor:middle}}
.n{{font-size:48px;letter-spacing:-1px;fill:{C["fg"]}}}
</style>
{panel(760, 220)}
<path d="M253 45v130M507 45v130" stroke="{C["line"]}" stroke-width="2"/>
<text class="n" x="127" y="112">{total}</text><text x="127" y="148">Contributions</text>
<circle cx="380" cy="86" r="58" fill="none" stroke="{C["line"]}" stroke-width="7"/>
<circle cx="380" cy="86" r="58" fill="none" stroke="{C["accent"]}" stroke-width="7" stroke-linecap="round" stroke-dasharray="{LEN * share:.1f} {LEN:.1f}" transform="rotate(-90 380 86)"/>
<text class="n" x="380" y="103">{active}</text><text x="380" y="186">Active days</text>
<text class="n" x="633" y="112">{streak}</text><text x="633" y="148">Longest streak</text>
</svg>''',
)

# ---- Weekly activity graph -----------------------------------------------------------------------
weeks = []
for i, d in enumerate(days):
    w = i // 7
    if w == len(weeks):
        weeks.append({"date": d["date"], "n": 0})
    weeks[w]["n"] += d["n"]

peak = max(w["n"] for w in weeks)
scale_peak = max(peak, 4)
step = next((v for v in (5, 10, 20, 25, 50, 100, 200) if scale_peak / v <= 4), 500)
top = math.ceil(scale_peak / step) * step
W, H, L, R, T, B = 1000, 340, 66, 28, 34, 280
x_pos = lambda i: L + (i / (len(weeks) - 1)) * (W - L - R)
y_pos = lambda n: B - (n / top) * (B - T)

line = "".join(f'{"L" if i else "M"}{x_pos(i):.1f} {y_pos(w["n"]):.1f}' for i, w in enumerate(weeks))
grid = "".join(
    f'<path d="M{L} {y_pos(v):.1f}H{W - R}" stroke="#21262d"/>'
    f'<text x="{L - 14}" y="{y_pos(v) + 6:.1f}" text-anchor="end">{v}</text>'
    for v in range(0, top + 1, step)
)
months = "".join(
    f'<text x="{x_pos(i):.1f}" y="{B + 32}" text-anchor="middle">'
    f'{datetime.date.fromisoformat(w["date"][:7] + "-01").strftime("%b")}</text>'
    for i, w in enumerate(weeks)
    if i > 0 and w["date"][:7] != weeks[i - 1]["date"][:7] and i < len(weeks) - 1
)
pi = next(i for i, w in enumerate(weeks) if w["n"] == peak)
px, py = x_pos(pi), y_pos(peak)
anchor, dx = ("end", -15) if pi > len(weeks) * 0.72 else ("start", 15)

out(
    "activity.svg",
    f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Contributions per week over the last year, peaking at {peak} in one week">
<defs><linearGradient id="a" x2="0" y2="1"><stop stop-color="{C["accent"]}" stop-opacity=".38"/><stop offset="1" stop-color="{C["accent"]}" stop-opacity="0"/></linearGradient></defs>
<style>
{font}
text{{font:600 17px S,system-ui,sans-serif;fill:{C["muted"]}}}
</style>
{panel(W, H)}
{grid}{months}
<path d="{line}L{x_pos(len(weeks) - 1):.1f} {B}L{L} {B}Z" fill="url(#a)"/>
<path d="{line}" fill="none" stroke="{C["accent"]}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>
<circle cx="{px:.1f}" cy="{py:.1f}" r="6" fill="{C["fg"]}"/>
<text x="{px + dx:.1f}" y="{py + 6:.1f}" text-anchor="{anchor}" style="fill:{C["fg"]}">{peak} in one week</text>
</svg>''',
)
print({"user": USER, "total": total, "active": active, "streak": streak, "peak": peak, "weeks": len(weeks)})
