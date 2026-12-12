#!/usr/bin/env python3
"""Slightly Autonomous drawing set: the profile graphics and per-repository banners.

Every graphic is generated, never hand-edited, so the whole set stays on one grid, one palette and one type
scale. Standard library only (Python 3.9+).

    python3 tools/sa_graphics.py profile                 # profile/assets/*.svg
    python3 tools/sa_graphics.py banner --code SA-01 --name TALOS \\
        --subtitle "Local-first spatial security platform" --domains S-03,S-04 --out banner.svg

The conventions it encodes are written down in standards/VISUAL.md.
"""
import argparse
import math
import os
from typing import Iterable, List, Sequence, Tuple

# ---- palette (standards/VISUAL.md) --------------------------------------------------------------------------
GROUND = "#0B0D0E"      # the drawing sheet
PANEL = "#101416"       # a station or title block
GRID_FINE = "#151A1D"
GRID_MAJOR = "#1D2428"
RULE = "#2A3337"        # frames, connectors
METAL = "#5E6A70"       # annotations
STEEL = "#8C979D"       # secondary text
BRIGHT = "#E2E6E8"      # titles
PHOSPHOR = "#4BE38A"    # live status only: a signal, never decoration
PHOSPHOR_DIM = "#2C8A55"
AMBER = "#D9A441"       # caution only

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

DOMAINS = {
    "S-00": "COMMAND",
    "S-01": "INTELLIGENCE",
    "S-02": "INFRASTRUCTURE",
    "S-03": "MACHINERY",
    "S-04": "OBSERVATION",
}

REVISION = "REV 2026.12"


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x: float, y: float, s: str, size: float = 12, fill: str = STEEL, anchor: str = "start",
         weight: str = "400", spacing: float = 0, extra: str = "") -> str:
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{MONO}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{ls}{extra}>{esc(s)}</text>')


def defs(extra: str = "") -> str:
    return f"""<defs>
  <pattern id="fine" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M16 0H0V16" fill="none" stroke="{GRID_FINE}" stroke-width="1"/></pattern>
  <pattern id="major" width="80" height="80" patternUnits="userSpaceOnUse"><path d="M80 0H0V80" fill="none" stroke="{GRID_MAJOR}" stroke-width="1"/></pattern>
  <radialGradient id="vignette" cx="50%" cy="45%" r="75%"><stop offset="0.55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.55"/></radialGradient>
  <filter id="glow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 1L9 5L0 9" fill="none" stroke="{STEEL}" stroke-width="1.4"/></marker>
  {extra}
</defs>"""


def sheet(w: int, h: int, inset: int = 16) -> str:
    """Ground, two grids, a vignette, the frame with ruler ticks, and registration marks in the corners."""
    out = [f'<rect width="{w}" height="{h}" fill="{GROUND}"/>',
           f'<rect width="{w}" height="{h}" fill="url(#fine)"/>',
           f'<rect width="{w}" height="{h}" fill="url(#major)"/>',
           f'<rect width="{w}" height="{h}" fill="url(#vignette)"/>',
           f'<rect x="{inset}" y="{inset}" width="{w - 2 * inset}" height="{h - 2 * inset}" fill="none" stroke="{RULE}" stroke-width="1"/>']
    ticks: List[str] = []
    for x in range(inset + 16, w - inset, 16):
        long_ = (x - inset) % 80 == 0
        ln = 7 if long_ else 3
        ticks.append(f"M{x} {inset}v{ln}M{x} {h - inset}v-{ln}")
    for y in range(inset + 16, h - inset, 16):
        long_ = (y - inset) % 80 == 0
        ln = 7 if long_ else 3
        ticks.append(f"M{inset} {y}h{ln}M{w - inset} {y}h-{ln}")
    out.append(f'<path d="{"".join(ticks)}" stroke="{RULE}" stroke-width="1"/>')
    c = 10
    for (x, y) in ((inset, inset), (w - inset, inset), (inset, h - inset), (w - inset, h - inset)):
        out.append(f'<path d="M{x - c} {y}h{2 * c}M{x} {y - c}v{2 * c}" stroke="{METAL}" stroke-width="1"/>'
                   f'<circle cx="{x}" cy="{y}" r="4" fill="none" stroke="{METAL}" stroke-width="1"/>')
    return "\n".join(out)


