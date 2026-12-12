#!/usr/bin/env python3
"""Slightly Autonomous drawing set: the profile graphics and per-repository banners.

Every graphic is generated, never hand-edited, so the whole set stays on one grid, one palette and one type
scale. Drawings carry names and marks, not sentences: the words live in the README beside them.
Standard library only (Python 3.9+).

    python3 tools/sa_graphics.py profile                 # profile/assets/*.svg and assets/repos/*.svg
    python3 tools/sa_graphics.py banner --code SA-04 --name NAME \\
        --subtitle "What it does" --domains S-01,S-03 --out banner.svg

The conventions it encodes are written down in standards/VISUAL.md.
"""
import argparse
import math
import os
from typing import List, Sequence, Tuple

# ---- palette (standards/VISUAL.md): graphite and bone, one safety-orange signal ----------------------------
GROUND = "#161512"      # the sheet
PANEL = "#1C1B17"       # a station
GRID_FINE = "#1D1C19"
GRID_MAJOR = "#262521"
RULE = "#3B3934"        # frames, connectors
METAL = "#77726A"       # small marks, designations
STEEL = "#A8A296"       # lines, secondary words
BRIGHT = "#ECE6D8"      # names
SIGNAL = "#E0612B"      # live signal only: status, flow, a lit subsystem
SIGNAL_DIM = "#9A4A27"

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

DOMAINS = {
    "S-00": "COMMAND",
    "S-01": "INTELLIGENCE",
    "S-02": "INFRASTRUCTURE",
    "S-03": "MACHINERY",
    "S-04": "OBSERVATION",
}


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x: float, y: float, s: str, size: float = 12, fill: str = STEEL, anchor: str = "start",
         weight: str = "400", spacing: float = 0) -> str:
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{MONO}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{ls}>{esc(s)}</text>')


def defs() -> str:
    return f"""<defs>
  <pattern id="fine" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M16 0H0V16" fill="none" stroke="{GRID_FINE}" stroke-width="1"/></pattern>
  <pattern id="major" width="80" height="80" patternUnits="userSpaceOnUse"><path d="M80 0H0V80" fill="none" stroke="{GRID_MAJOR}" stroke-width="1"/></pattern>
  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 1L9 5L0 9" fill="none" stroke="{STEEL}" stroke-width="1.4"/></marker>
  <marker id="arrow-signal" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 1L9 5L0 9" fill="none" stroke="{SIGNAL}" stroke-width="1.4"/></marker>
</defs>"""


def sheet(w: int, h: int, inset: int = 16) -> str:
    """Ground, two grids, the frame with ruler ticks, and registration marks in the corners."""
    out = [f'<rect width="{w}" height="{h}" fill="{GROUND}"/>',
           f'<rect width="{w}" height="{h}" fill="url(#fine)"/>',
           f'<rect width="{w}" height="{h}" fill="url(#major)"/>',
           f'<rect x="{inset}" y="{inset}" width="{w - 2 * inset}" height="{h - 2 * inset}" fill="none" stroke="{RULE}" stroke-width="1"/>']
    ticks: List[str] = []
    for x in range(inset + 16, w - inset, 16):
        ln = 7 if (x - inset) % 80 == 0 else 3
        ticks.append(f"M{x} {inset}v{ln}M{x} {h - inset}v-{ln}")
    for y in range(inset + 16, h - inset, 16):
        ln = 7 if (y - inset) % 80 == 0 else 3
        ticks.append(f"M{inset} {y}h{ln}M{w - inset} {y}h-{ln}")
    out.append(f'<path d="{"".join(ticks)}" stroke="{RULE}" stroke-width="1"/>')
    c = 10
    for (x, y) in ((inset, inset), (w - inset, inset), (inset, h - inset), (w - inset, h - inset)):
        out.append(f'<path d="M{x - c} {y}h{2 * c}M{x} {y - c}v{2 * c}" stroke="{METAL}" stroke-width="1"/>'
                   f'<circle cx="{x}" cy="{y}" r="4" fill="none" stroke="{METAL}" stroke-width="1"/>')
    return "\n".join(out)


def pulse(path_id: str, dur_s: float, begin_s: float = 0, r: float = 3, reverse: bool = False) -> str:
    kp = ' keyPoints="1;0" keyTimes="0;1" calcMode="linear"' if reverse else ""
    return (f'<circle r="{r}" fill="{SIGNAL}">'
            f'<animateMotion dur="{dur_s}s" begin="{begin_s}s" repeatCount="indefinite"{kp}><mpath href="#{path_id}"/></animateMotion></circle>')


