"""Header (desktop + phone), static banner, link buttons, loadout card."""
import math, random
from hud import *

PLANET_DEFS = f"""<radialGradient id="pRock" cx=".35" cy=".35" r=".8"><stop offset="0" stop-color="#f0f3f6"/><stop offset="1" stop-color="#5a626b"/></radialGradient>
<radialGradient id="pIce" cx=".35" cy=".3" r=".85"><stop offset="0" stop-color="#e3f2ff"/><stop offset=".45" stop-color="{CYAN}"/><stop offset="1" stop-color="#173a6b"/></radialGradient>
<radialGradient id="pMars" cx=".35" cy=".3" r=".85"><stop offset="0" stop-color="#ffd2b0"/><stop offset=".5" stop-color="#d9714a"/><stop offset="1" stop-color="#6b2410"/></radialGradient>
<linearGradient id="met" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="1"/></linearGradient>"""

ORBITS = [(105, 28, 6, 4.5, "pRock", .6), (180, 48, 13, 8, "pIce", 2.4), (262, 70, 24, 5.5, "pMars", 4.0)]


def ell(rx, ry):
    return f"M{rx},0 a{rx},{ry} 0 1,0 -{2 * rx},0 a{rx},{ry} 0 1,0 {2 * rx},0"


def planet(fill, r):
    if fill == "pIce":
        rx, ry = r * 2.3, r * .6
        return (f'<g transform="rotate(-18)"><ellipse rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{ICE}" stroke-opacity=".3" stroke-width="1.4"/></g>'
                f'<circle r="{r}" fill="url(#pIce)"/>'
                f'<g transform="rotate(-18)"><path d="M{-rx:.1f},0 A{rx:.1f},{ry:.1f} 0 0 0 {rx:.1f},0" fill="none" stroke="{ICE}" stroke-opacity=".8" stroke-width="1.4"/></g>')
    return f'<circle r="{r}" fill="url(#{fill})"/>'


def solar(animated=True, n_orbits=3, rot=-16, seed=4, ascii_sun=True):
    rnd = random.Random(seed)
    orb, bodies = [], []
    for rx, ry, dur, r, fill, a0 in ORBITS[:n_orbits]:
        orb.append(f'<ellipse rx="{rx}" ry="{ry}" fill="none" stroke="{FAINT}" stroke-opacity=".9" stroke-dasharray="2 5"/>')
        if animated:
            trail = "".join(
                f'<circle r="{r * (1 - .13 * m):.1f}" fill="{ICE}" opacity="{.22 * (1 - m / 6):.2f}"><animateMotion dur="{dur}s" begin="-{dur - m * dur * .012:.2f}s" repeatCount="indefinite" path="{ell(rx, ry)}"/></circle>'
                for m in range(1, 6))
            bodies.append(trail + f'<g><animateMotion dur="{dur}s" repeatCount="indefinite" path="{ell(rx, ry)}"/>{planet(fill, r)}</g>')
        else:
            bodies.append(f'<g transform="translate({rx * math.cos(a0):.1f} {ry * math.sin(a0):.1f})">{planet(fill, r)}</g>')
    belt = ""
    if n_orbits >= 3:
        belt = "".join(
            f'<circle cx="{(222 + rnd.gauss(0, 4)) * math.cos(t):.1f}" cy="{(59 + rnd.gauss(0, 1.5)) * math.sin(t):.1f}" r=".7" fill="{MUTED}" opacity="{rnd.uniform(.2, .5):.2f}"/>'
            for t in [rnd.uniform(0, 2 * math.pi) for _ in range(80)])
    pulse = '<animate attributeName="r" values="70;82;70" dur="6s" repeatCount="indefinite"/>' if animated else ""
    sun = (f'<circle r="76" fill="url(#corona)">{pulse}</circle>'
           + (f'<circle r="27" fill="{AMBER}" opacity=".12"/>' + ascii_disc(0, 0, 27, 6.2, AMBER) if ascii_sun else '<circle r="22" fill="url(#sun)"/>'))
    return (f'<g transform="rotate({rot})">{"".join(orb)}{belt}</g>{sun}'
            f'<g transform="rotate({rot})">{"".join(bodies)}</g>')