def led(x: float, y: float, period_s: float = 2.6, r: float = 3.5) -> str:
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{PHOSPHOR}" filter="url(#glow)">'
            f'<animate attributeName="opacity" values="1;0.35;1" dur="{period_s}s" repeatCount="indefinite"/></circle>')


def pulse(path_id: str, dur_s: float, begin_s: float = 0, r: float = 3.5, reverse: bool = False) -> str:
    kp = ' keyPoints="1;0" keyTimes="0;1" calcMode="linear"' if reverse else ""
    return (f'<circle r="{r}" fill="{PHOSPHOR}" filter="url(#glow)">'
            f'<animateMotion dur="{dur_s}s" begin="{begin_s}s" repeatCount="indefinite"{kp}><mpath href="#{path_id}"/></animateMotion></circle>')


def ring_path(cx: float, cy: float, r: float, start_deg: float = -90) -> str:
    a = math.radians(start_deg)
    x0, y0 = cx + r * math.cos(a), cy + r * math.sin(a)
    x1, y1 = cx - r * math.cos(a), cy - r * math.sin(a)
    return f"M{x0:.2f} {y0:.2f}A{r} {r} 0 1 1 {x1:.2f} {y1:.2f}A{r} {r} 0 1 1 {x0:.2f} {y0:.2f}"


def svg(w: int, h: int, title: str, desc: str, body: Iterable[str], extra_defs: str = "") -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">\n'
            f'<title id="t">{esc(title)}</title>\n<desc id="d">{esc(desc)}</desc>\n'
            f'{defs(extra_defs)}\n{sheet(w, h)}\n' + "\n".join(body) + "\n</svg>\n")


# ---- the recursive mark ------------------------------------------------------------------------------------
PHI = 0.618


