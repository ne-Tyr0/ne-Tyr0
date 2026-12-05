"""Contact: a rotating dot-matrix Earth with Bohol marked, a satellite on a thin orbit, and a clean text block."""
import math, random
from hud import *
from header import meteor, PLANET_DEFS

BOHOL = (9.8, 124.2)


def project(lat, lon, R, tilt):
    p, l, t = math.radians(lat), math.radians(lon), math.radians(tilt)
    x = R * math.cos(p) * math.sin(l)
    y0 = R * math.sin(p)
    z0 = R * math.cos(p) * math.cos(l)
    y = -(y0 * math.cos(t) - z0 * math.sin(t))
    z = y0 * math.sin(t) + z0 * math.cos(t)
    return x, y, z


def globe(cx, cy, R, dur=36, tilt=18, n_samples=16):
    dots = []
    for lat in range(-64, 65, 16):
        n = max(6, int(26 * math.cos(math.radians(lat))))
        for k in range(n):
            lon0 = 360 * k / n
            pos, ops = [], []
            for s in range(n_samples + 1):
                x, y, z = project(lat, lon0 + 360 * s / n_samples, R, tilt)
                pos.append(f"{x:.1f},{y:.1f}")
                ops.append(f"{.12 + .83 * max(0, z / R) ** .8:.2f}")
            dots.append(f'<circle r="1.5" fill="{FG}"><animateMotion dur="{dur}s" repeatCount="indefinite" values="{";".join(pos)}"/>'
                        f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" values="{";".join(ops)}"/></circle>')
    # Bohol, rotating with the globe
    pos, ops = [], []
    for s in range(n_samples + 1):
        x, y, z = project(BOHOL[0], BOHOL[1] + 360 * s / n_samples, R, tilt)
        pos.append(f"{x:.1f},{y:.1f}")
        ops.append("1" if z > 0 else "0")
    home = (f'<g><animateMotion dur="{dur}s" repeatCount="indefinite" values="{";".join(pos)}"/>'
            f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" values="{";".join(ops)}"/>'
            f'<circle r="3.5" fill="{CYAN}"/><circle r="4" fill="none" stroke="{CYAN}"><animate attributeName="r" values="4;14" dur="2s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values=".9;0" dur="2s" repeatCount="indefinite"/></circle></g>')
    orbit = f"M{R * 1.55:.0f},0 a{R * 1.55:.0f},{R * .42:.0f} 0 1,0 -{R * 3.1:.0f},0 a{R * 1.55:.0f},{R * .42:.0f} 0 1,0 {R * 3.1:.0f},0"
    sat = (f'<g transform="rotate(-14)"><path d="{orbit}" fill="none" stroke="{FAINT}" stroke-dasharray="2 5"/>'
           f'<g><animateMotion dur="14s" repeatCount="indefinite" path="{orbit}"/><rect x="-3" y="-3" width="6" height="6" fill="{AMBER}"/>'
           f'<rect x="-13" y="-1.5" width="8" height="3" fill="{ICE}"/><rect x="5" y="-1.5" width="8" height="3" fill="{ICE}"/></g></g>')
    return (f'<g transform="translate({cx} {cy})"><circle r="{R + .5}" fill="{BG}" stroke="{BD}"/>'
            f'<ellipse rx="{R}" ry="{R * math.sin(math.radians(tilt)):.1f}" fill="none" stroke="{DIM}"/>'
            f'{"".join(dots)}{home}{sat}</g>')


def text_block(x, y):
    total = 10
    tags, tx = [], x
    for lab in ["research", "internships", "collabs"]:
        tags.append(T(tx, y + 128, "+", 14, CYAN) + T(tx + 16, y + 128, lab, 14, FG))
        tx += measure(lab, size=14) + 44
    return (T(x, y, "let's build", 42, FG, weight=700, ls=-1)
            + T(x, y + 50, "something.", 42, FG, weight=700, ls=-1)
            + T(x, y + 88, "research collabs, internships, hard problems.", 14, MUTED)
            + "".join(tags)
            + typed(0, x, y + 190, [("$ ping ron@earth", GREEN, 0)], .5, 1.4, total, 14)
            + typed(1, x, y + 214, [("64 bytes from ron@earth: ", MUTED, 0), ("status=open", CYAN, 25)], 2.4, 2.2, total, 14)
            + blink_after(x + 36 * 14 * ADV + 5, y + 214 - 12, 8, 15, 4.6, total))


def contact(mobile=False):
    lab = "Open channel: let's build something. Open to research collaborations, internships and collabs. Email and LinkedIn links are at the top of the page."
    kw = dict(title="OPEN CHANNEL", code="FIG. 01", seed=51, status="accepting transmissions", extra_defs=PLANET_DEFS)
    if mobile:
        body = (globe(300, 230, 110) + T(300, 392, "bohol, ph · 9.8°N 124.2°E", 12, MUTED, anchor="middle")
                + meteor(420, 80, 140, 60, 11, .5) + text_block(36, 470))
        return frame(600, 740, body, lab, nstars=40, sparkles=[(90, 110, 6), (520, 400, 5)], **kw)
    body = (globe(890, 214, 112) + T(890, 372, "bohol, ph · 9.8°N 124.2°E", 11, MUTED, anchor="middle")
            + meteor(700, 80, 180, 74, 12, .45) + text_block(44, 118))
    return frame(1200, 400, body, lab, nstars=60, sparkles=[(560, 110, 6), (1120, 330, 5)], **kw)
