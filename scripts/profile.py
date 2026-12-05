"""About (personnel file) and Missions (mission cards)."""
import math
from pathlib import Path
from hud import *
from header import PLANET_DEFS, ell


# ---------- about: personnel file ----------
FIELDS = [("name", "ron"), ("callsign", "ne-tyr0"), ("base", "bohol, ph  9.8°N 124.2°E"), ("academy", "pshs-cvisc · cebu · grade 11"),
          ("focus", "ai/ml · astrophysics · robotics"),
          ("roles", "student · builder · founder"), ("open to", "research · internships · collabs")]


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


def load_profile():
    """stack: comma list. learning: '- [x|~| ] Course name' lines, in order."""
    f = Path(__file__).resolve().parent.parent / "profile.yml"
    stack, track, key, view = ["python", "html/css"], [], None, "compact"
    if f.exists():
        for raw in f.read_text().splitlines():
            line = raw.split(" #")[0].rstrip()
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            if s.startswith("- ") and key == "learning":
                item = s[2:].strip()
                st = " "
                if item.startswith("[") and "]" in item[:4]:
                    st, item = item[1:item.index("]")].strip().lower() or " ", item[item.index("]") + 1:].strip()
                track.append((st if st in ("x", "~") else " ", item))
            elif ":" in s and not raw.startswith((" ", "\t")):
                key, v = s.split(":", 1)
                key, v = key.strip(), v.strip()
                if key == "stack":
                    stack = [x.strip() for x in v.split(",") if x.strip()]
                elif key == "track_view" and v:
                    view = v.lower()
    return {"stack": stack, "track": track, "view": view}


PROF = load_profile()


def chips(x, y, items, fs, learning=False, certified=False):
    out = []
    for lab in items:
        w = measure(lab, size=fs) + 1.8 * fs
        h = fs * 1.9
        if certified:
            out.append(f'<rect x="{x:.0f}" y="{y - h * .7:.0f}" width="{w:.0f}" height="{h:.0f}" rx="6" fill="{GREEN}" fill-opacity=".08" stroke="{GREEN}" stroke-opacity=".8"/>'
                       + T(x + fs * .9, y, lab, fs, FG))
        elif learning:
            out.append(f'<rect x="{x:.0f}" y="{y - h * .7:.0f}" width="{w:.0f}" height="{h:.0f}" rx="6" fill="{CYAN}" fill-opacity=".07" stroke="{CYAN}" stroke-opacity=".7" stroke-dasharray="4 3"/>'
                       + T(x + fs * .9, y, lab, fs, CYAN))
        else:
            out.append(f'<rect x="{x:.0f}" y="{y - h * .7:.0f}" width="{w:.0f}" height="{h:.0f}" rx="6" fill="none" stroke="{MUTED}" stroke-opacity=".6"/>'
                       + T(x + fs * .9, y, lab, fs, FG))
        x += w + 10
    return "".join(out), x


