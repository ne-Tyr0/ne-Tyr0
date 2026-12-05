"""About (personnel file) and Missions (mission cards)."""
import math
from hud import *
from header import PLANET_DEFS, ell


# ---------- about: personnel file ----------
FIELDS = [("name", "ron"), ("callsign", "ne-tyr0"), ("base", "bohol, ph  9.8°N 124.2°E"), ("academy", "pshs-cvisc · cebu · grade 11"),
          ("crew", "eagles engineering club"), ("focus", "ai/ml · astrophysics · robotics"),
          ("roles", "student · builder · founder")]


def ascii_planet(cx, cy, R, fs=7.5):
    def ring(front):
        out = []
        n = 70
        for k in range(n):
            a = 2 * math.pi * k / n
            if (math.sin(a) > 0) != front:
                continue
            x, y = R * 1.9 * math.cos(a), R * .42 * math.sin(a)
            ch = "=" if abs(math.cos(a)) < .7 else "-"
            out.append(T(x, y + fs * .35, ch, fs, CYAN, anchor="middle", weight=700, extra=f'opacity="{.85 if front else .45}"'))
        return f'<g transform="translate({cx} {cy}) rotate(-14)">{"".join(out)}</g>'
    sat = (f'<g transform="translate({cx} {cy}) rotate(-14)"><circle r="2.5" fill="{AMBER}"><animateMotion dur="11s" repeatCount="indefinite" path="{ell(R * 2.45, R * .62)}"/></circle>'
           f'<path d="{ell(R * 2.45, R * .62)}" fill="none" stroke="{FAINT}" stroke-dasharray="2 5"/></g>')
    return ring(False) + f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="{BG}"/>' + ascii_disc(cx, cy, R, fs, ICE) + ring(True) + sat


def fields_block(x, y, keyw, fs=15, lh=31, maxw=None):
    out = []
    cw = fs * ADV
    for k, (key, val) in enumerate(FIELDS):
        yy = y + k * lh
        dots = "." * max(2, int((keyw - len(key) * cw - 14) / cw))
        out.append(T(x, yy, key, fs, MUTED) + T(x + len(key) * cw + 6, yy, dots, fs, FAINT) + T(x + keyw, yy, val, fs, CYAN if key == "name" else FG, weight=700 if key == "name" else 400))
    return "".join(out)


def objectives(x, y, fs=14, total=8):
    return (T(x, y, "current objectives", 13, MUTED)
            + T(x, y + 30, "[~]", fs, CYAN) + T(x + 50, y + 30, "learning  claude code · claude api · mcp", fs, FG, extra='xml:space="preserve"')
            + T(x, y + 58, "[ ]", fs, FAINT) + T(x + 50, y + 58, "next      robot arm with a face", fs, MUTED, extra='xml:space="preserve"')
            + blink_after(x + 50 + len("next      robot arm with a face") * fs * ADV + 6, y + 58 - fs + 3, fs * .5, fs, .5, total, CYAN))


def personnel(mobile=False):
    lab = ("Personnel file. Name: Ron. Callsign: ne-tyr0. Base: Bohol, Philippines. Academy: Philippine Science High School Central Visayas Campus, Cebu, Grade 11. "
           "Crew: EAGLES engineering club. Focus: AI/ML, astrophysics, robotics. Roles: student, builder, founder. "
           "Learning Claude Code, the Claude API and MCP. Next: a robot arm with a face.")
    kw = dict(title="PERSONNEL FILE", code="FIG. 00", seed=71, status="file no. 0001", status_color=CYAN, extra_defs=PLANET_DEFS)
    if mobile:
        body = (ascii_planet(300, 170, 62, 6.8) + fields_block(36, 320, 170, 16, 33)
                + f'<line x1="36" y1="552" x2="564" y2="552" stroke="{BD}"/>' + objectives(36, 584, 14))
        return frame(600, 680, body, lab, nstars=35, sparkles=[(80, 96, 6), (530, 260, 5)], **kw)
    body = (fields_block(44, 104, 210, 17, 33) + f'<line x1="44" y1="338" x2="760" y2="338" stroke="{BD}"/>' + objectives(44, 372, 16)
            + ascii_planet(960, 236, 92, 8))
    return frame(1200, 470, body, lab, nstars=55, sparkles=[(800, 104, 6), (1140, 410, 5)], **kw)