def recursive_mark(cx: float, cy: float, r: float, labels: bool = True, lit: Sequence[str] = ()) -> List[str]:
    """Five stations on a ring, and inside it the same ring again at 0.618 scale, four times over:
    the machine that builds the next machine. Lit stations (by designation) burn phosphor."""
    out: List[str] = []
    # crosshair and its dimension ticks
    ext = r + 26
    out.append(f'<path d="M{cx - ext} {cy}H{cx + ext}M{cx} {cy - ext}V{cy + ext}" stroke="{RULE}" stroke-width="1" stroke-dasharray="2 4"/>')
    radii = [r * (PHI ** k) for k in range(4)]
    for k, rk in enumerate(radii):
        rot = -90 + (36 if k % 2 else 0)
        pid = f"ring{k}-{int(cx)}"
        out.append(f'<path id="{pid}" d="{ring_path(cx, cy, rk, rot)}" fill="none" stroke="{STEEL if k == 0 else RULE}" stroke-width="{1.2 if k == 0 else 1}"/>')
        for i in range(5):
            a = math.radians(rot + 72 * i)
            x, y = cx + rk * math.cos(a), cy + rk * math.sin(a)
            if k == 0:
                code = f"S-0{i}"
                on = code in lit
                out.append(f'<path d="M{cx} {cy}L{x:.2f} {y:.2f}" stroke="{RULE}" stroke-width="1" stroke-dasharray="1 3"/>')
                out.append(f'<rect x="{x - 5:.2f}" y="{y - 5:.2f}" width="10" height="10" fill="{GROUND}" stroke="{PHOSPHOR if on else BRIGHT}" stroke-width="1.2" transform="rotate(45 {x:.2f} {y:.2f})"/>')
                if on:
                    out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2" fill="{PHOSPHOR}" filter="url(#glow)"/>')
                if labels:
                    lx, ly = cx + (rk + 20) * math.cos(a), cy + (rk + 20) * math.sin(a)
                    anchor = "middle" if abs(math.cos(a)) < 0.3 else ("start" if math.cos(a) > 0 else "end")
                    dy = -4 if math.sin(a) < -0.9 else (12 if math.sin(a) > 0.5 else 4)
                    out.append(text(lx, ly + dy, f"{code} {DOMAINS[code]}", 10.5, PHOSPHOR if on else STEEL, anchor, spacing=1.2))
            else:
                out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{2.4 - 0.4 * k:.1f}" fill="{GROUND}" stroke="{STEEL}" stroke-width="1"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="3" fill="{PHOSPHOR}" filter="url(#glow)"/>')
    out.append(pulse(f"ring0-{int(cx)}", 16))
    out.append(pulse(f"ring1-{int(cx)}", 10, reverse=True, r=2.6))
    out.append(pulse(f"ring2-{int(cx)}", 6.2, r=2))
    return out


# ---- profile graphics --------------------------------------------------------------------------------------
def banner_profile() -> str:
    w, h = 1280, 320
    b: List[str] = []
    b.append(f'<rect x="48" y="58" width="28" height="3" fill="{PHOSPHOR}"/>')
    b.append(text(88, 63, "PERSONAL RESEARCH & FABRICATION SYSTEMS", 11.5, STEEL, spacing=3))
    b.append(text(46, 128, "SLIGHTLY", 56, BRIGHT, weight="700", spacing=8))
    b.append(text(46, 190, "AUTONOMOUS", 56, BRIGHT, weight="700", spacing=8))
    b.append(text(48, 230, "Build things. Build the things that build things.", 16, STEEL))
    b.append(f'<path d="M48 252H560" stroke="{RULE}" stroke-width="1"/>')
    b.append(led(54, 276))
    b.append(text(68, 280, "STATUS: UNDER CONTINUOUS CONSTRUCTION", 10.5, PHOSPHOR, spacing=1.5))
    b.append(text(380, 280, "OVERSIGHT: HUMAN", 10.5, METAL, spacing=1.5))
    b.append(text(520, 280, "AUTONOMY: SLIGHT", 10.5, METAL, spacing=1.5))
    b += recursive_mark(1010, 160, 104)
    b.append(text(1248, 296, f"DWG SA-000  ·  {REVISION}  ·  SCALE 1 : 0.618 RECURSIVE", 9.5, METAL, "end", spacing=1))
    return svg(w, h, "Slightly Autonomous",
               "Personal research and fabrication systems. Build things. Build the things that build things. "
               "A schematic mark of five subsystems on a ring, repeated inside itself at decreasing scale.", b)


def station(cx: float, cy: float, w: float, h: float, code: str, name: str, lines: Sequence[str],
            accent: bool = False) -> List[str]:
    x, y = cx - w / 2, cy - h / 2
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PANEL}" stroke="{PHOSPHOR_DIM if accent else RULE}" stroke-width="1"/>',
           f'<path d="M{x} {y + 8}V{y}H{x + 8}M{x + w - 8} {y}H{x + w}V{y + 8}M{x} {y + h - 8}V{y + h}H{x + 8}M{x + w - 8} {y + h}H{x + w}V{y + h - 8}" fill="none" stroke="{STEEL}" stroke-width="1.4"/>',
           text(x + 16, y + 24, code, 10.5, PHOSPHOR if accent else METAL, spacing=2),
           text(x + 16, y + 46, name, 17, BRIGHT, weight="700", spacing=3)]
    for i, ln in enumerate(lines):
        out.append(text(x + 16, y + 68 + 17 * i, ln, 11.5, STEEL))
    return out


def chevron(x: float, y: float, direction: str) -> str:
    d = {"left": f"M{x + 5} {y - 5}L{x} {y}L{x + 5} {y + 5}", "right": f"M{x - 5} {y - 5}L{x} {y}L{x - 5} {y + 5}",
         "up": f"M{x - 5} {y + 5}L{x} {y}L{x + 5} {y + 5}", "down": f"M{x - 5} {y - 5}L{x} {y}L{x + 5} {y - 5}"}[direction]
    return f'<path d="{d}" fill="none" stroke="{BRIGHT}" stroke-width="1.6"/>'


