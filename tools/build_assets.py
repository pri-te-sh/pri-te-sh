"""Builds the SVG art for the GitHub profile README, in light and dark versions.

    python3 tools/build_assets.py

Writes assets/{hero,route,card-*}-{light,dark}.svg. Plain standard library;
the SVGs use system fonts because GitHub serves them as images (no web fonts).
"""

from __future__ import annotations

import math
import random
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "light": dict(
        bg="#ffffff", panel="#f6f8fa", ink="#1d1d1f", ink2="#4a4a50", ink3="#6e6e75",
        line="#d8dee4", dot="#d0d7de", civic="#1f4e8c", warm="#d9480f", chip="#eef1f4",
    ),
    "dark": dict(
        bg="#0d1117", panel="#161b22", ink="#e6edf3", ink2="#b1bac4", ink3="#8b949e",
        line="#30363d", dot="#262c36", civic="#79a8f0", warm="#ff922b", chip="#21262d",
    ),
}


def t(s: str) -> str:
    return escape(s, {'"': "&quot;"})


def write(name: str, svg: str) -> None:
    (OUT / name).write_text(svg.strip() + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- hero
# A cloud of dots that forms a courthouse (weekdays), lets go, and re-forms as a
# small robot (weekends), in step with the two lines of text beside it.

def courthouse(x: float, y: float) -> bool:
    # local coords in a 300 x 260 box
    if 0 <= y < 70:  # pediment
        half = 150 * (y / 70)
        return abs(x - 150) <= half
    if 78 <= y < 96:  # entablature
        return 12 <= x <= 288
    if 104 <= y < 206:  # columns
        return any(c - 14 <= x <= c + 14 for c in (42, 114, 186, 258))
    if 212 <= y < 230:
        return 12 <= x <= 288
    if 236 <= y <= 258:
        return 0 <= x <= 300
    return False


def robot(x: float, y: float) -> bool:
    cx = 150
    if 0 <= y < 16:  # antenna ball
        return (x - cx) ** 2 + (y - 8) ** 2 <= 9 ** 2
    if 16 <= y < 46:  # antenna stem
        return abs(x - cx) <= 4
    if 46 <= y <= 236:  # head, rounded square, with face cut out
        if not (36 <= x <= 264):
            return False
        r = 34
        for ccx, ccy in ((36 + r, 46 + r), (264 - r, 46 + r), (36 + r, 236 - r), (264 - r, 236 - r)):
            if (x < 36 + r or x > 264 - r) and (y < 46 + r or y > 236 - r):
                if (x - ccx) ** 2 + (y - ccy) ** 2 > r ** 2 and abs(x - ccx) <= r and abs(y - ccy) <= r:
                    return False
        # face plate (hollow) leaves a ring of dots ...
        inner = 64 <= x <= 236 and 76 <= y <= 206
        if not inner:
            return True
        # ... with eyes and a smile inside
        if (x - 110) ** 2 + (y - 122) ** 2 <= 20 ** 2:
            return True
        if (x - 190) ** 2 + (y - 122) ** 2 <= 20 ** 2:
            return True
        d = math.hypot(x - 150, y - 150)
        if 150 < y < 190 and 34 <= d <= 46:
            return True
        return False
    if 236 < y <= 258:  # neck/base
        return 100 <= x <= 200
    return False


def sample(shape, n: int, rng: random.Random, step: float = 10.0) -> list[tuple[float, float]]:
    pts = []
    y = 0.0
    while y <= 260:
        x = 0.0
        while x <= 300:
            if shape(x, y):
                pts.append((x, y))
            x += step
        y += step
    rng.shuffle(pts)
    pts = pts[:n]
    if len(pts) < n:
        raise SystemExit(f"shape too small: {len(pts)} < {n}")
    return pts


def hero(th: dict) -> str:
    rng = random.Random(7)
    n = 300
    a = sample(courthouse, n, rng, step=9)
    b = sample(robot, n, rng, step=9)
    # pair points so they travel short, mostly vertical paths
    a.sort(key=lambda p: (p[0] // 40, p[1]))
    b.sort(key=lambda p: (p[0] // 40, p[1]))
    ox, oy = 850, 78
    dur = 10
    dots = []
    for (ax, ay), (bx, by) in zip(a, b):
        j = rng.uniform(0, 0.05)
        ax, ay, bx, by = ax + ox, ay + oy, bx + ox, by + oy
        # drift point on the way: blown to the right a little, like sand on wind
        mx = (ax + bx) / 2 + rng.uniform(10, 60)
        my = (ay + by) / 2 + rng.uniform(-40, 20)
        kt = f"0;{0.38 + j:.3f};{0.45 + j:.3f};{0.50 + j:.3f};{0.88 + j:.3f};{0.93 + j:.3f};1"
        xs = f"{ax:.1f};{ax:.1f};{mx:.1f};{bx:.1f};{bx:.1f};{mx - 30:.1f};{ax:.1f}"
        ys = f"{ay:.1f};{ay:.1f};{my:.1f};{by:.1f};{by:.1f};{my + 20:.1f};{ay:.1f}"
        dots.append(
            f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="3.1">'
            f'<animate attributeName="cx" dur="{dur}s" repeatCount="indefinite" keyTimes="{kt}" values="{xs}"/>'
            f'<animate attributeName="cy" dur="{dur}s" repeatCount="indefinite" keyTimes="{kt}" values="{ys}"/>'
            f'<animate attributeName="fill" dur="{dur}s" repeatCount="indefinite" keyTimes="{kt}" '
            f'values="{th["civic"]};{th["civic"]};{th["ink3"]};{th["warm"]};{th["warm"]};{th["ink3"]};{th["civic"]}"/>'
            f"</circle>"
        )

    def toggle(first: bool) -> str:
        if first:
            return (f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" '
                    'keyTimes="0;0.40;0.46;0.92;0.98;1" values="1;1;0;0;1;1"/>')
        return (f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" '
                'keyTimes="0;0.44;0.50;0.88;0.94;1" values="0;0;1;1;0;0"/>')


    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 440" width="1200" height="440" role="img"
  aria-label="Pritesh Bhavsar. Building AI that government actually uses. CTO at Ankobia Group, Atlanta. Weekdays: courts, counties and the people they serve. Weekends: open models, Mac apps, robots and 3D printers.">
  <title>Pritesh Bhavsar · Building AI that government actually uses</title>
  <defs>
    <pattern id="grain" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="12" cy="12" r="1.1" fill="{th['dot']}"/>
    </pattern>
    <clipPath id="card"><rect x="1" y="1" width="1198" height="438" rx="28"/></clipPath>
  </defs>
  <rect x="1" y="1" width="1198" height="438" rx="28" fill="{th['panel']}" stroke="{th['line']}" stroke-width="1.5"/>
  <rect x="1" y="1" width="1198" height="438" fill="url(#grain)" clip-path="url(#card)"/>

  <g font-family="{MONO}" font-size="17" letter-spacing="2" fill="{th['ink3']}">
    <text x="72" y="104">HELLO, I'M</text>
  </g>
  <text x="68" y="182" font-family="{SANS}" font-size="78" font-weight="700" letter-spacing="-3" fill="{th['ink']}">Pritesh Bhavsar</text>
  <text x="72" y="236" font-family="{SANS}" font-size="31" font-weight="500" letter-spacing="-0.6" fill="{th['ink']}">Building AI that government <tspan fill="{th['civic']}" font-weight="700">actually uses.</tspan></text>
  <text x="72" y="276" font-family="{MONO}" font-size="18" fill="{th['ink3']}">CTO at Ankobia Group · Atlanta, GA</text>

  <line x1="72" x2="760" y1="318" y2="318" stroke="{th['line']}" stroke-width="1.5"/>
  <g font-family="{MONO}" font-size="19">
    <g>{toggle(True)}
      <text x="72" y="364" fill="{th['civic']}" font-weight="700">MON–FRI</text>
      <text x="196" y="364" fill="{th['ink2']}">courts, counties and the people they serve</text>
    </g>
    <g opacity="0">{toggle(False)}
      <text x="72" y="364" fill="{th['warm']}" font-weight="700">SAT–SUN</text>
      <text x="196" y="364" fill="{th['ink2']}">open models, Mac apps, robots, 3D printers</text>
    </g>
  </g>

  <g>{''.join(dots)}</g>
</svg>"""


# -------------------------------------------------------------------------- route
STATIONS = [
    # x, side, place, when, lines
    (110, "up", "Nashik, India", "the start",
     ["Hackathons, an IT degree, and a", "first startup: Xamut Technologies,", "the “Internet of Agriculture”."]),
    (330, "down", "Bridgeport, CT", "2017",
     ["MS in Computer Science. RISC Lab,", "two IEEE papers, president of the", "UB Robotics Club."]),
    (530, "up", "Las Vegas · CES", "2019",
     ["Connected the FURo-D robot to", "AWS RoboMaker for Amazon’s", "booth at CES."]),
    (740, "down", "Courts & counties", "2019 – 2026",
     ["Advanced Robot Solutions: SANDI,", "multilingual remote hearings,", "voice kiosks, and a book."]),
    (950, "up", "Atlanta, GA", "2026 →",
     ["CTO, Ankobia Group. Sensible AI", "for government that makes a", "real difference to people."]),
]


def route(th: dict) -> str:
    y = 210
    parts = []
    # track: dashed ocean crossing first, then solid line
    x0, x1 = STATIONS[0][0], STATIONS[1][0]
    parts.append(
        f'<path d="M{x0} {y} C {x0 + 70} {y + 70}, {x1 - 70} {y + 70}, {x1} {y}" fill="none" '
        f'stroke="{th["civic"]}" stroke-width="5" stroke-dasharray="2 12" stroke-linecap="round"/>'
    )
    mid = (x0 + x1) / 2
    parts.append(
        f'<text x="{mid}" y="{y + 82}" text-anchor="middle" font-family="{MONO}" font-size="13" '
        f'fill="{th["ink3"]}" letter-spacing="1">✈ THE BIG MOVE</text>'
    )
    last = STATIONS[-1][0]
    length = last - x1
    parts.append(
        f'<line x1="{x1}" x2="{last}" y1="{y}" y2="{y}" stroke="{th["civic"]}" stroke-width="8" '
        f'stroke-linecap="round" stroke-dasharray="{length}" stroke-dashoffset="0">'
        f'<animate attributeName="stroke-dashoffset" values="{length};{length};0" keyTimes="0;0.13;1" begin="0s" dur="3s" fill="freeze" '
        f'calcMode="spline" keySplines="0 0 1 1;0.4 0 0.2 1"/></line>'
    )
    # the open end: next stop
    parts.append(
        f'<line x1="{last}" x2="1150" y1="{y}" y2="{y}" stroke="{th["warm"]}" stroke-width="5" '
        f'stroke-dasharray="3 11" stroke-linecap="round"/>'
    )
    parts.append(
        f'<text x="1150" y="{y + 46}" text-anchor="end" font-family="{MONO}" font-size="14" '
        f'fill="{th["warm"]}" letter-spacing="1">NEXT STOP →</text>'
    )
    # a pulse that keeps travelling the line
    parts.append(
        f'<circle cx="0" cy="0" r="7" fill="{th["warm"]}" opacity="0">'
        f'<animateMotion dur="7s" begin="3s" repeatCount="indefinite" '
        f'path="M{x0} {y} C {x0 + 70} {y + 70}, {x1 - 70} {y + 70}, {x1} {y} L 1150 {y}"/>'
        f'<animate attributeName="opacity" dur="7s" begin="3s" repeatCount="indefinite" '
        f'keyTimes="0;0.05;0.9;1" values="0;0.9;0.9;0"/></circle>'
    )

    for i, (x, side, place, when, lines) in enumerate(STATIONS):
        begin = 0.3 + i * 0.55
        is_now = i == len(STATIONS) - 1
        ring = th["warm"] if is_now else th["civic"]
        parts.append(
            f'<g><animate attributeName="opacity" values="0;0;1;1" keyTimes="0;{begin / 4:.3f};{(begin + 0.5) / 4:.3f};1" begin="0s" dur="4s" fill="freeze"/>'
            f'<circle cx="{x}" cy="{y}" r="15" fill="{th["panel"]}" stroke="{ring}" stroke-width="6"/>'
        )
        if is_now:
            parts.append(
                f'<circle cx="{x}" cy="{y}" r="15" fill="none" stroke="{th["warm"]}" stroke-width="3">'
                f'<animate attributeName="r" values="15;34" dur="2.2s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0.8;0" dur="2.2s" repeatCount="indefinite"/></circle>'
            )
        tick_y2 = y - 38 if side == "up" else y + 38
        parts.append(f'<line x1="{x}" x2="{x}" y1="{y - 18 if side == "up" else y + 18}" y2="{tick_y2}" stroke="{th["line"]}" stroke-width="2"/>')
        if side == "up":
            base = y - 160
        else:
            base = y + 70
        anchor_x = x - 20 if i else x - 60
        parts.append(
            f'<text x="{anchor_x}" y="{base}" font-family="{MONO}" font-size="14" letter-spacing="1" '
            f'fill="{ring}" font-weight="700">{t(when.upper())}</text>'
            f'<text x="{anchor_x}" y="{base + 28}" font-family="{SANS}" font-size="22" font-weight="700" '
            f'fill="{th["ink"]}" letter-spacing="-0.4">{t(place)}</text>'
        )
        for k, ln in enumerate(lines):
            parts.append(
                f'<text x="{anchor_x}" y="{base + 54 + k * 21}" font-family="{SANS}" font-size="15.5" '
                f'fill="{th["ink2"]}">{t(ln)}</text>'
            )
        parts.append("</g>")

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 420" width="1200" height="420" role="img"
  aria-label="The route so far: Nashik, India; Bridgeport, Connecticut in 2017; CES Las Vegas in 2019; courts and counties with Advanced Robot Solutions 2019 to 2026; Atlanta in 2026 as CTO of Ankobia Group; next stop open.">
  <title>The route so far</title>
  <rect x="1" y="1" width="1198" height="418" rx="28" fill="{th['panel']}" stroke="{th['line']}" stroke-width="1.5"/>
  {''.join(parts)}
</svg>"""


# ---------------------------------------------------------------------- lab cards
# Smaller experiments, each with a looping scene on a little "screen".

STAGE_BG = "#121821"
STAGE_PART = "#1e2733"


def stage_pixel(a: str) -> str:
    blink = 'dur="4s" repeatCount="indefinite" keyTimes="0;0.45;0.48;0.51;1"'
    eye = lambda x: (
        f'<rect x="{x}" y="106" width="24" height="34" rx="10" fill="{a}">'
        f'<animate attributeName="height" values="34;34;3;34;34" {blink}/>'
        f'<animate attributeName="y" values="106;106;121.5;106;106" {blink}/></rect>'
    )
    arcs = "".join(
        f'<path d="M202 {133 - r} A{r} {r} 0 0 1 202 {133 + r}" fill="none" stroke="{a}" stroke-width="3" '
        f'stroke-linecap="round" opacity="0.5"><animate attributeName="opacity" values="0;0.9;0" dur="1.2s" '
        f'begin="{k * 0.3}s" repeatCount="indefinite"/></path>'
        for k, r in enumerate((8, 16))
    )
    return (
        f'<rect x="48" y="76" width="148" height="114" rx="22" fill="{STAGE_PART}" stroke="{a}" stroke-width="2.5"/>'
        f'<line x1="122" x2="122" y1="76" y2="58" stroke="{a}" stroke-width="3"/>'
        f'<circle cx="122" cy="54" r="6" fill="{a}"><animate attributeName="opacity" values="1;0.3;1" dur="2s" repeatCount="indefinite"/></circle>'
        f'<g><animateTransform attributeName="transform" type="translate" dur="6s" repeatCount="indefinite" '
        f'keyTimes="0;0.2;0.3;0.5;0.6;0.8;1" values="0 0;0 0;-10 0;-10 0;9 -3;9 -3;0 0"/>'
        f'{eye(84)}{eye(136)}</g>'
        f'<rect x="110" y="160" width="24" height="9" rx="4.5" fill="{a}">'
        f'<animate attributeName="width" values="24;40;16;34;24" dur="1.1s" repeatCount="indefinite"/>'
        f'<animate attributeName="x" values="110;102;114;105;110" dur="1.1s" repeatCount="indefinite"/></rect>'
        f'{arcs}'
        f'<text x="124" y="226" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="1.5" fill="#8b949e">LISTENING · SPEAKING</text>'
    )


def stage_airplay(a: str) -> str:
    glow = 'dur="4s" repeatCount="indefinite" keyTimes="0;0.35;0.5;0.9;1" values="0.12;0.12;0.9;0.9;0.12"'
    arcs = "".join(
        f'<path d="M78 {148 - r} A{r} {r} 0 0 1 {78 + r} 148" fill="none" stroke="{a}" stroke-width="3" '
        f'stroke-linecap="round" opacity="0.5"><animate attributeName="opacity" values="0;1;0" dur="1.5s" '
        f'begin="{k * 0.25}s" repeatCount="indefinite"/></path>'
        for k, r in enumerate((14, 26, 38))
    )
    return (
        f'<rect x="96" y="56" width="114" height="74" rx="8" fill="{STAGE_PART}" stroke="{a}" stroke-width="2.5"/>'
        f'<rect x="103" y="63" width="100" height="60" rx="4" fill="{a}" opacity="0.12"><animate attributeName="opacity" {glow}/></rect>'
        f'<path d="M146 82 L164 93 L146 104 Z" fill="{STAGE_BG}" opacity="0.12"><animate attributeName="opacity" {glow}/></path>'
        f'<rect x="141" y="130" width="24" height="6" fill="{STAGE_PART}"/><rect x="128" y="136" width="50" height="5" rx="2.5" fill="{STAGE_PART}"/>'
        f'<rect x="42" y="146" width="36" height="66" rx="8" fill="{STAGE_PART}" stroke="{a}" stroke-width="2.5"/>'
        f'<rect x="47" y="154" width="26" height="48" rx="3" fill="{a}" opacity="0.9"/>'
        f'<path d="M55 170 L66 178 L55 186 Z" fill="{STAGE_BG}"/>'
        f'{arcs}'
        f'<text x="124" y="236" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="1.5" fill="#8b949e">IPHONE → FIRE TV</text>'
    )


def stage_drive(a: str) -> str:
    cones = []
    for k in range(8):
        ang = math.radians(-90 + k * 45)
        half = math.radians(20)
        r = 78
        x1, y1 = 124 + r * math.cos(ang - half), 186 + r * math.sin(ang - half)
        x2, y2 = 124 + r * math.cos(ang + half), 186 + r * math.sin(ang + half)
        cones.append(
            f'<path d="M124 186 L{x1:.1f} {y1:.1f} A{r} {r} 0 0 1 {x2:.1f} {y2:.1f} Z" fill="{a}" opacity="0.08">'
            f'<animate attributeName="opacity" values="0.06;0.4;0.06" dur="2.4s" begin="{k * 0.3:.1f}s" repeatCount="indefinite"/></path>'
        )
    lane = (f'stroke="#cbd5e1" stroke-opacity="0.6" stroke-width="3" stroke-dasharray="14 14">'
            f'<animate attributeName="stroke-dashoffset" from="0" to="-28" dur="0.5s" repeatCount="indefinite"/>')
    return (
        f'<g clip-path="url(#stage)">'
        f'<rect x="52" y="22" width="144" height="226" fill="{STAGE_PART}"/>'
        f'<line x1="56" x2="56" y1="22" y2="248" stroke="#64748b" stroke-width="2"/>'
        f'<line x1="192" x2="192" y1="22" y2="248" stroke="#64748b" stroke-width="2"/>'
        f'<line x1="100" x2="100" y1="0" y2="270" {lane}</line>'
        f'<line x1="148" x2="148" y1="0" y2="270" {lane}</line>'
        f'<rect x="67" y="-50" width="22" height="40" rx="6" fill="#94a3b8">'
        f'<animate attributeName="y" from="-50" to="280" dur="3.2s" repeatCount="indefinite"/></rect>'
        f'{"".join(cones)}'
        f'<rect x="112" y="166" width="24" height="42" rx="7" fill="{a}"/>'
        f'<rect x="115" y="174" width="18" height="8" rx="2" fill="{STAGE_BG}"/>'
        f'<rect x="72" y="222" width="104" height="20" rx="6" fill="{STAGE_BG}" opacity="0.85"/>'
        f'<text x="124" y="236" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{a}">8 CAM · 168 FPS</text>'
        f'</g>'
    )


def stage_stt(a: str) -> str:
    bars = []
    rng = random.Random(3)
    for k in range(14):
        x = 42 + k * 12
        h1, h2, h3 = rng.uniform(6, 20), rng.uniform(24, 56), rng.uniform(8, 36)
        d = rng.uniform(0.7, 1.3)
        bars.append(
            f'<line x1="{x}" x2="{x}" y1="{88 - h1 / 2:.1f}" y2="{88 + h1 / 2:.1f}" stroke="{a}" stroke-width="6" stroke-linecap="round">'
            f'<animate attributeName="y1" values="{88 - h1 / 2:.1f};{88 - h2 / 2:.1f};{88 - h3 / 2:.1f};{88 - h1 / 2:.1f}" dur="{d:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y2" values="{88 + h1 / 2:.1f};{88 + h2 / 2:.1f};{88 + h3 / 2:.1f};{88 + h1 / 2:.1f}" dur="{d:.2f}s" repeatCount="indefinite"/></line>'
        )

    def words(widths, y, fill, t0, step):
        out, x = [], 42
        for k, w in enumerate(widths):
            t1 = t0 + k * step
            out.append(
                f'<rect x="{x}" y="{y}" width="{w}" height="10" rx="5" fill="{fill}">'
                f'<animate attributeName="opacity" dur="5s" repeatCount="indefinite" '
                f'keyTimes="0;{t1:.2f};{t1 + 0.03:.2f};0.92;1" values="0;0;1;1;0"/></rect>'
            )
            x += w + 6
        return "".join(out)

    return (
        f'{"".join(bars)}'
        f'<text x="42" y="146" font-family="{MONO}" font-size="11" letter-spacing="1.5" fill="#8b949e">FAST · INTERIM</text>'
        f'{words([22, 30, 16, 26, 20], 156, "#64748b", 0.05, 0.08)}'
        f'<text x="42" y="196" font-family="{MONO}" font-size="11" letter-spacing="1.5" fill="{a}">FINAL</text>'
        f'{words([24, 28, 18, 26, 22], 206, a, 0.55, 0.02)}'
    )


LAB = [
    dict(slug="Pixel", name="Pixel", tag="HARDWARE · ESP32 + PYTHON", light="#b7791f", dark="#fcc419",
         stage=stage_pixel,
         lines=["A tiny desk companion with an", "animated face. Whisper hears you,", "Gemma thinks, Piper talks back."],
         chips=["ESP32", "Ollama", "scale-to-zero"]),
    dict(slug="FireTV_AirPlay", name="AirPlay for Fire TV", tag="FIRE TV · JAVA", light="#4c4ad6", dark="#9c9af9",
         stage=stage_airplay,
         lines=["Turns a Fire TV into an AirPlay", "receiver. Mirror an iPhone, iPad", "or Mac, no Apple TV needed."],
         chips=["mirroring", "video", "music"]),
    dict(slug="tesla-fsd-distill", name="tesla-fsd-distill", tag="RESEARCH · PYTORCH + RUST", light="#c92a2a", dark="#ff8787",
         stage=stage_drive,
         lines=["An 8-camera driving model distilled", "into 7 MB, at 168 FPS on a CPU, in", "a Godot sim of Midtown Manhattan."],
         chips=["unofficial", "ONNX", "Godot 4.7"]),
    dict(slug="two_stt", name="two_stt", tag="SPEECH · PYTHON", light="#0b7285", dark="#66d9e8",
         stage=stage_stt,
         lines=["Two-pass speech-to-text: a fast", "Whisper for live captions, a bigger", "one for the final transcript."],
         chips=["faster-whisper", "FastAPI", "WebSocket"]),
]


def stage_card(c: dict, th: dict, mode: str) -> str:
    accent = c[mode]
    chips, cx = [], 252
    for label in c["chips"]:
        w = 16 + 7.9 * len(label)
        chips.append(
            f'<rect x="{cx:.0f}" y="206" width="{w:.0f}" height="28" rx="14" fill="{th["chip"]}" stroke="{th["line"]}"/>'
            f'<text x="{cx + w / 2:.1f}" y="225" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{th["ink2"]}">{t(label)}</text>'
        )
        cx += w + 8
    desc = "".join(
        f'<text x="252" y="{134 + i * 23}" font-family="{SANS}" font-size="16" fill="{th["ink2"]}">{t(ln)}</text>'
        for i, ln in enumerate(c["lines"])
    )
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 -6 612 282" width="612" height="282" role="img"
  aria-label="{t(c['name'])}: {t(' '.join(c['lines']))}">
  <title>{t(c['name'])}</title>
  <defs>
    <clipPath id="c"><rect x="1" y="1" width="598" height="268" rx="24"/></clipPath>
    <clipPath id="stage"><rect x="22" y="22" width="204" height="226" rx="18"/></clipPath>
  </defs>
  <rect x="1" y="1" width="598" height="268" rx="24" fill="{th['panel']}"/>
  <rect x="1" y="1" width="598" height="6" fill="{accent}" clip-path="url(#c)"/>
  <rect x="1" y="1" width="598" height="268" rx="24" fill="none" stroke="{th['line']}" stroke-width="1.5"/>
  <rect x="22" y="22" width="204" height="226" rx="18" fill="{STAGE_BG}"/>
  {c['stage'](c['dark'])}
  <text x="252" y="62" font-family="{MONO}" font-size="13" letter-spacing="1.5" font-weight="700" fill="{accent}">{t(c['tag'])}</text>
  <text x="252" y="96" font-family="{SANS}" font-size="28" font-weight="700" letter-spacing="-0.6" fill="{th['ink']}">{t(c['name'])}</text>
  <text x="572" y="40" text-anchor="end" font-family="{SANS}" font-size="22" fill="{th['ink3']}">↗</text>
  {desc}
  {''.join(chips)}
</svg>"""


# ------------------------------------------------------------------ workbench cards
# The main projects, each with its own looping scene, in the same layout as the lab.

def stage_printer(a: str) -> str:
    widths = [96, 88, 80, 74, 70, 70, 74, 80, 88, 96]
    n, dur, slots = len(widths), 7, 12
    layers = []
    for k, w in enumerate(widths):
        on = (k + 1) / slots
        layers.append(
            f'<rect x="{124 - w / 2}" y="{192 - k * 8}" width="{w}" height="6" rx="3" fill="{a}" opacity="0">'
            f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" '
            f'keyTimes="0;{on - 0.01:.3f};{on:.3f};0.96;1" values="0;0;1;1;0"/></rect>'
        )
    steps = [f"0 {-8 * k}" for k in range(n)] + [f"0 {-8 * n}", f"0 {-8 * n}"]
    kt = ";".join(f"{i / slots:.4f}" for i in range(slots))
    return (
        f'<rect x="44" y="200" width="160" height="8" rx="3" fill="{STAGE_PART}"/>'
        f'{"".join(layers)}'
        f'<g><animateTransform attributeName="transform" type="translate" dur="{dur}s" repeatCount="indefinite" '
        f'calcMode="discrete" keyTimes="{kt}" values="{";".join(steps)}"/>'
        f'<rect x="36" y="140" width="176" height="6" rx="3" fill="{STAGE_PART}"/>'
        f'<g><animateTransform attributeName="transform" type="translate" values="-44 0;44 0;-44 0" '
        f'dur="{dur / slots * 2:.3f}s" repeatCount="indefinite"/>'
        f'<rect x="110" y="146" width="28" height="22" rx="4" fill="{STAGE_PART}" stroke="{a}" stroke-width="2"/>'
        f'<path d="M114 168 H134 L130 180 H118 Z" fill="#475569"/>'
        f'<path d="M120 180 H128 L124 188 Z" fill="{a}"/></g></g>'
        f'<text x="124" y="236" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="1.5" fill="#8b949e">SLICE · PREVIEW · PRINT</text>'
    )


def stage_editor(a: str) -> str:
    dur = 6
    show = lambda t0, t1: (f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" '
                           f'keyTimes="0;{t0};{t0 + 0.03:.2f};{t1};{t1 + 0.03:.2f};1" values="0;0;1;1;0;0"/>')
    rows = [(80, [30, 46, 22, 36]), (102, [24, 44, 50]), (124, [40, 28, 34, 20]), (146, [26, 52, 30]), (168, [36, 22])]
    bars = []
    for y, ws in rows:
        x = 48
        for i, w in enumerate(ws):
            if y == 102 and i == 1:  # the word Elocutio fixes
                bars.append(
                    f'<rect x="{x}" y="{y}" width="{w}" height="8" rx="4" fill="#64748b">'
                    f'<animate attributeName="fill" dur="{dur}s" repeatCount="indefinite" '
                    f'keyTimes="0;0.6;0.63;0.95;1" values="#64748b;#64748b;{a};{a};#64748b"/></rect>'
                    f'<path d="M{x} {y + 13} q3 -3 6 0 t6 0 t6 0 t6 0 t6 0 t6 0 t6 0" fill="none" stroke="#ff6b6b" '
                    f'stroke-width="2" opacity="0">{show(0.15, 0.6)}</path>'
                )
            else:
                bars.append(f'<rect x="{x}" y="{y}" width="{w}" height="8" rx="4" fill="#475569"/>')
            x += w + 7
    return (
        f'<rect x="34" y="44" width="180" height="152" rx="12" fill="{STAGE_PART}"/>'
        f'<circle cx="48" cy="58" r="4" fill="#ff6b6b"/><circle cx="61" cy="58" r="4" fill="#fcc419"/><circle cx="74" cy="58" r="4" fill="#51cf66"/>'
        f'{"".join(bars)}'
        f'<rect x="114" y="176" width="2" height="12" fill="{a}"><animate attributeName="opacity" values="1;1;0;0" dur="1s" repeatCount="indefinite"/></rect>'
        f'<g opacity="0">{show(0.3, 0.6)}'
        f'<rect x="74" y="118" width="112" height="34" rx="8" fill="#0b0f14" stroke="{a}" stroke-width="2"/>'
        f'<rect x="84" y="131" width="50" height="8" rx="4" fill="{a}"/>'
        f'<text x="174" y="140" text-anchor="end" font-family="{MONO}" font-size="12" fill="{a}">↵</text></g>'
        f'<text x="124" y="226" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="1.5" fill="#8b949e">CATCH · SUGGEST · FIX</text>'
    )


def stage_monitor(a: str) -> str:
    rng = random.Random(11)
    width = 140
    pts = [(52 + i * 7, 186 - rng.uniform(4, 30)) for i in range(2 * width // 7 + 2)]
    pts[-1] = (pts[-1][0], pts[width // 7][1])
    line = " ".join(f"{x:.0f},{y:.1f}" for x, y in pts)
    cores = []
    for k in range(8):
        hs = [rng.uniform(4, 18) for _ in range(3)]
        d = rng.uniform(0.9, 1.6)
        cores.append(
            f'<rect x="{56 + k * 17}" y="{216 - hs[0]:.1f}" width="11" height="{hs[0]:.1f}" rx="2" fill="{a}" opacity="0.8">'
            f'<animate attributeName="height" values="{hs[0]:.1f};{hs[1]:.1f};{hs[2]:.1f};{hs[0]:.1f}" dur="{d:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{216 - hs[0]:.1f};{216 - hs[1]:.1f};{216 - hs[2]:.1f};{216 - hs[0]:.1f}" dur="{d:.2f}s" repeatCount="indefinite"/></rect>'
        )
    return (
        f'<defs><clipPath id="spark"><rect x="52" y="150" width="{width}" height="40"/></clipPath></defs>'
        f'<rect x="38" y="40" width="172" height="190" rx="14" fill="{STAGE_PART}"/>'
        f'<path d="M84 118 A40 40 0 0 1 164 118" fill="none" stroke="#334155" stroke-width="9" stroke-linecap="round"/>'
        f'<path d="M84 118 A40 40 0 0 1 164 118" fill="none" stroke="{a}" stroke-width="9" stroke-linecap="round" '
        f'stroke-dasharray="126" stroke-dashoffset="80"><animate attributeName="stroke-dashoffset" '
        f'values="80;30;60;20;80" dur="5s" repeatCount="indefinite"/></path>'
        f'<line x1="124" y1="118" x2="124" y2="88" stroke="#e6edf3" stroke-width="3" stroke-linecap="round">'
        f'<animateTransform attributeName="transform" type="rotate" values="-50 124 118;20 124 118;-15 124 118;40 124 118;-50 124 118" '
        f'dur="5s" repeatCount="indefinite"/></line>'
        f'<circle cx="124" cy="118" r="5" fill="#e6edf3"/>'
        f'<text x="124" y="140" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="1.5" fill="#8b949e">CPU</text>'
        f'<g clip-path="url(#spark)"><polyline points="{line}" fill="none" stroke="{a}" stroke-width="2.5" stroke-linejoin="round">'
        f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{-(width // 7) * 7} 0" dur="4s" repeatCount="indefinite"/>'
        f'</polyline></g>'
        f'{"".join(cores)}'
    )


def stage_chat(a: str) -> str:
    dur = 8
    def show(t0):
        return (f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" '
                f'keyTimes="0;{t0:.2f};{t0 + 0.04:.2f};0.93;0.97;1" values="0;0;1;1;0;0"/>')
    def typing(x, y, t0, t1):
        dots = "".join(f'<circle cx="{x + 14 + i * 11}" cy="{y + 14}" r="3" fill="{a}"/>' for i in range(3))
        return (f'<g opacity="0"><animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" '
                f'keyTimes="0;{t0:.2f};{t0 + 0.02:.2f};{t1:.2f};{t1 + 0.02:.2f};1" values="0;0;1;1;0;0"/>'
                f'<rect x="{x}" y="{y}" width="56" height="28" rx="12" fill="{STAGE_PART}" stroke="{a}" stroke-width="1.5"/>{dots}</g>')
    def user(x, y, w, t0, bars):
        inner = "".join(f'<rect x="{x + 12}" y="{y + 10 + i * 11}" width="{bw}" height="6" rx="3" fill="#94a3b8"/>'
                        for i, bw in enumerate(bars))
        h = 14 + 11 * len(bars)
        return (f'<g opacity="0">{show(t0)}<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#334155"/>{inner}</g>')
    def ai(x, y, w, text, t0):
        return (f'<g opacity="0">{show(t0)}<rect x="{x}" y="{y}" width="{w}" height="30" rx="12" fill="{STAGE_PART}" '
                f'stroke="{a}" stroke-width="2"/><text x="{x + 14}" y="{y + 20}" font-family="{SANS}" font-size="14" '
                f'font-weight="700" fill="{a}">{t(text)}</text></g>')
    return (
        user(102, 40, 104, 0.04, [80, 56])
        + typing(38, 90, 0.14, 0.24) + ai(38, 90, 86, "Says who?", 0.26)
        + user(118, 132, 88, 0.42, [62])
        + typing(38, 174, 0.52, 0.62) + ai(38, 174, 118, "What if not?", 0.64)
        + f'<text x="124" y="232" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="1.5" fill="#8b949e">ASK · TEST · REFINE</text>'
    )


def stage_spine(a: str) -> str:
    dur = 6
    kt = "0;0.3;0.45;0.65;0.8;1"
    bad, good = "#ff6b6b", "#69db7c"
    parts = []
    for i in range(8):
        y = 92 + i * 14
        up = 108
        slouch = 108 - 20 * math.sin(math.pi * i / 7) + 26 * (1 - i / 7) ** 2
        parts.append(
            f'<ellipse cx="{up}" cy="{y}" rx="{7 + i * 0.6:.1f}" ry="4.5" fill="{good}">'
            f'<animate attributeName="cx" dur="{dur}s" repeatCount="indefinite" keyTimes="{kt}" '
            f'values="{up};{up};{slouch:.1f};{slouch:.1f};{up};{up}"/>'
            f'<animate attributeName="fill" dur="{dur}s" repeatCount="indefinite" keyTimes="{kt}" '
            f'values="{good};{good};{bad};{bad};{good};{good}"/></ellipse>'
        )
    def label(text, color, vals):
        return (f'<text x="124" y="236" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="1.5" '
                f'fill="{color}" opacity="{vals[0]}"><animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" '
                f'keyTimes="{kt}" values="{";".join(vals)}"/>{text}</text>')
    return (
        f'<rect x="150" y="150" width="62" height="5" rx="2.5" fill="{STAGE_PART}"/>'
        f'<rect x="186" y="104" width="7" height="46" rx="2" fill="{STAGE_PART}"/>'
        f'<rect x="78" y="206" width="66" height="7" rx="3.5" fill="{STAGE_PART}"/>'
        f'<circle cx="112" cy="66" r="15" fill="none" stroke="{a}" stroke-width="3">'
        f'<animate attributeName="cx" dur="{dur}s" repeatCount="indefinite" keyTimes="{kt}" values="112;112;142;142;112;112"/>'
        f'<animate attributeName="cy" dur="{dur}s" repeatCount="indefinite" keyTimes="{kt}" values="66;66;76;76;66;66"/></circle>'
        f'{"".join(parts)}'
        + label("UPRIGHT", good, ["1", "1", "0", "0", "1", "1"])
        + label("PRETZEL ALERT", bad, ["0", "0", "1", "1", "0", "0"])
    )


def stage_tv(a: str) -> str:
    tiles = ["#ff6b6b", "#fcc419", "#51cf66", "#4dabf7", "#cc5de8"]
    row = "".join(f'<rect x="{46 + i * 32}" y="124" width="26" height="20" rx="5" fill="{c}" opacity="0.75"/>'
                  for i, c in enumerate(tiles))
    return (
        f'<rect x="28" y="40" width="192" height="134" rx="12" fill="#0b0f14" stroke="#334155" stroke-width="3"/>'
        f'<rect x="38" y="50" width="172" height="62" rx="7" fill="{a}" opacity="0.85">'
        f'<animate attributeName="fill" values="{a};#4dabf7;#cc5de8;{a}" dur="9s" repeatCount="indefinite"/></rect>'
        f'<rect x="48" y="88" width="64" height="8" rx="4" fill="#ffffff" opacity="0.9"/>'
        f'<rect x="48" y="100" width="40" height="5" rx="2.5" fill="#ffffff" opacity="0.6"/>'
        f'{row}'
        f'<rect x="43" y="121" width="32" height="26" rx="7" fill="none" stroke="#ffffff" stroke-width="2.5">'
        f'<animateTransform attributeName="transform" type="translate" dur="6s" repeatCount="indefinite" '
        f'keyTimes="0;0.15;0.2;0.35;0.4;0.55;0.6;0.75;0.8;1" calcMode="spline" '
        f'keySplines="0 0 1 1;.4 0 .2 1;0 0 1 1;.4 0 .2 1;0 0 1 1;.4 0 .2 1;0 0 1 1;.4 0 .2 1;.4 0 .2 1" '
        f'values="0 0;0 0;32 0;32 0;64 0;64 0;96 0;96 0;128 0;0 0"/></rect>'
        f'<rect x="100" y="178" width="48" height="5" rx="2.5" fill="{STAGE_PART}"/>'
        f'<text x="124" y="230" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="1.5" fill="#8b949e">TOP SHELF · NO ADS</text>'
    )


CARDS = [
    dict(slug="anycubic-slicer-mcp", name="anycubic-slicer-mcp", tag="AGENT TOOLING · PYTHON",
         light="#d9480f", dark="#ff922b", stage=stage_printer,
         lines=["Lets Claude, Cursor or any MCP", "client slice, preview, diagnose and", "tune 3D prints, then send them."],
         chips=["35 tools", "PyPI", "MCP Registry"]),
    dict(slug="elocutio", name="Elocutio", tag="WRITING · RUST + SWIFT",
         light="#3b3fb6", dark="#8c8ff5", stage=stage_editor,
         lines=["A private, open-source writing", "companion for macOS. Local rules", "offline, a model you choose."],
         chips=["pre-alpha", "Ollama-ready", "Apache-2.0"]),
    dict(slug="Telltale", name="Telltale", tag="MAC APP · SWIFTUI",
         light="#0b7a5c", dark="#3ddc97", stage=stage_monitor,
         lines=["A featherweight menu-bar monitor:", "CPU, GPU, memory, battery, network,", "temperatures and fans."],
         chips=["~13 MB idle", "~0% CPU", "MIT"]),
    dict(slug="socratic-thinking", name="socratic-thinking", tag="AGENT SKILL",
         light="#b4532a", dark="#f0946a", stage=stage_chat,
         lines=["Turns an AI assistant from a polite", "yes-man into a Socratic partner", "that tests your ideas."],
         chips=["Claude Code", "Antigravity", "Codex"]),
    dict(slug="pretzel", name="Pretzel", tag="MAC APP · ON-DEVICE VISION",
         light="#c2362b", dark="#ff7a66", stage=stage_spine,
         lines=["A local-first posture coach with a", "3D spine mirror and voice-guided", "stretches. Frames stay on your Mac."],
         chips=["MediaPipe", "100% local", "MIT"]),
    dict(slug="AppleFireOS", name="AppleFireOS", tag="FIRE TV · NATIVE JAVA",
         light="#c21f4a", dark="#ff6b8b", stage=stage_tv,
         lines=["A tvOS-style home screen for Fire", "TV: Top Shelf, Control Center,", "no ads, no tracking."],
         chips=["~275 KB APK", "60 fps", "no Gradle"]),
]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for mode, th in THEMES.items():
        write(f"hero-{mode}.svg", hero(th))
        write(f"route-{mode}.svg", route(th))
        for c in CARDS:
            write(f"card-{c['slug'].lower()}-{mode}.svg", stage_card(c, th, mode))
        for c in LAB:
            write(f"lab-{c['slug'].lower()}-{mode}.svg", stage_card(c, th, mode))
    print("wrote", len(list(OUT.glob("*.svg"))), "files to", OUT)


if __name__ == "__main__":
    main()
