#!/usr/bin/env python3
"""Build assets/header.svg: name + a phased-array ultrasonic sector scan (S-scan).

Fonts (SIL OFL) are subset to the glyphs used and embedded, so GitHub renders
them exactly; GitHub serves README images through a proxy that blocks remote fonts.
Run with a Python that has fontTools:  python3 scripts/make-header.py
"""
import base64, io, math, random
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path.home() / ".claude/skills/canvas-design/canvas-fonts"

W, H = 1280, 340
NAME = "Jacob Cowan"
LINES = ["InfinityKeys: one vault, one key,",
         "every AI provider."]

# Palette: plate steel, mill scale, bare metal, and the S-scan amplitude scale.
STEEL, SCALE, METAL, MUTED = "#26313B", "#3A4650", "#E9EEF2", "#A9B5BF"
CMAP = [(0.00, "#22384F"), (0.22, "#2B62B8"), (0.42, "#2DAFC6"), (0.58, "#47BF86"),
        (0.74, "#E6D13B"), (0.88, "#EF8A2D"), (1.00, "#E0392F")]


def font_face(path, family, text):
    opts = subset.Options(); opts.flavor = "woff"; opts.layout_features = ["kern", "liga"]
    f = TTFont(path); s = subset.Subsetter(opts)
    s.populate(text=text); s.subset(f)
    buf = io.BytesIO(); f.flavor = "woff"; f.save(buf)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"@font-face{{font-family:'{family}';src:url(data:font/woff;base64,{b64}) format('woff');}}"


def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def cmap(a):
    a = max(0.0, min(1.0, a))
    for (p0, c0), (p1, c1) in zip(CMAP, CMAP[1:]):
        if a <= p1:
            t = (a - p0) / (p1 - p0); r0, r1 = hexrgb(c0), hexrgb(c1)
            return "#%02X%02X%02X" % tuple(round(x + (y - x) * t) for x, y in zip(r0, r1))
    return CMAP[-1][1]


# ---- S-scan geometry: probe on the steel surface, beam swept 30..75 deg from normal.
AX, AY = 790, 58                     # probe exit point on the surface line
R0, R1 = 14, 420                     # sound path drawn (px)
A0, A1 = 35, 70                      # refracted angles (deg from vertical)
BACKWALL_Y = 292                     # back wall, a straight line with true-depth display
FLAW = (998, 182)                   # the one indication
NA, NR = 60, 60                      # angle and range cells
LEVELS = 16
rng = random.Random(7)


def amplitude(x, y, ang):
    a = 0.03 + rng.random() * 0.09                                   # grain noise
    a += 0.55 * math.exp(-((y - BACKWALL_Y) / 7.0) ** 2) * (0.75 + 0.25 * math.cos(math.radians(ang - 45) * 3))
    dx, dy = (x - FLAW[0]) / 26.0, (y - FLAW[1]) / 11.0                # elongated, like a lack-of-fusion
    a += 1.05 * math.exp(-(dx * dx + dy * dy))
    a += 0.12 * math.exp(-((y - AY) / 10.0) ** 2)                      # near-surface ring-down
    return a


def pt(r, ang):
    t = math.radians(ang)
    return AX + r * math.sin(t), AY + r * math.cos(t)


buckets = {i: [] for i in range(LEVELS)}
for i in range(NA):
    a0 = A0 + (A1 - A0) * i / NA; a1 = A0 + (A1 - A0) * (i + 1) / NA
    for j in range(NR):
        r0 = R0 + (R1 - R0) * j / NR; r1 = R0 + (R1 - R0) * (j + 1) / NR
        cx, cy = pt((r0 + r1) / 2, (a0 + a1) / 2)
        if cy > BACKWALL_Y + 10:      # sound does not go past the back wall
            continue
        lvl = min(LEVELS - 1, int(amplitude(cx, cy, (a0 + a1) / 2) * LEVELS))
        p = [pt(r0, a0), pt(r1, a0), pt(r1, a1), pt(r0, a1)]
        buckets[lvl].append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in p) + "Z")

cells = "".join(f'<path fill="{cmap((k + 0.5) / LEVELS)}" d="{"".join(d)}"/>'
                for k, d in buckets.items() if d)

css = (font_face(FONTS / "BigShoulders-Bold.ttf", "BS", NAME)
       + font_face(FONTS / "InstrumentSans-Regular.ttf", "IS", "".join(LINES)) + f"""
.name{{font-family:'BS',Impact,sans-serif;font-weight:700;font-size:118px;fill:{METAL};letter-spacing:.5px}}
.line{{font-family:'IS',-apple-system,'Segoe UI',sans-serif;font-size:25px;fill:{MUTED}}}
.pulse{{transform-origin:{AX}px {AY}px;animation:pulse 1.6s cubic-bezier(.2,.7,.2,1) .25s both}}
@keyframes pulse{{from{{transform:scale(0)}}to{{transform:scale(1)}}}}
@media (prefers-reduced-motion:reduce){{.pulse{{animation:none}}}}""")

# The back wall truncates the fan; a radial mask grows from the probe.
fan_outline = [pt(R0, A0)] + [pt(R1, A0 + (A1 - A0) * k / 48) for k in range(49)] + [pt(R0, A1)]
fan_d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in fan_outline) + "Z"

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">Jacob Cowan</title>
<desc id="d">{LINES[0]} {LINES[1]} Beside the text, a phased-array ultrasonic sector scan shows a back-wall echo and one flaw indication.</desc>
<style>{css}</style>
<defs>
  <clipPath id="fan"><path d="{fan_d}"/></clipPath>
  <clipPath id="steel"><rect x="0" y="{AY}" width="{W}" height="{BACKWALL_Y + 10 - AY}"/></clipPath>
  <mask id="reveal"><circle class="pulse" cx="{AX}" cy="{AY}" r="{R1 + 10}" fill="#fff"/></mask>
</defs>
<rect width="{W}" height="{H}" rx="12" fill="{STEEL}"/>
<g clip-path="url(#steel)"><g clip-path="url(#fan)" mask="url(#reveal)">{cells}</g></g>
<line x1="{AX - 96}" y1="{AY}" x2="{W - 40}" y2="{AY}" stroke="{SCALE}" stroke-width="2"/>
<line x1="{AX - 96}" y1="{BACKWALL_Y}" x2="{W - 40}" y2="{BACKWALL_Y}" stroke="{SCALE}" stroke-width="1.5" stroke-dasharray="2 6"/>
<path d="M{AX - 34} {AY - 2}L{AX - 22} {AY - 24}H{AX + 26}L{AX + 14} {AY - 2}Z" fill="{SCALE}"/>
<line x1="{FLAW[0] - 70}" y1="{FLAW[1]}" x2="{FLAW[0] + 70}" y2="{FLAW[1]}" stroke="#E6D13B" stroke-width="1.5" stroke-dasharray="6 5" opacity=".9"/>
<text class="name" x="64" y="168">{NAME}</text>
<text class="line" x="66" y="222">{LINES[0]}</text>
<text class="line" x="66" y="258">{LINES[1]}</text>
</svg>
"""
out = ROOT / "assets/header.svg"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(svg)
print(f"wrote {out} ({len(svg) // 1024} KB, {sum(len(v) for v in buckets.values())} cells)")
