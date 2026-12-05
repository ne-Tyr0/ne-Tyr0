"""Data-driven cards: galaxy, mission control, orbit clock, golden record, mission log, transmission."""
import datetime as dt, math, random
from hud import *


# ---------- data ----------
def sample_data(seed=7):
    rnd = random.Random(seed)
    today = dt.date(2026, 12, 5)
    days = []
    for i in range(371):
        d = today - dt.timedelta(days=370 - i)
        p = (.58 if d.weekday() < 5 else .42) + .22 * math.sin(i / 38)
        days.append((d, max(1, int(rnd.expovariate(1 / 4.5))) if rnd.random() < p else 0))
    for k in range(9):
        d, c = days[-1 - k]
        days[-1 - k] = (d, max(c, 1 + rnd.randint(0, 6)))
    days[-10] = (days[-10][0], 0)
    return {
        "updated": "2026-12-05 00:07 PHT",
        "days": days,
        "hours": [3, 2, 1, 0, 0, 0, 0, 1, 2, 3, 4, 5, 4, 6, 8, 9, 7, 6, 8, 12, 17, 22, 26, 14],
        "langs": [("Python", 64), ("JS", 19), ("HTML", 11), ("Other", 6)],
        "repos": [("ORBIT", 142), ("Abante-Minds", 118), ("ne-Tyr0", 31), ("pushup-duels", 27), ("cs5-labs", 19), ("robot-arm", 6)],
        "log": [("12-05", "Abante-Minds", "feat: offline quiz cache"), ("12-04", "ORBIT", "fix: energy drift in verlet"),
                ("12-04", "ORBIT", "feat: merge-sort leaderboard"), ("12-02", "ne-Tyr0", "chore: telemetry refresh"),
                ("12-01", "pushup-duels", "feat: rep counter v2")],
        "building": ("Abante Minds", "offline quiz engine"),
    }


def stats(data):
    days = data["days"]
    counts = [c for _, c in days]
    last = counts[-365:]
    cur, i = 0, len(counts) - 1
    if counts[i] == 0:
        i -= 1
    while i >= 0 and counts[i] > 0:
        cur, i = cur + 1, i - 1
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    weeks = [sum(counts[j:j + 7]) for j in range(len(counts) - 364, len(counts), 7)]
    bd = max(days[-365:], key=lambda x: x[1])
    return {"total": sum(last), "active": sum(1 for c in last if c), "cur": cur, "longest": longest,
            "week": sum(counts[-7:]), "peak_week": max(weeks), "weeks": weeks,
            "best": (bd[0].strftime("%b %d").replace(" 0", " "), bd[1]), "last14": counts[-14:]}


# ---------- galaxy ----------
GAL_DEFS = f"""<radialGradient id="core2"><stop offset="0" stop-color="#fff1d0" stop-opacity=".95"/><stop offset=".18" stop-color="{AMBER}" stop-opacity=".55"/><stop offset=".5" stop-color="{ICE}" stop-opacity=".06"/><stop offset="1" stop-color="{ICE}" stop-opacity="0"/></radialGradient>
<linearGradient id="spark" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity=".45"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>"""