def ring_path(cx: float, cy: float, r: float, start_deg: float = -90) -> str:
    a = math.radians(start_deg)
    x0, y0 = cx + r * math.cos(a), cy + r * math.sin(a)
    x1, y1 = cx - r * math.cos(a), cy - r * math.sin(a)
    return f"M{x0:.2f} {y0:.2f}A{r} {r} 0 1 1 {x1:.2f} {y1:.2f}A{r} {r} 0 1 1 {x0:.2f} {y0:.2f}"


def svg(w: int, h: int, title: str, desc: str, body: Sequence[str]) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">\n'
            f'<title id="t">{esc(title)}</title>\n<desc id="d">{esc(desc)}</desc>\n'
            f'{defs()}\n{sheet(w, h)}\n' + "\n".join(body) + "\n</svg>\n")


def datum(x: float, y: float, r: float = 5, lit: bool = False) -> str:
    """A station on a ring: an open circle with a centre point, filled when lit."""
    return (f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{SIGNAL if lit else GROUND}" stroke="{SIGNAL if lit else BRIGHT}" stroke-width="1.2"/>'
            + ("" if lit else f'<circle cx="{x:.2f}" cy="{y:.2f}" r="1.2" fill="{BRIGHT}"/>'))


# ---- the recursive mark ------------------------------------------------------------------------------------
PHI = 0.618


def recursive_mark(cx: float, cy: float, r: float, labels: bool = True, lit: Sequence[str] = ()) -> List[str]:
    """Five stations on a ring, and inside it the same ring again at 0.618 scale, four times over:
    the machine that builds the next machine."""
    out: List[str] = []
    ext = r + 24
    out.append(f'<path d="M{cx - ext} {cy}H{cx + ext}M{cx} {cy - ext}V{cy + ext}" stroke="{RULE}" stroke-width="1" stroke-dasharray="2 4"/>')
    for k in range(4):
        rk = r * (PHI ** k)
        rot = -90 + (36 if k % 2 else 0)
        pid = f"ring{k}-{int(cx)}"
        out.append(f'<path id="{pid}" d="{ring_path(cx, cy, rk, rot)}" fill="none" stroke="{STEEL if k == 0 else RULE}" stroke-width="{1.2 if k == 0 else 1}"/>')
        for i in range(5):
            a = math.radians(rot + 72 * i)
            x, y = cx + rk * math.cos(a), cy + rk * math.sin(a)
            if k == 0:
                code = f"S-0{i}"
                out.append(f'<path d="M{cx} {cy}L{x:.2f} {y:.2f}" stroke="{RULE}" stroke-width="1" stroke-dasharray="1 3"/>')
                out.append(datum(x, y, 5, code in lit))
                if labels:
                    lx, ly = cx + (rk + 18) * math.cos(a), cy + (rk + 18) * math.sin(a)
                    anchor = "middle" if abs(math.cos(a)) < 0.3 else ("start" if math.cos(a) > 0 else "end")
                    dy = -2 if math.sin(a) < -0.9 else (12 if math.sin(a) > 0.5 else 4)
                    out.append(text(lx, ly + dy, code, 10.5, METAL, anchor, spacing=1.2))
            else:
                out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{2.4 - 0.4 * k:.1f}" fill="{GROUND}" stroke="{STEEL}" stroke-width="1"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="3" fill="{SIGNAL}"/>')
    out.append(pulse(f"ring0-{int(cx)}", 16))
    out.append(pulse(f"ring1-{int(cx)}", 10, reverse=True, r=2.4))
    out.append(pulse(f"ring2-{int(cx)}", 6.2, r=1.8))
    return out


# ---- profile graphics --------------------------------------------------------------------------------------
def banner_profile() -> str:
    w, h = 1280, 320
    b: List[str] = [f'<rect x="48" y="64" width="28" height="3" fill="{SIGNAL}"/>',
                    text(88, 69, "PERSONAL RESEARCH & FABRICATION SYSTEMS", 11.5, STEEL, spacing=3),
                    text(46, 140, "SLIGHTLY", 56, BRIGHT, weight="700", spacing=8),
                    text(46, 202, "AUTONOMOUS", 56, BRIGHT, weight="700", spacing=8),
                    text(48, 248, "Build things. Build the things that build things.", 16, STEEL)]
    b += recursive_mark(1010, 160, 104)
    return svg(w, h, "Slightly Autonomous",
               "Personal research and fabrication systems. Build things. Build the things that build things. "
               "A schematic mark of five subsystems on a ring, repeated inside itself at decreasing scale.", b)


