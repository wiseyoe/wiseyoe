"""Generates matching dark-mode project thumbnail SVGs for the README 2x2 grid.

Run: python scripts/projects.py
"""
import html

from theme import C, font_face, out

font = font_face(
    "S",
    "Bricolage+Grotesque",
    600,
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 +-/.&()",
)

CARDS = [
    (
        "proj-leadestate.svg",
        "LeadEstate",
        "Property CRM · Automated Follow-Up",
        "Spring Boot · React · MySQL",
        # Stylized CRM pipeline & reminder cards
        f'''
        <rect x="44" y="42" width="160" height="176" rx="10" fill="#161b22" stroke="{C['line']}" stroke-width="1.5"/>
        <rect x="60" y="60" width="68" height="10" rx="5" fill="{C['accent']}" opacity=".85"/>
        <rect x="60" y="84" width="128" height="36" rx="7" fill="#0d1117" stroke="{C['line']}"/>
        <rect x="72" y="96" width="76" height="6" rx="3" fill="{C['fg']}" opacity=".75"/>
        <rect x="72" y="108" width="44" height="5" rx="2.5" fill="{C['muted']}" opacity=".6"/>
        <rect x="60" y="130" width="128" height="36" rx="7" fill="#0d1117" stroke="{C['line']}"/>
        <rect x="72" y="142" width="90" height="6" rx="3" fill="{C['fg']}" opacity=".65"/>
        <rect x="72" y="154" width="52" height="5" rx="2.5" fill="{C['accent']}" opacity=".7"/>
        <rect x="60" y="176" width="128" height="28" rx="7" fill="#0d1117" stroke="{C['line']}"/>
        <rect x="72" y="187" width="64" height="6" rx="3" fill="{C['muted']}" opacity=".5"/>

        <rect x="220" y="42" width="160" height="176" rx="10" fill="#161b22" stroke="{C['line']}" stroke-width="1.5"/>
        <rect x="236" y="60" width="78" height="10" rx="5" fill="#58a6ff" opacity=".8"/>
        <rect x="236" y="84" width="128" height="46" rx="7" fill="#0d1117" stroke="{C['accent']}" stroke-opacity=".6"/>
        <rect x="248" y="96" width="84" height="6" rx="3" fill="{C['fg']}" opacity=".85"/>
        <rect x="248" y="110" width="42" height="10" rx="5" fill="{C['accent']}" opacity=".22"/>
        <text x="269" y="118" style="font-size:9px;fill:{C['accent']};text-anchor:middle">H+3</text>
        <rect x="236" y="142" width="128" height="62" rx="7" fill="#0d1117" stroke="{C['line']}"/>
        <path d="M250 188 L274 176 L298 181 L322 162 L350 154" fill="none" stroke="{C['accent']}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
        <circle cx="350" cy="154" r="4" fill="{C['fg']}"/>

        <rect x="396" y="42" width="160" height="176" rx="10" fill="#161b22" stroke="{C['line']}" stroke-width="1.5"/>
        <rect x="412" y="60" width="58" height="10" rx="5" fill="#3fb950" opacity=".85"/>
        <rect x="412" y="84" width="128" height="52" rx="7" fill="#0d1117" stroke="{C['line']}"/>
        <circle cx="432" cy="110" r="10" fill="#3fb950" opacity=".2"/>
        <path d="M427 110 l3.5 3.5 l6.5 -7" fill="none" stroke="#3fb950" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <rect x="450" y="102" width="74" height="6" rx="3" fill="{C['fg']}" opacity=".75"/>
        <rect x="450" y="114" width="48" height="5" rx="2.5" fill="{C['muted']}" opacity=".6"/>
        <rect x="412" y="148" width="128" height="56" rx="7" fill="#0d1117" stroke="{C['line']}"/>
        <rect x="424" y="162" width="60" height="6" rx="3" fill="{C['fg']}" opacity=".6"/>
        <rect x="424" y="176" width="96" height="8" rx="4" fill="#21262d"/>
        <rect x="424" y="176" width="74" height="8" rx="4" fill="#3fb950" opacity=".8"/>
        ''',
    ),
    (
        "proj-pdftoolkit.svg",
        "PDF Toolkit",
        "Offline PDF & Image Suite · CLI + GUI",
        "Go · AES-256 · Batch Processing",
        # Stylized document pipeline (stack -> arrow -> merged locked PDF)
        f'''
        <g transform="translate(88 54)">
          <rect x="0" y="18" width="96" height="122" rx="8" fill="#161b22" stroke="{C['line']}" stroke-width="1.5"/>
          <rect x="14" y="9" width="96" height="122" rx="8" fill="#161b22" stroke="{C['line']}" stroke-width="1.5"/>
          <rect x="28" y="0" width="96" height="122" rx="8" fill="#0d1117" stroke="#00a0c6" stroke-width="1.8"/>
          <rect x="44" y="22" width="52" height="7" rx="3.5" fill="#00a0c6" opacity=".85"/>
          <rect x="44" y="40" width="64" height="5" rx="2.5" fill="{C['muted']}" opacity=".6"/>
          <rect x="44" y="53" width="56" height="5" rx="2.5" fill="{C['muted']}" opacity=".45"/>
          <rect x="44" y="66" width="62" height="5" rx="2.5" fill="{C['muted']}" opacity=".45"/>
          <rect x="44" y="88" width="42" height="16" rx="4" fill="#00a0c6" opacity=".18"/>
          <text x="65" y="99" style="font-size:10px;fill:#00a0c6;text-anchor:middle">x25</text>
        </g>
        <path d="M248 122 H346" stroke="{C['accent']}" stroke-width="2.5" stroke-dasharray="6 5" stroke-linecap="round"/>
        <path d="M338 114 L348 122 L338 130" fill="none" stroke="{C['accent']}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
        <rect x="268" y="96" width="56" height="18" rx="9" fill="#161b22" stroke="{C['line']}"/>
        <text x="296" y="109" style="font-size:10px;fill:{C['accent']};text-anchor:middle">GO CLI</text>
        <g transform="translate(382 54)">
          <rect x="0" y="0" width="124" height="140" rx="10" fill="#161b22" stroke="{C['accent']}" stroke-width="2"/>
          <rect x="18" y="22" width="48" height="18" rx="5" fill="{C['accent']}" opacity=".2"/>
          <text x="42" y="35" style="font-size:11px;fill:{C['accent']};text-anchor:middle">PDF</text>
          <rect x="18" y="54" width="88" height="6" rx="3" fill="{C['fg']}" opacity=".75"/>
          <rect x="18" y="68" width="72" height="5" rx="2.5" fill="{C['muted']}" opacity=".55"/>
          <rect x="18" y="82" width="80" height="5" rx="2.5" fill="{C['muted']}" opacity=".45"/>
          <rect x="18" y="102" width="88" height="22" rx="6" fill="#0d1117" stroke="{C['line']}"/>
          <text x="62" y="117" style="font-size:10px;fill:#3fb950;text-anchor:middle">AES-256</text>
        </g>
        ''',
    ),
    (
        "proj-diabetes.svg",
        "Diabetes Risk AI",
        "Fuzzy Mamdani + Deep Learning (BRFSS)",
        "Python · TensorFlow · Streamlit",
        # Stylized fuzzy membership curves + neural net nodes
        f'''
        <rect x="48" y="44" width="236" height="172" rx="10" fill="#161b22" stroke="{C['line']}" stroke-width="1.5"/>
        <path d="M68 184 H264 M68 68 V184" stroke="{C['line']}" stroke-width="1.5"/>
        <path d="M68 184 L68 92 L132 184" fill="#3fb950" fill-opacity=".14" stroke="#3fb950" stroke-width="2.2" stroke-linejoin="round"/>
        <path d="M104 184 L164 88 L224 184" fill="{C['accent']}" fill-opacity=".16" stroke="{C['accent']}" stroke-width="2.2" stroke-linejoin="round"/>
        <path d="M188 184 L244 92 L264 92 L264 184" fill="#f85149" fill-opacity=".14" stroke="#f85149" stroke-width="2.2" stroke-linejoin="round"/>
        <text x="166" y="68" style="font-size:10px;fill:{C['muted']};text-anchor:middle">Mamdani Membership</text>

        <rect x="316" y="44" width="236" height="172" rx="10" fill="#161b22" stroke="{C['line']}" stroke-width="1.5"/>
        <g stroke="{C['line']}" stroke-width="1.4" opacity=".8">
          <line x1="358" y1="88" x2="434" y2="82"/><line x1="358" y1="88" x2="434" y2="116"/><line x1="358" y1="88" x2="434" y2="150"/>
          <line x1="358" y1="130" x2="434" y2="82"/><line x1="358" y1="130" x2="434" y2="116"/><line x1="358" y1="130" x2="434" y2="150"/><line x1="358" y1="130" x2="434" y2="184"/>
          <line x1="358" y1="172" x2="434" y2="116"/><line x1="358" y1="172" x2="434" y2="150"/><line x1="358" y1="172" x2="434" y2="184"/>
          <line x1="434" y1="82" x2="510" y2="108"/><line x1="434" y1="116" x2="510" y2="108"/><line x1="434" y1="150" x2="510" y2="108"/>
          <line x1="434" y1="116" x2="510" y2="156"/><line x1="434" y1="150" x2="510" y2="156"/><line x1="434" y1="184" x2="510" y2="156"/>
        </g>
        <circle cx="358" cy="88" r="8" fill="#58a6ff"/><circle cx="358" cy="130" r="8" fill="#58a6ff"/><circle cx="358" cy="172" r="8" fill="#58a6ff"/>
        <circle cx="434" cy="82" r="8" fill="{C['accent']}"/><circle cx="434" cy="116" r="8" fill="{C['accent']}"/><circle cx="434" cy="150" r="8" fill="{C['accent']}"/><circle cx="434" cy="184" r="8" fill="{C['accent']}"/>
        <circle cx="510" cy="108" r="9" fill="#3fb950"/><circle cx="510" cy="156" r="9" fill="#f85149"/>
        <text x="434" y="68" style="font-size:10px;fill:{C['muted']};text-anchor:middle">Deep Learning Model</text>
        ''',
    ),
    (
        "proj-kiwihunter.svg",
        "Kiwi Hunter",
        "2D Side-Scrolling Educational Platformer",
        "Unity · 2D Game Dev",
        # Stylized 2D platformer silhouette scene
        f'''
        <rect x="44" y="42" width="512" height="176" rx="10" fill="#161b22" stroke="{C['line']}" stroke-width="1.5"/>
        <circle cx="494" cy="80" r="20" fill="{C['accent']}" opacity=".22"/>
        <circle cx="494" cy="80" r="12" fill="{C['accent']}" opacity=".85"/>
        <rect x="64" y="176" width="150" height="24" rx="5" fill="#21262d" stroke="{C['line']}"/>
        <rect x="242" y="144" width="110" height="18" rx="5" fill="#21262d" stroke="{C['line']}"/>
        <rect x="380" y="118" width="144" height="18" rx="5" fill="#21262d" stroke="{C['line']}"/>
        <rect x="64" y="176" width="150" height="5" rx="2" fill="#3fb950" opacity=".75"/>
        <rect x="242" y="144" width="110" height="5" rx="2" fill="#3fb950" opacity=".75"/>
        <rect x="380" y="118" width="144" height="5" rx="2" fill="#3fb950" opacity=".75"/>
        <!-- Jump arc -->
        <path d="M168 156 Q220 90 278 124" fill="none" stroke="{C['accent']}" stroke-width="2" stroke-dasharray="5 5" opacity=".7"/>
        <!-- Player & collectible kiwi -->
        <rect x="150" y="146" width="20" height="26" rx="5" fill="{C['fg']}"/>
        <circle cx="163" cy="155" r="2.2" fill="#0d1117"/>
        <circle cx="296" cy="122" r="11" fill="#5a9e32" stroke="{C['accent']}" stroke-width="2"/>
        <circle cx="296" cy="122" r="4.5" fill="#d2f0a0"/>
        <circle cx="446" cy="96" r="11" fill="#5a9e32" stroke="{C['accent']}" stroke-width="2"/>
        <circle cx="446" cy="96" r="4.5" fill="#d2f0a0"/>
        ''',
    ),
]

for filename, title, subtitle, tags, art in CARDS:
    t, sub, tg = html.escape(title), html.escape(subtitle), html.escape(tags)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 320" role="img" aria-label="{t}: {sub}">
<defs>
  <radialGradient id="bg" cx="50%" cy="20%" r="80%">
    <stop offset="0%" stop-color="#1c2128"/>
    <stop offset="100%" stop-color="{C['bg']}"/>
  </radialGradient>
</defs>
<style>
{font}
text{{font-family:S,system-ui,sans-serif}}
</style>
<rect x="1" y="1" width="598" height="318" rx="14" fill="url(#bg)" stroke="{C['line']}" stroke-width="2"/>
{art}
<text x="44" y="256" style="font-size:22px;font-weight:600;fill:{C['fg']}">{t}</text>
<text x="44" y="282" style="font-size:14px;fill:{C['muted']}">{sub}</text>
<text x="556" y="282" style="font-size:13px;fill:{C['accent']};text-anchor:end">{tg}</text>
</svg>'''
    out(filename, svg)