def architecture() -> str:
    w, h = 1280, 760
    b: List[str] = []
    b.append(text(48, 56, "DWG SA-001  ·  SYSTEM ARCHITECTURE", 11, STEEL, spacing=2.5))
    b.append(text(1232, 56, "INTENT → INTELLIGENCE → EXECUTION → OBSERVATION → LEARNING", 10.5, METAL, "end", spacing=1.2))
    # S-00, above the loop
    b += station(640, 128, 420, 104, "S-00", "COMMAND", ["Human intent · objectives · consequential decisions", "Defines why. The system works out how."], accent=True)
    b.append(led(825, 96))
    b.append(text(816, 100, "OVERSIGHT", 9.5, PHOSPHOR, "end", spacing=1.5))
    b.append(f'<path d="M640 180V228" stroke="{STEEL}" stroke-width="1.2" marker-end="url(#arrow)"/>')
    b.append(text(652, 210, "INTENT", 10, STEEL, spacing=2))
    # the loop (counter-clockwise: plan, execute, measure, learn)
    loop = "M640 240H350A140 140 0 0 0 350 520H930A140 140 0 0 0 930 240Z"
    b.append(f'<path id="loop" d="{loop}" fill="none" stroke="{STEEL}" stroke-width="1.4"/>')
    b.append(f'<path d="{loop}" fill="none" stroke="{PHOSPHOR}" stroke-opacity="0.10" stroke-width="7"/>')
    b.append(f'<circle cx="640" cy="240" r="5" fill="{GROUND}" stroke="{BRIGHT}" stroke-width="1.4"/>')
    for (x, y, d) in ((470, 240, "left"), (430, 520, "right"), (850, 520, "right"), (810, 240, "left")):
        b.append(chevron(x, y, d))
    b.append(text(470, 230, "PLAN", 10, STEEL, "middle", spacing=2))
    b.append(text(300, 548, "EXECUTE", 10, STEEL, "middle", spacing=2))
    b.append(text(980, 548, "MEASURE", 10, STEEL, "middle", spacing=2))
    b.append(text(810, 230, "LEARN", 10, STEEL, "middle", spacing=2))
    for k in range(3):
        b.append(pulse("loop", 15, begin_s=-5 * k))
    b += station(210, 380, 260, 132, "S-01", "INTELLIGENCE", ["reasoning · research · planning", "agents · generative design", "simulation · digital twins"])
    b += station(640, 520, 300, 112, "S-03", "MACHINERY", ["fabrication · electronics", "robotics · embedded systems"])
    b += station(1070, 380, 260, 132, "S-04", "OBSERVATION", ["sensing · instrumentation", "verification · feedback", "measured, not assumed"])
    b.append(text(640, 372, "THE COMPOUNDING LOOP", 13, BRIGHT, "middle", "700", spacing=3))
    b.append(text(640, 396, "projects are temporary", 11.5, STEEL, "middle"))
    b.append(text(640, 414, "capabilities accumulate", 11.5, PHOSPHOR, "middle"))
    # S-02, the substrate every station draws on and every loop deposits into
    sx, sy, sw, sh = 80, 628, 1120, 76
    b.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="{PANEL}" stroke="{RULE}" stroke-width="1"/>')
    b.append(f'<path d="M{sx} {sy + sh}h{sw}" stroke="{PHOSPHOR_DIM}" stroke-width="2"/>')
    b.append(text(sx + 16, sy + 24, "S-02", 10.5, METAL, spacing=2))
    b.append(text(sx + 16, sy + 48, "INFRASTRUCTURE", 17, BRIGHT, weight="700", spacing=3))
    b.append(text(sx + 260, sy + 48, "shared software · contracts · knowledge · simulation · automation", 12, STEEL))
    for x, y0 in ((210, 446), (1070, 446)):
        b.append(f'<path d="M{x} {y0}V{sy}" stroke="{RULE}" stroke-width="1" stroke-dasharray="3 3" marker-start="url(#arrow)" marker-end="url(#arrow)"/>')
    b.append(f'<path d="M640 576V{sy}" stroke="{PHOSPHOR_DIM}" stroke-width="1.4" marker-end="url(#arrow)"/>')
    b.append(text(652, 606, "EVERY LOOP DEPOSITS REUSABLE CAPABILITY", 9.5, PHOSPHOR, spacing=1.5))
    b.append(text(48, 736, "The human operates at the highest level of abstraction. The machinery takes an increasing share of the implementation.", 10.5, METAL))
    b.append(text(1232, 736, REVISION, 9.5, METAL, "end", spacing=1))
    return svg(w, h, "Slightly Autonomous system architecture",
               "Command (S-00, the human) sets intent. Intent enters a loop: Intelligence (S-01) plans, Machinery (S-03) "
               "executes, Observation (S-04) measures, and what is learned returns. Every turn of the loop deposits "
               "reusable capability into Infrastructure (S-02), which every station draws on.", b)