def station(cx: float, cy: float, w: float, h: float, code: str, name: str, tags: str = "",
            lit: bool = False, ghost: bool = False) -> List[str]:
    x, y = cx - w / 2, cy - h / 2
    dash = ' stroke-dasharray="4 4"' if ghost else ""
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{GROUND if ghost else PANEL}" stroke="{SIGNAL_DIM if lit else RULE}" stroke-width="1"{dash}/>',
           f'<rect x="{x}" y="{y}" width="4" height="{h}" fill="{SIGNAL if lit else RULE}"/>' if not ghost else "",
           text(x + 20, y + 26, code, 10.5, METAL, spacing=2),
           text(x + 20, y + 50, name, 17, METAL if ghost else BRIGHT, weight="700", spacing=3)]
    if tags:
        out.append(text(x + 20, y + h - 16, tags, 10, SIGNAL_DIM, spacing=1.5))
    return out


def chevron(x: float, y: float, direction: str) -> str:
    d = {"left": f"M{x + 5} {y - 5}L{x} {y}L{x + 5} {y + 5}", "right": f"M{x - 5} {y - 5}L{x} {y}L{x - 5} {y + 5}"}[direction]
    return f'<path d="{d}" fill="none" stroke="{BRIGHT}" stroke-width="1.6"/>'


def architecture() -> str:
    w, h = 1280, 680
    b: List[str] = []
    # S-00, above the loop
    b += station(640, 100, 300, 76, "S-00", "COMMAND", lit=True)
    b.append(f'<path d="M640 138V198" stroke="{STEEL}" stroke-width="1.2" marker-end="url(#arrow)"/>')
    b.append(text(652, 176, "INTENT", 10, METAL, spacing=2))
    # the loop, counter-clockwise: plan, execute, measure, learn
    loop = "M640 210H350A140 140 0 0 0 350 490H930A140 140 0 0 0 930 210Z"
    b.append(f'<path id="loop" d="{loop}" fill="none" stroke="{STEEL}" stroke-width="1.4"/>')
    b.append(f'<circle cx="640" cy="210" r="5" fill="{GROUND}" stroke="{BRIGHT}" stroke-width="1.4"/>')
    for (x, y, d) in ((470, 210, "left"), (430, 490, "right"), (850, 490, "right"), (810, 210, "left")):
        b.append(chevron(x, y, d))
    b.append(text(470, 198, "PLAN", 10, METAL, "middle", spacing=2))
    b.append(text(300, 520, "EXECUTE", 10, METAL, "middle", spacing=2))
    b.append(text(980, 520, "MEASURE", 10, METAL, "middle", spacing=2))
    b.append(text(810, 198, "LEARN", 10, METAL, "middle", spacing=2))
    for k in range(3):
        b.append(pulse("loop", 15, begin_s=-5 * k))
    b += station(210, 350, 250, 84, "S-01", "INTELLIGENCE")
    b += station(640, 490, 260, 84, "S-03", "MACHINERY")
    b += station(1070, 350, 250, 84, "S-04", "OBSERVATION")
    # S-02: every station draws on it, every turn of the loop adds to it
    sx, sy, sw, sh = 80, 580, 1120, 64
    b.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="{PANEL}" stroke="{RULE}" stroke-width="1"/>')
    b.append(f'<rect x="{sx}" y="{sy + sh - 3}" width="{sw}" height="3" fill="{SIGNAL_DIM}"/>')
    b.append(text(sx + 20, sy + 26, "S-02", 10.5, METAL, spacing=2))
    b.append(text(sx + 20, sy + 48, "INFRASTRUCTURE", 17, BRIGHT, weight="700", spacing=3))
    for x, y0 in ((210, 392), (1070, 392)):
        b.append(f'<path d="M{x} {y0}V{sy}" stroke="{RULE}" stroke-width="1" stroke-dasharray="3 3" marker-start="url(#arrow)" marker-end="url(#arrow)"/>')
    b.append(f'<path id="deposit" d="M640 532V{sy}" stroke="{SIGNAL_DIM}" stroke-width="1.4" marker-end="url(#arrow-signal)"/>')
    b.append(pulse("deposit", 2.5, r=2.4))
    return svg(w, h, "Slightly Autonomous system architecture",
               "Command (S-00, the human) sets intent. Intent enters a loop: Intelligence (S-01) plans, Machinery (S-03) "
               "executes, Observation (S-04) measures, and what is learned returns. Every turn deposits reusable "
               "capability into Infrastructure (S-02), which every station draws on.", b)


