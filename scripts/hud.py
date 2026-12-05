"""v4 design system: NASA mission-document minimalism. Space Mono everywhere, flat UI, gradients only on physical objects."""
import base64, html, io, math, random, re
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools import subset

HERE = Path(__file__).resolve().parent

# ---------- palette: white, gray, one accent; amber for warm objects; green only for prompts ----------
BG, PANEL = "#0a0d14", "#0d1117"
CYAN, ICE, AMBER, GREEN, RED, VIOLET = "#58a6ff", "#9ecbff", "#f0b45a", "#3fb950", "#f85149", "#a371f7"
FG, MUTED, FAINT, BD, DIM = "#e6edf3", "#8b949e", "#484f58", "#30363d", "#1c2129"

# ---------- font: Space Mono (OFL), subset + embedded so it renders inside <img> ----------
FONTS = {("RonSM", 400): "SpaceMono-Regular.ttf", ("RonSM", 700): "SpaceMono-Bold.ttf"}
MONO = SANS = HUD = "RonSM, ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
ADV = .612  # Space Mono advance width in em
_tt = {}


def _font(key):
    if key not in _tt:
        _tt[key] = TTFont(str(HERE / "fonts" / FONTS[key]))
    return _tt[key]


def measure(s, fam=MONO, size=14, weight=400, ls=0):
    f = _font(("RonSM", 700 if weight >= 600 else 400))
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    return sum(hmtx[cmap.get(ord(c), cmap[32])][0] for c in s) / upm * size + ls * max(0, len(s) - 1)


def _woff2(key, chars):
    o = subset.Options()
    o.flavor, o.layout_features, o.hinting, o.desubroutinize, o.name_IDs, o.notdef_outline = "woff2", ["kern"], False, True, ["*"], True
    f = subset.load_font(str(HERE / "fonts" / FONTS[key]), o)
    s = subset.Subsetter(o)
    s.populate(text="".join(sorted(chars)) + " ")
    s.subset(f)
    b = io.BytesIO()
    subset.save_font(f, b, o)
    return base64.b64encode(b.getvalue()).decode()


def embed_fonts(svg):
    used = {}
    for m in re.finditer(r"<text\b([^>]*)>(.*?)</text>", svg, re.S):
        attrs, inner = m.groups()
        if 'font-family="RonSM' not in attrs:
            continue
        w = re.search(r'font-weight="(\d+)"', attrs)
        key = ("RonSM", 700 if w and int(w.group(1)) >= 600 else 400)
        used.setdefault(key, set()).update(html.unescape(re.sub(r"<[^>]+>", "", inner)))
    css = "".join(f"@font-face{{font-family:RonSM;font-weight:{w};src:url(data:font/woff2;base64,{_woff2((k, w), ch)}) format('woff2')}}"
                  for (k, w), ch in sorted(used.items()))
    return svg.replace("<defs>", f"<defs><style>{css}</style>", 1)


# ---------- helpers ----------
def mix(a, b, t):
    t = max(0, min(1, t))
    a, b = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def heat(f):
    return mix(CYAN, "#ffffff", f / .5) if f < .5 else mix("#ffffff", AMBER, (f - .5) / .5)


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def T(x, y, s, size=14, fill=FG, fam=MONO, anchor="start", weight=400, ls=0, extra=""):
    l = f' letter-spacing="{ls}"' if ls else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{MONO}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" font-weight="{weight}"{l} {extra}>{esc(s)}</text>')


def typed(i, x, y, parts, t0, dur, total, fs):
    cw = fs * ADV
    n = max(off + len(s) for s, _, off in parts)
    w = n * cw + 2
    k0, k1 = t0 / total, (t0 + dur) / total
    txt = "".join(T(x + off * cw, y, s, fs, c, extra=f'xml:space="preserve" textLength="{len(s) * cw:.1f}" lengthAdjust="spacing"') for s, c, off in parts)
    return (f'<clipPath id="ty{i}"><rect x="{x - 1}" y="{y - fs}" height="{fs + 9}" width="0">'
            f'<animate attributeName="width" values="0;0;{w:.0f};{w:.0f};0" keyTimes="0;{k0:.4f};{k1:.4f};0.97;1" dur="{total}s" repeatCount="indefinite"/></rect></clipPath>'
            f'<g clip-path="url(#ty{i})">{txt}</g>')


def blink_after(x, y, w, h, t_on, total, color=GREEN):
    vals, keys, t, on = ["0"], ["0"], t_on, True
    while t < total * .97:
        keys.append(f"{t / total:.4f}"); vals.append("1" if on else "0")
        on, t = not on, t + .5
    keys.append("1"); vals.append("0")
    return (f'<rect x="{x:.1f}" y="{y}" width="{w}" height="{h}" fill="{color}" opacity="0">'
            f'<animate attributeName="opacity" values="{";".join(vals)}" keyTimes="{";".join(keys)}" calcMode="discrete" dur="{total}s" repeatCount="indefinite"/></rect>')


def sparkle(x, y, s, op=.9, twinkle=None):
    """4-point star, the one decorative accent."""
    d = f"M{x},{y - s} Q{x + s * .14},{y - s * .14} {x + s},{y} Q{x + s * .14},{y + s * .14} {x},{y + s} Q{x - s * .14},{y + s * .14} {x - s},{y} Q{x - s * .14},{y - s * .14} {x},{y - s}Z"
    a = f'<animate attributeName="opacity" values="{op};.15;{op}" dur="{twinkle}s" repeatCount="indefinite"/>' if twinkle else ""
    return f'<path d="{d}" fill="#fff" opacity="{op}">{a}</path>'