def meteor(x, y, dx=230, dy=95, dur=10, at=.62):
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    return (f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{at:.2f};{at + .015:.3f};{at + .07:.2f};{at + .09:.2f};1" dur="{dur}s" repeatCount="indefinite"/>'
            f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 0;{dx} {dy};{dx} {dy}" keyTimes="0;{at:.2f};{at + .09:.2f};1" dur="{dur}s" repeatCount="indefinite"/>'
            f'<line x1="{x - ux * 70:.0f}" y1="{y - uy * 70:.0f}" x2="{x}" y2="{y}" stroke="url(#met)" stroke-width="1.2" stroke-linecap="round"/></g></g>')


LINES = [("$ whoami", GREEN, .6, 1.0), ("  ron // grade 11, pshs-cvisc", FG, 1.9, 1.8),
         ("$ cat focus.txt", GREEN, 4.0, 1.4), ("  ai/ml  astrophysics  robotics", FG, 5.6, 2.0),
         ("$ ./status --now", GREEN, 8.0, 1.5), ("  building: ORBIT, Abante Minds", FG, 9.7, 2.0)]


def terminal(x, y, w, h, fs, ys, title="ron@earth: ~"):
    total = 16
    chrome = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{PANEL}" stroke="{BD}"/>'
              f'<line x1="{x}" y1="{y + 30}" x2="{x + w}" y2="{y + 30}" stroke="{BD}"/>'
              + "".join(f'<circle cx="{x + 20 + k * 16}" cy="{y + 15}" r="4.5" fill="{FAINT}"/>' for k in range(3))
              + T(x + w / 2, y + 19, title, 11, MUTED, anchor="middle"))
    tx = x + 26
    rows = "".join(typed(i, tx, yy, [(s, c, 0)], t0, d, total, fs) for i, ((s, c, t0, d), yy) in enumerate(zip(LINES, ys)))
    cur = blink_after(tx + len(LINES[-1][0]) * fs * ADV + 4, ys[-1] - fs + 3, fs * .55, fs, 11.7, total)
    return chrome + rows + cur


def header():
    body = (ascii_field(820, 250, 58, 7, 9, 3, "br", op=.2)
            + f'<g transform="translate(930 168)">{solar()}</g>' + meteor(860, 30) + meteor(1040, 18, 160, 70, 13, .3)
            + terminal(34, 40, 640, 260, 19, [100, 128, 170, 198, 240, 268]))
    return frame(1200, 340, body, "Animated terminal header for Ron: Grade 11 at PSHS Central Visayas, from Bohol, Philippines; focus AI/ML, astrophysics, robotics; building ORBIT and Abante Minds",
                 seed=21, extra_defs=PLANET_DEFS, nstars=70, sparkles=[(795, 52, 6), (1110, 300, 5), (712, 290, 4)])


def header_mobile():
    body = (terminal(18, 18, 564, 384, 22, [104, 140, 196, 232, 288, 324])
            + f'<g transform="translate(506 112) scale(.34)">{solar(n_orbits=2, ascii_sun=False)}</g>')
    return frame(600, 420, body, "Animated terminal header for Ron: Grade 11 at PSHS Central Visayas, AI/ML, astrophysics, robotics", seed=22, extra_defs=PLANET_DEFS, nstars=40)