# ---------- missions ----------
def spec_rows(rows, y, fs=14):
    out = []
    for k, (key, val, col) in enumerate(rows):
        yy = y + k * 27
        out.append(T(30, yy, key, fs, MUTED) + T(140, yy, val, fs, col or FG))
    return "".join(out)


def card(no, name, tagline, visual, rows, status, status_color, cta):
    W, H = 400, 590
    body = (visual
            + f'<line x1="30" y1="300" x2="{W - 30}" y2="300" stroke="{BD}"/>'
            + T(30, 342, name, 30, FG, weight=700, ls=-1)
            + "".join(T(30, 372 + i * 22, line, 14, MUTED) for i, line in enumerate(tagline))
            + spec_rows(rows, 438)
            + T(30, H - 36, cta, 14, CYAN if "↗" in cta else FAINT))
    return frame(W, H, body, f"Mission {no}: {name}. " + " ".join(tagline) + " " + "; ".join(f"{k}: {v}" for k, v, _ in rows),
                 name.upper(), f"MSN {no}", seed=80 + int(no), status=status, status_color=status_color, extra_defs=PLANET_DEFS, nstars=30)


def visual_orbit():
    cx, cy = 200, 180
    pred = ell(126, 48)
    act = ell(132, 54)
    trail = "".join(f'<circle r="{4 * (1 - .12 * m):.1f}" fill="{CYAN}" opacity="{.35 * (1 - m / 7):.2f}"><animateMotion dur="7s" begin="-{7 - m * .09:.2f}s" repeatCount="indefinite" path="{act}"/></circle>' for m in range(1, 7))
    return (f'<g transform="translate({cx} {cy}) rotate(-12)"><path d="{pred}" fill="none" stroke="{FAINT}" stroke-dasharray="3 5"/>'
            f'<path d="{act}" fill="none" stroke="{CYAN}" stroke-opacity=".25"/>{trail}'
            f'<g><animateMotion dur="7s" repeatCount="indefinite" path="{act}"/><rect x="-3.5" y="-3.5" width="7" height="7" fill="{FG}"/>'
            f'<rect x="-13" y="-1.5" width="8" height="3" fill="{ICE}"/><rect x="5" y="-1.5" width="8" height="3" fill="{ICE}"/></g></g>'
            f'<circle cx="{cx}" cy="{cy}" r="44" fill="url(#corona)" opacity=".5"/><circle cx="{cx}" cy="{cy}" r="26" fill="url(#pIce)"/>'
            + T(48, 112, "predicted", 11, FAINT) + T(352, 258, "actual", 11, CYAN, anchor="end")
            )