def lineage() -> str:
    w, h = 1280, 470
    b: List[str] = []
    b.append(text(48, 56, "DWG SA-002  ·  CAPABILITY LINEAGE", 11, STEEL, spacing=2.5))
    b.append(text(1232, 56, "RECORDED, NOT PROJECTED", 10.5, METAL, "end", spacing=1.5))
    nodes = [(230, "SA-01", "TALOS", ["local-first spatial security", "sensor nodes · hub · digital twin"], "S-03 · S-04"),
             (640, "SA-02", "COPPERLINE", ["circuit boards, designed by", "a person and an agent together"], "S-01 · S-03"),
             (1050, "SA-03", "WATCHINGEYE", ["agentic UI verification", "for web apps"], "S-04 · S-02")]
    cy = 200
    for cx, code, name, lines, dom in nodes:
        b += station(cx, cy, 300, 150, code, name, lines, accent=False)
        b.append(text(cx - 134, cy + 61, dom, 10, PHOSPHOR_DIM, spacing=1.5))
    # forward edges
    for x0, x1, l1, l2 in ((380, 490, "PCB TOOLING", "SPUN OUT"), (790, 900, "UI SWEEP", "EXTRACTED")):
        b.append(f'<path id="e{x0}" d="M{x0} {cy}H{x1}" stroke="{STEEL}" stroke-width="1.2" marker-end="url(#arrow)"/>')
        b.append(text((x0 + x1) / 2, cy - 22, l1, 9.5, STEEL, "middle", spacing=1.2))
        b.append(text((x0 + x1) / 2, cy - 10, l2, 9.5, STEEL, "middle", spacing=1.2))
        b.append(pulse(f"e{x0}", 3.2, r=2.6))
    # the return edge closes the loop
    ret = "M1050 275V346Q1050 366 1030 366H250Q230 366 230 346V275"
    b.append(f'<path id="ret" d="{ret}" fill="none" stroke="{PHOSPHOR_DIM}" stroke-width="1.4" marker-end="url(#arrow)"/>')
    b.append(pulse("ret", 7))
    b.append(f'<rect x="500" y="356" width="280" height="20" fill="{GROUND}"/>')
    b.append(text(640, 370, "NOW VERIFIES TALOS'S WEB UI", 10.5, PHOSPHOR, "middle", spacing=1.8))
    b.append(text(48, 414, "Talos needed circuit boards, and its board tooling became Copperline. Copperline needed its interface checked, and that became watchingeye.", 10.5, METAL))
    b.append(text(48, 431, "watchingeye now checks Talos. Each project left the laboratory more capable than it found it.", 10.5, METAL))
    return svg(w, h, "Slightly Autonomous capability lineage",
               "Talos's PCB tooling was spun out as Copperline. Copperline's UI sweep was extracted as watchingeye. "
               "watchingeye now verifies Talos's web UI, closing the loop.", b)