def banner_static():
    body = (ascii_field(820, 250, 58, 7, 9, 3, "br", op=.2)
            + f'<g transform="translate(930 168)">{solar(False)}</g>'
            + T(70, 96, "$ whoami", 18, GREEN)
            + T(64, 182, "ron.", 84, FG, weight=700, ls=-3)
            + T(70, 228, "student · ai/ml · astrophysics", 20, MUTED)
            + T(70, 268, "bohol, ph  //  pshs-cvisc  //  eagles", 14, CYAN))
    return frame(1200, 340, body, "Ron, student at PSHS Central Visayas, AI/ML and astrophysics", seed=21, extra_defs=PLANET_DEFS, nstars=70, sparkles=[(795, 52, 6), (1110, 300, 5), (712, 290, 4), (560, 80, 7)])


# ---------- link buttons: flat, modern, one arrow loop ----------
def button(label, begin, w=200, h=52):
    ax, ay = w - 30, h / 2
    arrow = f'<path d="M-5,5 L5,-5 M-2,-5 H5 V2" fill="none" stroke="{CYAN}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
    mv = (f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;14 -14;-14 14;0 0;0 0" '
          f'keyTimes="0;.55;.68;.681;.82;1" dur="4s" begin="{begin}s" repeatCount="indefinite"/>')
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
<defs><clipPath id="ab"><rect x="{ax - 14}" y="{ay - 14}" width="28" height="28" rx="7"/></clipPath></defs>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="10" fill="{BG}" stroke="{BD}"/>
<line x1="18" y1="{h - 1}" x2="18" y2="{h - 1}" stroke="{CYAN}" stroke-width="1.5"><animate attributeName="x2" values="18;18;{w - 18};{w - 18};18" keyTimes="0;.5;.75;.9;1" dur="4s" begin="{begin}s" repeatCount="indefinite"/>
<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.5;.75;.9;1" dur="4s" begin="{begin}s" repeatCount="indefinite"/></line>
{T(20, h / 2 + 5, label, 15, FG)}
<rect x="{ax - 14}" y="{ay - 14}" width="28" height="28" rx="7" fill="none" stroke="{BD}"/>
<g clip-path="url(#ab)"><g transform="translate({ax} {ay})"><g>{mv}{arrow}</g></g></g>
</svg>"""
    return embed_fonts(svg)


# ---------- loadout ----------
def loadout(mobile=False):
    fs = 18 if mobile else 14
    def chip(x, y, label, dashed=False):
        cw = measure(label, size=fs) + 2.2 * fs
        ch = fs * 2.2
        d = ' stroke-dasharray="3 3"' if dashed else ""
        return cw, (f'<rect x="{x:.0f}" y="{y - ch * .68:.0f}" width="{cw:.0f}" height="{ch:.0f}" rx="7" fill="none" stroke="{MUTED if not dashed else AMBER}" stroke-opacity=".55"{d}/>'
                    + T(x + fs * 1.1, y, label, fs, FG))
    prim, learn = ["python", "pygame", "git", "vs code"], ["claude code", "claude api", "mcp"]
    out = []
    if mobile:
        w, h = 600, 330
        for ly, cy, items, dashed in [(100, 144, prim, False), (204, 248, learn, True)]:
            out.append(T(30, ly, ("+ primary" if not dashed else "+ in training"), 12, MUTED))
            x = 30
            for lab in items:
                cw, sv = chip(x, cy, lab, dashed); out.append(sv); x += cw + 10
        out.append(T(30, 296, "via anthropic academy", 12, FAINT))
    else:
        w, h = 900, 220
        out += [T(30, 106, "+ primary", 12, MUTED), T(30, 168, "+ in training", 12, MUTED)]
        x = 180
        for lab in prim:
            cw, sv = chip(x, 106, lab); out.append(sv); x += cw + 10
        x = 180
        for lab in learn:
            cw, sv = chip(x, 168, lab, True); out.append(sv); x += cw + 10
        out.append(T(x + 6, 168, "via anthropic academy", 12, FAINT))
    return frame(w, h, "".join(out), "Loadout. Primary: Python, Pygame, Git, VS Code. In training: Claude Code, Claude API, MCP.",
                 "LOADOUT", "FIG. 07", seed=60, status="ready", nstars=25)