def cross(x, y, s=5, color=FAINT):
    return f'<path d="M{x - s},{y}H{x + s}M{x},{y - s}V{y + s}" stroke="{color}" stroke-width="1"/>'


RAMP = " .:-=+*#%@"


def ascii_field(x0, y0, cols, rows, fs, seed, corner="br", color=MUTED, op=.28):
    """Dithered ASCII texture that fades away from one corner."""
    rnd = random.Random(seed)
    out = []
    for r in range(rows):
        line = []
        for c in range(cols):
            u, v = c / max(1, cols - 1), r / max(1, rows - 1)
            if "r" in corner: u = 1 - u
            if "b" in corner: v = 1 - v
            dens = max(0, 1 - math.hypot(u, v) * .95) ** 1.4 * rnd.uniform(.55, 1.25)
            line.append(RAMP[min(len(RAMP) - 1, int(dens * len(RAMP)))] if rnd.random() < .85 else " ")
        s = "".join(line)
        out.append(T(x0, y0 + r * fs * 1.15, s, fs, color, extra=f'xml:space="preserve" textLength="{cols * fs * ADV:.1f}" lengthAdjust="spacing"'))
    return f'<g opacity="{op}">{"".join(out)}</g>'


def ascii_disc(cx, cy, R, fs, color, light=(-.5, -.6, .62)):
    """Sphere shaded with ASCII characters (lambert lighting)."""
    cw, lh = fs * ADV, fs * .95
    rows = int(2 * R / lh)
    lx, ly, lz = light
    n = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / n, ly / n, lz / n
    out = []
    for r in range(rows + 1):
        y = -R + r * lh
        cols = int(2 * R / cw)
        chars = []
        for c in range(cols + 1):
            x = -R + c * cw
            d = x * x + y * y
            if d > R * R:
                chars.append(" ")
                continue
            z = math.sqrt(R * R - d)
            b = max(0, (x * lx + y * ly + z * lz) / R) * .85 + .15
            chars.append(RAMP[min(len(RAMP) - 1, 1 + int(b * (len(RAMP) - 1)))])
        s = "".join(chars)
        if s.strip():
            out.append(T(cx - R, cy + y + fs * .35, s, fs, color, weight=700, extra=f'xml:space="preserve" textLength="{len(s) * cw:.1f}" lengthAdjust="spacing"'))
    return "".join(out)


def common_defs():
    return f"""<radialGradient id="sun" cx=".38" cy=".35" r=".75"><stop offset="0" stop-color="#fff4d6"/><stop offset=".4" stop-color="#ffd27a"/><stop offset=".8" stop-color="{AMBER}"/><stop offset="1" stop-color="#b8631f"/></radialGradient>
<radialGradient id="corona"><stop offset="0" stop-color="{AMBER}" stop-opacity=".45"/><stop offset=".4" stop-color="{AMBER}" stop-opacity=".12"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>
<radialGradient id="halo"><stop offset="0" stop-color="#fff" stop-opacity=".8"/><stop offset=".3" stop-color="{ICE}" stop-opacity=".25"/><stop offset="1" stop-color="{ICE}" stop-opacity="0"/></radialGradient>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity=".3"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>"""


def starfield(w, h, rnd, n, sparkles=()):
    out = []
    for _ in range(n):
        x, y, r, o = rnd.uniform(0, w), rnd.uniform(0, h), rnd.choice([.5, .7, .9, 1.1]), rnd.uniform(.15, .55)
        if 22 < y < 50 or y > h - 34:
            continue  # keep the label strip and footer clean
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" opacity="{o:.2f}"/>')
    for k, (x, y, s) in enumerate(sparkles):
        out.append(sparkle(x, y, s, .85, 4 + k if k % 2 == 0 else None))
    return "".join(out)


def frame(w, h, body, label, title=None, code=None, seed=1, status=None, status_color=GREEN, footer=None,
          extra_defs="", nstars=None, sparkles=(), **_):
    rnd = random.Random(seed)
    n = nstars if nstars is not None else int(w * h / 6000)
    head = ""
    if title:
        cw = measure(code + "  ", size=13, ls=1)
        head = T(30, 41, code, 13, MUTED, ls=1) + T(30 + cw, 41, title, 13, FG, weight=700, ls=1)
        if status:
            sw = measure(status, size=13)
            head += (T(w - 30, 41, status, 13, MUTED, anchor="end")
                     + f'<circle cx="{w - 42 - sw:.0f}" cy="36.5" r="3.5" fill="{status_color}"><animate attributeName="opacity" values="1;.25;1" dur="2s" repeatCount="indefinite"/></circle>')
        head += f'<line x1="30" y1="54" x2="{w - 30}" y2="54" stroke="{BD}"/>'
    foot = T(w - 30, h - 20, footer, 11, FAINT, anchor="end") if footer else ""
    marks = cross(16, 16) + cross(w - 16, 16) + cross(16, h - 16) + cross(w - 16, h - 16)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
<defs>{common_defs()}<clipPath id="card"><rect width="{w}" height="{h}" rx="14"/></clipPath>{extra_defs}</defs>
<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="{BG}"/>{starfield(w, h, rnd, n, sparkles)}
{body}{head}{foot}{marks}
</g><rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="none" stroke="{BD}"/></svg>"""
    return embed_fonts(svg)