def divider() -> str:
    w, h = 1280, 40
    b = [f'<rect width="{w}" height="{h}" fill="{GROUND}"/>']
    ticks = "".join(f"M{x} 20v{6 if x % 80 == 0 else 3}" for x in range(0, w + 1, 16))
    body = [f'<path d="M0 20H{w}" stroke="{RULE}" stroke-width="1"/>', f'<path d="{ticks}" stroke="{RULE}" stroke-width="1"/>',
            f'<rect x="616" y="14" width="48" height="12" fill="{GROUND}"/>',
            f'<rect x="636" y="16" width="8" height="8" fill="none" stroke="{STEEL}" stroke-width="1.2" transform="rotate(45 640 20)"/>']
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="section divider">'
            + "".join(b + body) + "</svg>\n")


# ---- per-repository banner ---------------------------------------------------------------------------------
def banner_repo(code: str, name: str, subtitle: str, lit: Sequence[str]) -> str:
    w, h = 1280, 240
    b: List[str] = []
    b.append(f'<rect x="48" y="58" width="28" height="3" fill="{PHOSPHOR}"/>')
    b.append(text(88, 63, f"SLIGHTLY AUTONOMOUS  ·  {code}", 11.5, STEEL, spacing=3))
    b.append(text(46, 132, name.upper(), 52, BRIGHT, weight="700", spacing=8))
    b.append(text(48, 170, subtitle, 15, STEEL))
    b.append(f'<path d="M48 190H620" stroke="{RULE}" stroke-width="1"/>')
    b.append(text(48, 212, "  ·  ".join(f"{d} {DOMAINS[d]}" for d in lit), 10.5, PHOSPHOR_DIM, spacing=1.5))
    b += recursive_mark(1080, 120, 62, labels=False, lit=lit)
    b.append(text(1248, 216, f"DWG {code}  ·  {REVISION}", 9.5, METAL, "end", spacing=1))
    return svg(w, h, f"{name} — Slightly Autonomous {code}", f"{name}: {subtitle}. Subsystems: {', '.join(lit)}.", b)


REPOS: List[Tuple[str, str, str, List[str]]] = [
    ("SA-01", "talos", "Local-first spatial security and automation platform", ["S-03", "S-04"]),
    ("SA-02", "copperline", "A studio where a person and an agent design circuit boards", ["S-01", "S-03"]),
    ("SA-03", "watchingeye", "Agentic UI verification for web apps", ["S-04", "S-02"]),
]


def write(path: str, content: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"wrote {path}")


def main() -> None:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("profile", help="regenerate profile/assets and assets/repos")
    rb = sub.add_parser("banner", help="a banner for one repository")
    rb.add_argument("--code", required=True, help="designation, e.g. SA-04")
    rb.add_argument("--name", required=True)
    rb.add_argument("--subtitle", required=True)
    rb.add_argument("--domains", required=True, help="comma-separated subsystems, e.g. S-01,S-03")
    rb.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.cmd == "profile":
        p = os.path.join(root, "profile", "assets")
        write(os.path.join(p, "banner.svg"), banner_profile())
        write(os.path.join(p, "architecture.svg"), architecture())
        write(os.path.join(p, "lineage.svg"), lineage())
        write(os.path.join(p, "divider.svg"), divider())
        for code, name, sub_, lit in REPOS:
            write(os.path.join(root, "assets", "repos", f"{name}.svg"), banner_repo(code, name, sub_, lit))
    else:
        lit = [d.strip() for d in a.domains.split(",") if d.strip()]
        unknown = [d for d in lit if d not in DOMAINS]
        if unknown:
            ap.error(f"unknown subsystem {', '.join(unknown)}; use {', '.join(DOMAINS)}")
        write(a.out, banner_repo(a.code, a.name, a.subtitle, lit))


if __name__ == "__main__":
    main()