def visual_abante():
    pts = [(56, 236), (118, 196), (178, 222), (240, 160), (300, 182), (348, 112)]
    segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    L = sum(segs)
    cum = [0]
    for s in segs:
        cum.append(cum[-1] + s)
    dur = 8
    path = "M" + " L".join(f"{x},{y}" for x, y in pts)
    nodes = []
    for (x, y), c in zip(pts, cum):
        t = .05 + .65 * c / L
        nodes.append(f'<circle cx="{x}" cy="{y}" r="8" fill="{BG}" stroke="{CYAN}" stroke-width="1.5">'
                     f'<animate attributeName="fill" values="{BG};{BG};{CYAN};{CYAN};{BG}" keyTimes="0;{t:.3f};{t + .01:.3f};.92;1" dur="{dur}s" repeatCount="indefinite"/></circle>')
    prog = (f'<path d="{path}" fill="none" stroke="{CYAN}" stroke-width="2" stroke-dasharray="{L:.0f}" stroke-dashoffset="{L:.0f}">'
            f'<animate attributeName="stroke-dashoffset" values="{L:.0f};{L:.0f};0;0;{L:.0f}" keyTimes="0;.05;.7;.92;1" dur="{dur}s" repeatCount="indefinite"/></path>')
    head = (f'<circle r="3.5" fill="{FG}"><animateMotion dur="{dur}s" repeatCount="indefinite" path="{path}" keyPoints="0;0;1;1;1" keyTimes="0;.05;.7;.92;1" calcMode="linear"/>'
            f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.05;.7;.75;1" dur="{dur}s" repeatCount="indefinite"/></circle>')
    chips = ""
    x = 30
    for lab in ["offline-first", "pwa", "open source"]:
        w = measure(lab, size=11) + 18
        chips += f'<rect x="{x:.0f}" y="72" width="{w:.0f}" height="22" rx="6" fill="none" stroke="{BD}"/>' + T(x + 9, 87, lab, 11, MUTED)
        x += w + 8
    return (f'<path d="{path}" fill="none" stroke="{BD}" stroke-width="2"/>{prog}{"".join(nodes)}{head}{chips}'
            + T(56, 266, "lesson 1", 10, FAINT, anchor="middle") + T(348, 92 + 50, "mastery", 10, CYAN, anchor="middle"))


ROBOT = ["      [ ]      ", "       |       ", "  .---------.  ", "  |  o   o  |  ", "  |    ^    |  ", "  |  \\___/  |  ", "  '---------'  ",
         "     |   |     ", "   __|___|__   "]


def visual_robot():
    fs, lh = 16, 19
    cw = fs * ADV
    x0 = 200 - len(ROBOT[0]) * cw / 2
    y0 = 92
    out = []
    for i, line in enumerate(ROBOT):
        if i == 3:
            continue
        out.append(T(x0, y0 + i * lh, line, fs, FG, extra=f'xml:space="preserve" textLength="{len(line) * cw:.1f}" lengthAdjust="spacing"'))
    eyes_open = T(x0, y0 + 3 * lh, ROBOT[3], fs, FG, extra=f'xml:space="preserve" textLength="{len(ROBOT[3]) * cw:.1f}" lengthAdjust="spacing"')
    shut = "  |  -   -  |  "
    eyes_shut = T(x0, y0 + 3 * lh, shut, fs, FG, extra=f'xml:space="preserve" textLength="{len(shut) * cw:.1f}" lengthAdjust="spacing"')
    blink = (f'<g>{eyes_open}<animate attributeName="opacity" values="1;1;0;1;1" keyTimes="0;.9;.92;.96;1" dur="4s" repeatCount="indefinite"/></g>'
             f'<g opacity="0">{eyes_shut}<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;.9;.92;.96;1" dur="4s" repeatCount="indefinite"/></g>')
    led = f'<circle cx="{x0 + 7 * cw:.1f}" cy="{y0 - 5}" r="2.6" fill="{RED}"><animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/></circle>'
    return "".join(out) + blink + led + T(370, 84, "ascii prototype", 10, FAINT, anchor="end")


def missions():
    return {
        "mission-orbit.svg": card("01", "orbit", ["aim a satellite, predict the orbit,", "launch, and see if physics agrees."], visual_orbit(),
                                  [("type", "cs5 group project", None), ("stack", "python · pygame", None), ("method", "verlet · n-body", None), ("extra", "merge-sort board", None)],
                                  "active", GREEN, "view repo ↗"),
        "mission-abante.svg": card("02", "abante minds", ["free, offline-first learning app", "for eagles and the wider community."], visual_abante(),
                                   [("type", "open-source pwa", None), ("role", "founder", CYAN), ("scope", "first of a family", None), ("next", "matatag lessons", None)],
                                   "in dev", AMBER, "view repo ↗"),
    }