def objectives(x, y, fs=14, total=8, col=126, width=700, cols=2, row_h=24):
    """stack chips, certified chips (only once something is done), then the numbered course track."""
    out, yy = [], y
    s, _ = chips(x + col, yy, PROF["stack"], fs)
    out.append(T(x, yy, "stack", fs, MUTED) + s)
    yy += fs * 3
    track = PROF["track"]
    done = [n.lower() for st, n in track if st == "x"]
    if done:
        cx, line_y = x + col, yy
        for name in done:
            w = measure(name, size=fs - 1) + 1.8 * (fs - 1) + 10
            if cx + w > x + width:
                cx, line_y = x + col, line_y + fs * 2.4
            c, cx = chips(cx, line_y, [name], fs - 1, certified=True)
            out.append(c)
        out.append(T(x, yy, "certified", fs, GREEN))
        yy = line_y + fs * 3
    if track and PROF.get("view", "compact") != "full":
        n = len(track)
        cur = next((i for i, (st, _) in enumerate(track) if st == "~"), next((i for i, (st, _) in enumerate(track) if st != "x"), None))
        seg_w, seg_h, gap = 14, 10, 4
        def bar(bx, by):
            s = []
            for i, (st, _) in enumerate(track):
                sx = bx + i * (seg_w + gap)
                if st == "x":
                    s.append(f'<rect x="{sx}" y="{by - seg_h}" width="{seg_w}" height="{seg_h}" rx="2" fill="{GREEN}"/>')
                elif i == cur:
                    s.append(f'<rect x="{sx}" y="{by - seg_h}" width="{seg_w}" height="{seg_h}" rx="2" fill="{CYAN}">'
                             f'<animate attributeName="opacity" values="1;.35;1" dur="1.6s" repeatCount="indefinite"/></rect>')
                else:
                    s.append(f'<rect x="{sx + .5}" y="{by - seg_h + .5}" width="{seg_w - 1}" height="{seg_h - 1}" rx="2" fill="none" stroke="{FAINT}"/>')
            return "".join(s), bx + n * (seg_w + gap) - gap
        count = f"{(cur if cur is not None else n) + (1 if cur is not None else 0):02d}/{n}"
        name = track[cur][1].lower() if cur is not None else "track complete"
        tfs = fs - 1
        out.append(T(x, yy, "[~] learning", fs, CYAN))
        if width >= 900:
            ax = x + col
            out.append(T(ax, yy, "anthropic academy", tfs, MUTED))
            b, bend = bar(ax + measure("anthropic academy", size=tfs) + 18, yy)
            tx = bend + 16
            out.append(b + T(tx, yy, count, tfs, FAINT) + T(tx + measure(count + "  ", size=tfs), yy, name, tfs, FG))
            out.append(blink_after(tx + measure(count + "  ", size=tfs) + measure(name, size=tfs) + 4, yy - tfs + 3, tfs * .5, tfs, .5, total, CYAN))
        else:
            b, bend = bar(x + col, yy)
            out.append(b + T(bend + 12, yy, count, tfs, FAINT))
            out.append(T(x + col, yy + fs * 1.8, name, tfs, FG) + blink_after(x + col + measure(name, size=tfs) + 4, yy + fs * 1.8 - tfs + 3, tfs * .5, tfs, .5, total, CYAN))
            out.append(T(x + col, yy + fs * 3.4, "anthropic academy", tfs - 1, FAINT))
            yy += fs * 3.4
        return "".join(out), yy
    if track:
        n = len(track)
        out.append(T(x, yy, "[~] learning", fs, CYAN) + T(x + col, yy, "anthropic academy track", fs - 1, MUTED)
                   + T(x + width, yy, f"{len(done)} / {n} done", fs - 1, FAINT, anchor="end"))
        per = -(-n // cols)
        cw = width / cols
        gy = yy + fs * 2.2
        tfs = fs - 1
        for i, (st, name) in enumerate(track):
            cx = x + (i // per) * cw
            ry = gy + (i % per) * row_h
            mark, mcol, ncol = {"x": ("[x]", GREEN, FG), "~": ("[~]", CYAN, FG)}.get(st, ("[ ]", FAINT, MUTED))
            label = name.lower()
            out.append(T(cx, ry, f"{i + 1:02d}", tfs, FAINT) + T(cx + tfs * 2.2, ry, mark, tfs, mcol) + T(cx + tfs * 5, ry, label, tfs, ncol))
            if st == "~":
                out.append(blink_after(cx + tfs * 5 + measure(label, size=tfs) + 4, ry - tfs + 3, tfs * .5, tfs, .5, total, CYAN))
        yy = gy + (per - 1) * row_h
    return "".join(out), yy


def personnel(mobile=False):
    lab = ("Personnel file. Name: Ron. Callsign: ne-tyr0. Base: Bohol, Philippines. Academy: Philippine Science High School Central Visayas Campus, Cebu, Grade 11. "
           "Focus: AI/ML, astrophysics, robotics. Roles: student, builder, founder. Open to research, internships and collabs. "
           f"Stack: {', '.join(PROF['stack'])}. "
           + "Anthropic Academy track: " + "; ".join(f"{i + 1}. {n} ({ {'x': 'done', '~': 'in progress'}.get(st, 'not started') })" for i, (st, n) in enumerate(PROF["track"])) + ".")
    kw = dict(title="PERSONNEL FILE", code="FIG. 00", seed=71, status="file no. 0001", status_color=CYAN, extra_defs=PLANET_DEFS)
    n = len(FIELDS)
    if mobile:
        fy = 320
        line_y = fy + (n - 1) * 33 + 34
        obj, end = objectives(36, line_y + 45, 15, col=150, width=528, cols=1, row_h=27)
        h = int(end + 50)
        body = ascii_planet(300, 170, 62, 6.8) + fields_block(36, fy, 170, 16, 33) + f'<line x1="36" y1="{line_y}" x2="564" y2="{line_y}" stroke="{BD}"/>' + obj
        return frame(600, h, body, lab, nstars=35, sparkles=[(80, 96, 6), (530, 260, 5)], **kw)
    line_y = 104 + (n - 1) * 33 + 37
    obj, end = objectives(44, line_y + 46, 16, col=160, width=1110, cols=2, row_h=26)
    h = int(max(end + 52, 440))
    body = (fields_block(44, 104, 210, 17, 33) + f'<line x1="44" y1="{line_y}" x2="1156" y2="{line_y}" stroke="{BD}"/>' + obj
            + ascii_planet(1010, 230, 78, 7.5))
    return frame(1200, h, body, lab, nstars=55, sparkles=[(800, 104, 6), (1140, h - 40, 5)], **kw)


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


def card_compact(no, name, tagline, visual, rows, status, status_color, cta):
    W, H = 520, 262
    s = .5875
    vis = f'<g transform="translate({18 - 40 * s:.1f} {106 - 100 * s:.1f}) scale({s})">{visual}</g>'
    body = (vis + f'<line x1="214" y1="70" x2="214" y2="{H - 24}" stroke="{BD}"/>'
            + T(232, 92, name, 24, FG, weight=700, ls=-1)
            + "".join(T(232, 116 + i * 18, line, 12.5, MUTED) for i, line in enumerate(tagline))
            + "".join(T(232, 168 + k * 20, key, 12.5, FAINT) + T(306, 168 + k * 20, val, 12.5, col or FG) for k, (key, val, col) in enumerate(rows))
            + T(30, H - 30, cta, 12.5, CYAN if "↗" in cta else FAINT))
    return frame(W, H, body, f"Mission {no}: {name}. " + " ".join(tagline) + " " + "; ".join(f"{k}: {v}" for k, v, _ in rows),
                 name.upper(), f"MSN {no}", seed=80 + int(no), status=status, status_color=status_color, extra_defs=PLANET_DEFS, nstars=22)


def visual_orbit(labels=True):
    cx, cy = 200, 180
    pred = ell(126, 48)
    act = ell(132, 54)
    trail = "".join(f'<circle r="{4 * (1 - .12 * m):.1f}" fill="{CYAN}" opacity="{.35 * (1 - m / 7):.2f}"><animateMotion dur="7s" begin="-{7 - m * .09:.2f}s" repeatCount="indefinite" path="{act}"/></circle>' for m in range(1, 7))
    return (f'<g transform="translate({cx} {cy}) rotate(-12)"><path d="{pred}" fill="none" stroke="{FAINT}" stroke-dasharray="3 5"/>'
            f'<path d="{act}" fill="none" stroke="{CYAN}" stroke-opacity=".25"/>{trail}'
            f'<g><animateMotion dur="7s" repeatCount="indefinite" path="{act}"/><rect x="-3.5" y="-3.5" width="7" height="7" fill="{FG}"/>'
            f'<rect x="-13" y="-1.5" width="8" height="3" fill="{ICE}"/><rect x="5" y="-1.5" width="8" height="3" fill="{ICE}"/></g></g>'
            f'<circle cx="{cx}" cy="{cy}" r="44" fill="url(#corona)" opacity=".5"/><circle cx="{cx}" cy="{cy}" r="26" fill="url(#pIce)"/>'
            + (T(48, 112, "predicted", 11, FAINT) + T(352, 258, "actual", 11, CYAN, anchor="end") if labels else ""))


def visual_abante(labels=True):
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
    base = f'<path d="{path}" fill="none" stroke="{BD}" stroke-width="2"/>{prog}{"".join(nodes)}{head}'
    if not labels:
        return base
    return base + chips + T(56, 266, "lesson 1", 10, FAINT, anchor="middle") + T(348, 92 + 50, "mastery", 10, CYAN, anchor="middle")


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


MISSIONS = [
    ("mission-abante", "01", "abante minds", ["free, offline-first learning app", "for eagles and the wider community."], visual_abante,
     [("type", "open-source pwa", None), ("role", "founder", CYAN), ("scope", "first of a family", None), ("next", "matatag lessons", None)], "in dev", AMBER, "view repo ↗"),
    ("mission-orbit", "02", "orbit", ["aim a satellite, predict the orbit,", "launch, and see if physics agrees."], visual_orbit,
     [("type", "cs5 group project", None), ("stack", "python · pygame", None), ("method", "verlet · n-body", None), ("extra", "merge-sort board", None)], "active", GREEN, "view repo ↗"),
]


def missions():
    out = {}
    for fn, no, name, tag, vis, rows, st, sc, cta in MISSIONS:
        out[f"{fn}.svg"] = card_compact(no, name, tag, vis(False), rows, st, sc, cta)
        out[f"{fn}-mobile.svg"] = card(no, name, tag, vis(True), rows, st, sc, cta)
    return out