def lineage() -> str:
    """Talos needed two things it did not have. Each became a program of its own, in parallel; each now
    serves Talos, and is there for whatever is built next."""
    w, h = 1280, 420
    b: List[str] = []
    b += station(220, 210, 260, 110, "SA-01", "TALOS", "S-03 · S-04", lit=True)
    b += station(700, 110, 260, 100, "SA-02", "COPPERLINE", "S-01 · S-03")
    b += station(700, 310, 260, 100, "SA-03", "WATCHINGEYE", "S-04 · S-02")
    b += station(1120, 210, 180, 90, "SA-0N", "NEXT", ghost=True)
    # each capability: Talos's need goes out (steel), the capability comes back (signal)
    lanes = [("cl", "M350 180H430V95H570", "M570 135H460V200H350", "BOARDS", 515, 127),
             ("we", "M350 240H430V325H570", "M570 285H460V220H350", "UI CHECKS", 515, 303)]
    for key, out_d, back_d, label, lx, ly in lanes:
        b.append(f'<path d="{out_d}" fill="none" stroke="{STEEL}" stroke-width="1.2" stroke-dasharray="4 3" marker-end="url(#arrow)"/>')
        b.append(f'<path id="back-{key}" d="{back_d}" fill="none" stroke="{SIGNAL}" stroke-width="1.4" marker-end="url(#arrow-signal)"/>')
        b.append(pulse(f"back-{key}", 3.6))
        b.append(text(lx, ly, label, 10, SIGNAL, "middle", spacing=1.8))
    # and onward, to whatever comes next
    for d in ("M830 110H960V190H1030", "M830 310H960V230H1030"):
        b.append(f'<path d="{d}" fill="none" stroke="{RULE}" stroke-width="1.2" stroke-dasharray="4 3" marker-end="url(#arrow)"/>')
    return svg(w, h, "Slightly Autonomous capability lineage",
               "Talos needed circuit boards and a way to check its interface. Each became its own program, in "
               "parallel: Copperline designs Talos's boards, watchingeye checks Talos's web UI. Both carry forward "
               "to the next program.", b)


def divider() -> str:
    w, h = 1280, 40
    ticks = "".join(f"M{x} 20v{6 if x % 80 == 0 else 3}" for x in range(0, w + 1, 16))
    body = [f'<rect width="{w}" height="{h}" fill="{GROUND}"/>', f'<path d="M0 20H{w}" stroke="{RULE}" stroke-width="1"/>',
            f'<path d="{ticks}" stroke="{RULE}" stroke-width="1"/>', f'<rect x="616" y="14" width="48" height="12" fill="{GROUND}"/>',
            f'<circle cx="640" cy="20" r="4" fill="{GROUND}" stroke="{STEEL}" stroke-width="1.2"/>', f'<circle cx="640" cy="20" r="1.2" fill="{SIGNAL}"/>']
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="section divider">'
            + "".join(body) + "</svg>\n")


# ---- per-repository banner ---------------------------------------------------------------------------------
def banner_repo(code: str, name: str, subtitle: str, lit: Sequence[str]) -> str:
    w, h = 1280, 240
    b: List[str] = [f'<rect x="48" y="58" width="28" height="3" fill="{SIGNAL}"/>',
                    text(88, 63, f"SLIGHTLY AUTONOMOUS · {code}", 11.5, STEEL, spacing=3),
                    text(46, 132, name.upper(), 52, BRIGHT, weight="700", spacing=8),
                    text(48, 172, subtitle, 15, STEEL),
                    text(48, 204, " · ".join(lit), 10.5, SIGNAL_DIM, spacing=1.5)]
    b += recursive_mark(1080, 120, 62, labels=False, lit=lit)
    return svg(w, h, f"{name}, Slightly Autonomous {code}", f"{name}: {subtitle}. Subsystems: {', '.join(lit)}.", b)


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