def galaxy_disc(data, cx, cy, R):
    days = data["days"]
    n, mx = len(days), max(c for _, c in days) or 1
    rnd = random.Random(11)
    arms = []
    for a in (0, 1):
        pts = " ".join(f"{(16 + t * R * .92) * math.cos(t * 3.4 * math.pi + a * math.pi):.1f},{(16 + t * R * .92) * math.sin(t * 3.4 * math.pi + a * math.pi):.1f}" for t in [k / 120 for k in range(121)])
        arms.append(f'<polyline points="{pts}" fill="none" stroke="{ICE}" stroke-opacity=".035" stroke-width="40" stroke-linecap="round"/>'
                    f'<polyline points="{pts}" fill="none" stroke="{ICE}" stroke-opacity=".04" stroke-width="14" stroke-linecap="round"/>')
    dust = []
    for _ in range(650):
        t = rnd.random() ** .75
        ang = t * 3.4 * math.pi + rnd.choice([0, math.pi]) + rnd.gauss(0, .32)
        r = 10 + t * R * .95 + rnd.gauss(0, 9)
        dust.append(f'<circle cx="{r * math.cos(ang):.1f}" cy="{r * math.sin(ang):.1f}" r=".6" fill="{mix("#ffd9a0", ICE, t)}" opacity="{rnd.uniform(.1, .38):.2f}"/>')
    stars, last = [], None
    top = max(1, sorted(c for _, c in days)[-8])
    for i, (_, c) in enumerate(days):
        t = i / (n - 1)
        ang = t * 3.4 * math.pi + (i % 2) * math.pi + rnd.uniform(-.2, .2)
        r = 16 + t * R * .92 + rnd.uniform(-7, 7)
        x, y = r * math.cos(ang), r * math.sin(ang)
        last = (x, y)
        if c == 0:
            stars.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1" fill="{CYAN}" opacity=".2"/>')
            continue
        f = (c / mx) ** .6
        if c >= top:
            stars.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{8 + 6 * f:.0f}" fill="url(#halo)" opacity=".7"/>')
        stars.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{1.3 + f * 3.4:.1f}" fill="{heat(f)}" opacity="{.6 + .4 * f:.2f}"/>')
    lx, ly = last
    today = (f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="4" fill="none" stroke="{GREEN}" stroke-width="1.8">'
             f'<animate attributeName="r" values="4;16" dur="2.4s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="2.4s" repeatCount="indefinite"/></circle>'
             f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="2.5" fill="{GREEN}"/>')
    return (f'<circle cx="{cx}" cy="{cy}" r="{R * .75:.0f}" fill="url(#core2)" opacity=".8"/>'
            f'<g transform="translate({cx} {cy}) scale(1 .6) rotate(-18)"><g>'
            f'<animateTransform attributeName="transform" type="rotate" from="0" to="-360" dur="300s" repeatCount="indefinite"/>'
            f'{"".join(arms)}{"".join(dust)}{"".join(stars)}{today}</g></g>'
            f'<circle cx="{cx}" cy="{cy}" r="{R * .14:.0f}" fill="url(#halo)"/>')


def galaxy_stats(s, x, y, W=380):
    wk = s["weeks"]
    mx = max(wk) or 1
    sx, sy, sw, sh = x, y + 300, W, 46
    pts = [(sx + k * sw / (len(wk) - 1), sy - v / mx * sh) for k, v in enumerate(wk)]
    line = " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)
    legend = "".join(f'<circle cx="{x + 8 + k * 22}" cy="{y + 196}" r="{1.4 + k * .8:.1f}" fill="{heat(k / 4)}"/>' for k in range(5))
    return "".join([
        T(x, y, "total contributions, 12 mo", 12, MUTED),
        T(x - 3, y + 70, f"{s['total']:,}", 68, FG, SANS, weight=700, ls=-3),
        T(x, y + 112, "active days", 16, MUTED, SANS), T(x + W, y + 112, s["active"], 16, FG, MONO, "end"),
        T(x, y + 142, "longest streak", 16, MUTED, SANS), T(x + W, y + 142, f"{s['longest']} days", 16, FG, MONO, "end"),
        T(x, y + 172, "brightest star", 16, MUTED, SANS), T(x + W, y + 172, f"{s['best'][0]} · {s['best'][1]}", 16, AMBER, MONO, "end"),
        legend, T(x + 120, y + 201, "quiet → busy", 14, MUTED, SANS),
        f'<circle cx="{x + 240}" cy="{y + 196}" r="5" fill="none" stroke="{GREEN}" stroke-width="1.5"/>', T(x + 252, y + 201, "today", 14, MUTED, SANS),
        T(x, y + 240, "weekly activity, 52w", 11, MUTED),
        f'<path d="M{sx},{sy} L{line.replace(" ", " L")} L{sx + sw},{sy}Z" fill="url(#fade)"/>',
        f'<polyline points="{line}" fill="none" stroke="{CYAN}" stroke-width="1.6"/>',
        f'<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="3.5" fill="{GREEN}"/>',
    ])


def galaxy(data, s, mobile=False):
    lab = f"Contribution galaxy: {s['total']} contributions in the last year, one star per day in a spiral, brighter on busier days"
    if mobile:
        body = galaxy_disc(data, 300, 300, 255) + galaxy_stats(s, 60, 560, 480)
        return frame(600, 960, body, lab, "CONTRIBUTION GALAXY", "FIG. 03", seed=31, status="tracking", footer="updated " + data["updated"], extra_defs=GAL_DEFS, nstars=140)
    body = galaxy_disc(data, 350, 296, 262) + galaxy_stats(s, 750, 120)
    return frame(1200, 540, body, lab, "CONTRIBUTION GALAXY", "FIG. 03", seed=31, status="tracking", footer="updated " + data["updated"], extra_defs=GAL_DEFS, nstars=160, sparkles=[(660, 110, 6), (1130, 300, 5)])


# ---------- mission control ----------
def panel(title, no, inner):
    return (f'<rect width="270" height="250" rx="10" fill="{PANEL}" stroke="{BD}"/>'
            + T(20, 32, title, 11, MUTED, ls=1) + T(250, 32, no, 10, FAINT, anchor="end") + inner)


def p_velocity(s):
    cx, cy, r = 135, 158, 86
    f = min(1, s["week"] / max(1, s["peak_week"]))
    th = math.pi * (1 - f)
    ex, ey = cx + r * math.cos(th), cy - r * math.sin(th)
    ang = -90 + 180 * f
    ticks = "".join(
        f'<line x1="{cx + (r - 24) * math.cos(math.pi * k / 20):.1f}" y1="{cy - (r - 24) * math.sin(math.pi * k / 20):.1f}" x2="{cx + (r - (14 if k % 5 else 10)) * math.cos(math.pi * k / 20):.1f}" y2="{cy - (r - (14 if k % 5 else 10)) * math.sin(math.pi * k / 20):.1f}" stroke="{MUTED}" stroke-opacity="{.8 if k % 5 == 0 else .35}"/>'
        for k in range(21))
    return panel("velocity", "a", f"""<path d="M{cx - r},{cy} A{r},{r} 0 0 1 {cx + r},{cy}" fill="none" stroke="{DIM}" stroke-width="12" stroke-linecap="round"/>
<path d="M{cx - r},{cy} A{r},{r} 0 0 1 {ex:.1f},{ey:.1f}" fill="none" stroke="{CYAN}" stroke-width="12" stroke-linecap="round"/>{ticks}
<g transform="rotate({ang:.1f} {cx} {cy})"><path d="M{cx - 3},{cy} L{cx},{cy - r + 22} L{cx + 3},{cy}Z" fill="{FG}"/>
<animateTransform attributeName="transform" type="rotate" from="-90 {cx} {cy}" to="{ang:.1f} {cx} {cy}" dur="1.8s" fill="freeze" calcMode="spline" keySplines=".2 .8 .3 1" keyTimes="0;1"/></g>
<circle cx="{cx}" cy="{cy}" r="7" fill="{PANEL}" stroke="{FG}" stroke-width="1.5"/>
{T(cx - r, cy + 20, '0', 10, MUTED, MONO, 'middle')}{T(cx + r, cy + 20, s['peak_week'], 10, MUTED, MONO, 'middle')}
{T(cx, 206, s['week'], 34, FG, SANS, 'middle', 700)}{T(cx, 230, 'commits this week', 13, MUTED, SANS, 'middle')}""")


def p_fuel(data):
    out = []
    cols = [CYAN, ICE, MUTED, FAINT]
    for k, (name, pct) in enumerate(data["langs"]):
        x, top, hgt = 28 + k * 58, 60, 128
        fh = max(4, (hgt - 6) * pct / 100)
        y1 = top + hgt - 3 - fh
        ticks = "".join(f'<line x1="{x + 36}" y1="{top + hgt * j / 4:.0f}" x2="{x + 41}" y2="{top + hgt * j / 4:.0f}" stroke="{MUTED}" stroke-opacity=".5"/>' for j in range(5))
        out.append(f"""<rect x="{x}" y="{top}" width="34" height="{hgt}" rx="7" fill="#0d1117" stroke="{BD}"/>{ticks}
<rect x="{x + 3}" y="{y1:.0f}" width="28" height="{fh:.0f}" rx="5" fill="{cols[k]}" fill-opacity=".85"><animate attributeName="height" from="0" to="{fh:.0f}" dur="1.5s" fill="freeze"/><animate attributeName="y" from="{top + hgt - 3}" to="{y1:.0f}" dur="1.5s" fill="freeze"/></rect>
<rect x="{x + 6}" y="{top + 6}" width="4" height="{hgt - 12}" rx="2" fill="#fff" opacity=".06"/>
{T(x + 17, top + hgt + 22, name, 12, MUTED, SANS, 'middle')}{T(x + 17, top + hgt + 40, f'{pct}%', 12, FG, MONO, 'middle', 700)}""")
    return panel("fuel / languages", "b", "".join(out))


def p_orbit(s):
    cx, cy, r = 135, 130, 64
    C = 2 * math.pi * r
    f = s["active"] / 365
    ticks = "".join(f'<line x1="{cx + (r + 9) * math.cos(k * math.pi / 6):.1f}" y1="{cy + (r + 9) * math.sin(k * math.pi / 6):.1f}" x2="{cx + (r + 14) * math.cos(k * math.pi / 6):.1f}" y2="{cy + (r + 14) * math.sin(k * math.pi / 6):.1f}" stroke="{MUTED}" stroke-opacity=".6"/>' for k in range(12))
    return panel("days in orbit", "c", f"""<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{DIM}" stroke-width="11"/>{ticks}
<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{CYAN}" stroke-width="11" stroke-linecap="round" stroke-dasharray="{C:.1f}" stroke-dashoffset="{C * (1 - f):.1f}" transform="rotate(-90 {cx} {cy})">
<animate attributeName="stroke-dashoffset" from="{C:.1f}" to="{C * (1 - f):.1f}" dur="1.8s" fill="freeze"/></circle>
<circle r="4.5" fill="#c9d1d9"><animateMotion dur="20s" repeatCount="indefinite" path="M{cx},{cy - r - 24} a{r + 24},{r + 24} 0 1,1 -0.1,0"/></circle>
{T(cx, cy + 10, s['active'], 34, FG, SANS, 'middle', 700)}{T(cx, cy + 30, '/ 365', 12, MUTED, MONO, 'middle')}
{T(cx, 230, 'active days, 12 months', 13, MUTED, SANS, 'middle')}""")


def p_burn(s):
    caps = []
    for k, c in enumerate(s["last14"]):
        x = 22 + k * 16.4
        fill = CYAN if c else DIM
        a = '<animate attributeName="opacity" values="1;.35;1" dur="1.6s" repeatCount="indefinite"/>' if k == 13 else ""
        caps.append(f'<rect x="{x:.1f}" y="186" width="12" height="20" rx="3" fill="{fill}" opacity="{.5 + .5 * (k / 13):.2f}">{a}</rect>')
    nw = measure(str(s["cur"]), SANS, 66, 700)
    rocket = (f'<g transform="translate(222 92)"><path d="M0,-30 C9,-18 10,0 8,14 L-8,14 C-10,0 -9,-18 0,-30Z" fill="#e6edf3"/>'
              f'<circle cy="-8" r="4.5" fill="{CYAN}" stroke="#0b0f1a" stroke-width="1.5"/><path d="M-8,6 L-15,18 L-8,14Z M8,6 L15,18 L8,14Z" fill="{AMBER}"/>'
              f'<g><path d="M-6,15 Q0,46 6,15Z" fill="url(#flame)"/><animateTransform attributeName="transform" type="scale" values="1 1;1 1.25;1 .9;1 1.15;1 1" dur=".6s" repeatCount="indefinite"/></g></g>')
    return panel("engine burn", "d", f"""{rocket}{T(22, 128, s['cur'], 62, FG, SANS, weight=700)}{T(30 + nw, 128, 'day streak', 15, MUTED, SANS)}
{T(22, 164, 'longest', 14, MUTED, SANS)}{T(248, 164, f"{s['longest']} days", 14, FG, MONO, 'end')}
{''.join(caps)}{T(22, 230, 'last 14 days', 12, MUTED, SANS)}""")


DASH_DEFS = f"""<linearGradient id="velg" gradientUnits="userSpaceOnUse" x1="49" x2="221"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{AMBER}"/></linearGradient>
<linearGradient id="orbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{GREEN}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<linearGradient id="flame" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff4d6"/><stop offset=".35" stop-color="{AMBER}"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></linearGradient>""" + "".join(
    f'<linearGradient id="tank{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{mix(c, "#ffffff", .35)}"/><stop offset="1" stop-color="{mix(c, "#000000", .35)}"/></linearGradient>'
    for k, c in enumerate([CYAN, AMBER, GREEN, VIOLET]))


def dashboard(data, s, mobile=False):
    ps = [p_velocity(s), p_fuel(data), p_orbit(s), p_burn(s)]
    lab = f"Mission control: {s['week']} commits this week, top language {data['langs'][0][0]}, {s['active']} active days, {s['cur']} day streak"
    kw = dict(title="MISSION CONTROL", code="FIG. 04", seed=33, status="all systems go", footer="updated " + data["updated"], extra_defs=DASH_DEFS, nstars=50, neb=2)
    if mobile:
        body = "".join(f'<g transform="translate({20 + (k % 2) * 290} {70 + (k // 2) * 268})">{p}</g>' for k, p in enumerate(ps))
        return frame(600, 650, body, lab, **kw)
    body = "".join(f'<g transform="translate({24 + k * 294} 70)">{p}</g>' for k, p in enumerate(ps))
    return frame(1200, 364, body, lab, **kw)


# ---------- orbit clock ----------
def orbit_clock(data):
    cx, cy = 300, 348
    hrs = data["hours"]
    peak = hrs.index(max(hrs))
    mx = max(hrs) or 1
    kind = "no data yet" if not any(hrs) else "night owl" if peak >= 21 or peak <= 4 else "early bird" if peak <= 11 else "daylight builder"
    out = []
    for h, c in enumerate(hrs):
        th = h / 24 * 2 * math.pi - math.pi / 2
        f = c / mx
        r0, r1 = 64, 64 + 6 + f * 118
        out.append(f'<line x1="{cx + r0 * math.cos(th):.1f}" y1="{cy + r0 * math.sin(th):.1f}" x2="{cx + r1 * math.cos(th):.1f}" y2="{cy + r1 * math.sin(th):.1f}" '
                   f'stroke="{CYAN if c else DIM}" stroke-width="12" stroke-linecap="round" opacity="{.25 + .75 * f:.2f}"/>')
        out.append(f'<circle cx="{cx + 202 * math.cos(th):.1f}" cy="{cy + 202 * math.sin(th):.1f}" r="{2.2 if h % 6 == 0 else 1.3}" fill="{MUTED}"/>')
    labels = "".join(T(cx + 224 * math.cos(h / 24 * 2 * math.pi - math.pi / 2), cy + 224 * math.sin(h / 24 * 2 * math.pi - math.pi / 2) + 5, f"{h:02d}", 14, MUTED, MONO, "middle") for h in (0, 6, 12, 18))
    wedges = "".join(
        f'<path d="M0,0 L{196 * math.cos(math.radians(-90 - k * 4)):.1f},{196 * math.sin(math.radians(-90 - k * 4)):.1f} A196,196 0 0 0 {196 * math.cos(math.radians(-90 - (k + 1) * 4)):.1f},{196 * math.sin(math.radians(-90 - (k + 1) * 4)):.1f}Z" fill="{CYAN}" opacity="{.09 * (1 - k / 10):.3f}"/>'
        for k in range(10))
    sweep = (f'<g transform="translate({cx} {cy})"><g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="24s" repeatCount="indefinite"/>'
             f'{wedges}<line x1="0" y1="0" x2="0" y2="-196" stroke="{CYAN}" stroke-opacity=".7" stroke-width="1.5"/><circle cx="0" cy="-196" r="4" fill="{CYAN}"/></g></g>')
    body = f"""{T(30, 84, f'when i commit · pht · {kind}', 13, MUTED)}
<circle cx="{cx}" cy="{cy}" r="202" fill="none" stroke="{CYAN}" stroke-opacity=".22"/>
<circle cx="{cx}" cy="{cy}" r="64" fill="none" stroke="{CYAN}" stroke-opacity=".25" stroke-dasharray="2 4"/>
{sweep}{''.join(out)}{labels}
<circle cx="{cx}" cy="{cy}" r="52" fill="url(#corona)"/><circle cx="{cx}" cy="{cy}" r="17" fill="url(#sun)"/>"""
    return frame(600, 620, body, f"Orbit clock: commits by hour of day in Philippine time, peak at {peak:02d}:00, {kind}",
                 "ORBIT CLOCK", "FIG. 05", seed=35, status=f"peak {peak:02d}:00", status_color=AMBER, footer="updated " + data["updated"], neb=2)


# ---------- golden record ----------
REC_DEFS = """<radialGradient id="gold" cx=".42" cy=".38" r=".75"><stop offset="0" stop-color="#fbe7b0"/><stop offset=".45" stop-color="#d9aa4c"/><stop offset=".85" stop-color="#9c7124"/><stop offset="1" stop-color="#6d4c14"/></radialGradient>"""


def golden_record(data):
    cx, cy, R = 222, 356, 170
    repos = data["repos"]
    tot = max(1, sum(c for _, c in repos))
    grooves = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#4a3410" stroke-opacity=".3" stroke-width=".6"/>' for r in range(66, R - 2, 3))
    bands, r = [], R - 5
    avail = R - 5 - 68 - 2.4 * len(repos)
    for _, c in repos:
        r -= avail * c / tot + 2.4
        bands.append(f'<circle cx="{cx}" cy="{cy}" r="{r + 1.2:.1f}" fill="none" stroke="#5a3e0e" stroke-width="2.4"/><circle cx="{cx}" cy="{cy}" r="{r + 2.6:.1f}" fill="none" stroke="#ffe9b0" stroke-opacity=".25" stroke-width=".6"/>')
    def wedge(a1, a2, fill, op):
        return f'<path d="M{cx},{cy} L{cx + R * math.cos(a1):.1f},{cy + R * math.sin(a1):.1f} A{R},{R} 0 0 1 {cx + R * math.cos(a2):.1f},{cy + R * math.sin(a2):.1f}Z" fill="{fill}" opacity="{op}"/>'
    sheen = wedge(-2.5, -1.9, "#fff", .08) + wedge(.65, 1.25, "#fff", .06) + wedge(-1.0, -.45, "#000", .07) + wedge(2.1, 2.7, "#000", .07)
    rnd = random.Random(14)
    pulsar = []
    for k in range(14):
        a = rnd.uniform(0, 2 * math.pi)
        L = rnd.uniform(24, 48)
        ex, ey = cx + L * math.cos(a), cy + L * math.sin(a)
        pulsar.append(f'<line x1="{cx}" y1="{cy}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{AMBER}" stroke-width=".7" opacity=".85"/>')
        for j in range(rnd.randint(3, 7)):
            p = rnd.uniform(.35, .95)
            px, py = cx + L * p * math.cos(a), cy + L * p * math.sin(a)
            nx, ny = -math.sin(a) * 2.2, math.cos(a) * 2.2
            pulsar.append(f'<line x1="{px - nx:.1f}" y1="{py - ny:.1f}" x2="{px + nx:.1f}" y2="{py + ny:.1f}" stroke="{AMBER}" stroke-width=".6" opacity=".8"/>')
    pulsar.append(f'<line x1="{cx}" y1="{cy}" x2="{cx + 56}" y2="{cy}" stroke="{AMBER}" stroke-width=".8"/>')
    rows = []
    for k, (name, c) in enumerate(repos):
        y = 214 + k * 38
        col = AMBER if k == 0 else FG
        bar = 140 * c / max(1, repos[0][1])
        rows.append(T(410, y, f"a{k + 1}", 11, FAINT) + T(440, y, name[:12].lower(), 13, col) + T(572, y, c, 12, col, MONO, "end")
                    + f'<rect x="440" y="{y + 7}" width="{bar:.0f}" height="2" rx="1" fill="{col}" opacity=".45"/>')
    eq = "".join(f'<rect x="{440 + j * 6}" y="170" width="4" height="10" fill="{AMBER}"><animate attributeName="height" values="{";".join(str(rnd.randint(2, 12)) for _ in range(6))}" dur="{rnd.uniform(.8, 1.4):.2f}s" repeatCount="indefinite"/></rect>' for j in range(5))
    body = f"""{T(30, 84, 'side a · one track per repo · width = commits', 13, MUTED)}
<circle cx="{cx + 5}" cy="{cy + 8}" r="{R}" fill="#000" opacity=".45"/>
<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#gold)"/>{grooves}{''.join(bands)}{sheen}
<circle cx="{cx}" cy="{cy}" r="{R - 1}" fill="none" stroke="#ffe9b0" stroke-opacity=".45" stroke-width="1.5"/>
<g><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="3.6s" repeatCount="indefinite"/>
<circle cx="{cx}" cy="{cy}" r="60" fill="#120d05"/><circle cx="{cx}" cy="{cy}" r="60" fill="none" stroke="#8a6420" stroke-width="1.5"/>
{''.join(pulsar)}{T(cx, cy - 40, 'NE-TYR0', 8, AMBER, HUD, 'middle', ls=1.5)}{T(cx, cy + 50, '16 2/3 RPM', 7, MUTED, MONO, 'middle')}</g>
<circle cx="{cx}" cy="{cy}" r="5" fill="#c9d1d9" stroke="#120d05" stroke-width="2"/>
<g><circle cx="404" cy="166" r="16" fill="#161b22" stroke="{BD}" stroke-width="2"/><circle cx="404" cy="166" r="6" fill="#c9d1d9"/>
<path d="M404,166 L360,214 L326,248" fill="none" stroke="#000" stroke-opacity=".4" stroke-width="7" stroke-linecap="round" transform="translate(4 6)"/>
<path d="M404,166 L360,214 L326,248" fill="none" stroke="#d0d7de" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
<rect x="312" y="242" width="22" height="13" rx="2" fill="#d0d7de" transform="rotate(42 323 248)"/></g>
{T(476, 180, 'now playing', 11, MUTED)}{eq}
{''.join(rows)}{T(410, 214 + 6 * 38 + 4, f'{tot} commits, side a', 12, MUTED)}"""
    return frame(600, 620, body, "Golden record: a spinning gold disc, one track per repo, track width set by commits: " + ", ".join(f"{n} {c}" for n, c in repos),
                 "GOLDEN RECORD", "FIG. 06", seed=37, status="playing", status_color=AMBER, footer="updated " + data["updated"], extra_defs=REC_DEFS, neb=2)


# ---------- mission log ----------
def mission_log(data):
    total, fs = 16, 16
    rows = [typed(0, 46, 112, [("$ tail -n 5 mission.log", GREEN, 0)], .4, 1.4, total, fs)]
    for k, (d, repo, msg) in enumerate(data["log"]):
        rows.append(typed(k + 1, 46, 150 + k * 36, [(d, MUTED, 0), (repo[:12], CYAN, 7), (msg[:28], FG, 20)], 2.2 + k * 2.1, 1.7, total, fs))
    nums = "".join(T(34, 150 + k * 36, f"{k + 1}", 11, MUTED, MONO, "end", extra='opacity=".5"') for k in range(5))
    body = f"""<rect x="18" y="68" width="564" height="280" rx="10" fill="{PANEL}" stroke="{BD}"/>{nums}
<g>{''.join(rows)}</g>{blink_after(46, 312, 10, 18, 2.2 + 4 * 2.1 + 1.7, total)}"""
    return frame(600, 400, body, "Mission log: latest commits. " + "; ".join(f"{d} {r}: {m}" for d, r, m in data["log"]),
                 "MISSION LOG", "FIG. 02", seed=39, status="receiving", footer="updated " + data["updated"], nstars=30, neb=2)


# ---------- transmission ----------
def transmission(data, s):
    rnd = random.Random(21)
    pts = []
    for x in range(0, 451, 5):
        spike = rnd.random() < .12
        pts.append((x, (26 if spike else 9) * math.sin(x / 9) * (.6 + .4 * math.sin(x / 47))))
    def path(dx, amp=1.0):
        return "M" + " L".join(f"{x + dx + 120:.0f},{122 - a * amp:.1f}" for x, a in pts)
    wave = (f'<g clip-path="url(#wv)"><g><animateTransform attributeName="transform" type="translate" from="0 0" to="-450 0" dur="5s" repeatCount="indefinite"/>'
            f'<path d="{path(0, .5)} {path(450, .5)}" fill="none" stroke="{ICE}" stroke-opacity=".25" stroke-width="1.2" transform="translate(0 6)"/>'
            f'<path d="{path(0)} {path(450)}" fill="none" stroke="{CYAN}" stroke-width="1.8"/></g></g>')
    arcs = "".join(f'<path d="M{78 + k * 9},{104 - k * 4} q{8 + k * 3},{18 + k * 4} 0,{36 + k * 8}" fill="none" stroke="{CYAN}" stroke-width="1.6" stroke-linecap="round" opacity="0">'
                   f'<animate attributeName="opacity" values="0;1;0" dur="1.8s" begin="{k * .3:.1f}s" repeatCount="indefinite"/></path>' for k in range(3))
    dish = (f'<path d="M40,92 Q58,128 76,138" fill="none" stroke="#c9d1d9" stroke-width="3" stroke-linecap="round"/>'
            f'<path d="M40,92 Q46,124 76,138 Q52,130 40,92Z" fill="#8b949e" opacity=".35"/>'
            f'<line x1="58" y1="115" x2="72" y2="108" stroke="#c9d1d9" stroke-width="1.6"/><circle cx="73" cy="107" r="2.6" fill="{CYAN}"/>'
            f'<path d="M58,130 L50,156 L66,156Z" fill="#30363d" stroke="#8b949e"/>')
    lvl = min(5, 1 + s["week"] // 6)
    bars = "".join(f'<rect x="{488 + k * 16}" y="{262 - (k + 1) * 10}" width="10" height="{(k + 1) * 10}" rx="2" fill="{CYAN if k < lvl else DIM}"/>' for k in range(5))
    name, note = data["building"]
    body = f"""<clipPath id="wv"><rect x="120" y="76" width="452" height="92"/></clipPath>
{dish}{arcs}
<rect x="120" y="76" width="452" height="92" rx="8" fill="{PANEL}" stroke="{BD}"/>
<line x1="120" y1="122" x2="572" y2="122" stroke="{BD}" stroke-dasharray="2 5"/>{wave}
{T(30, 214, 'currently building', 12, MUTED)}
{T(28, 258, name.lower(), 34, FG, weight=700, ls=-1)}
{T(30, 292, '> ' + note, 16, CYAN, MONO)}
{bars}{T(570, 288, f"{s['week']} commits / 7d", 12, MUTED, MONO, 'end')}
{T(30, 334, '1420.4 mhz · hydrogen line', 11, FAINT)}"""
    return frame(600, 400, body, f"Transmission: currently building {name}, {note}, {s['week']} commits this week",
                 "TRANSMISSION", "FIG. 01", seed=41, status="live", status_color=RED, footer="updated " + data["updated"], nstars=30, neb=2)
