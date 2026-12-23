"""Builds every SVG in assets/. Stdlib only.

python scripts/build.py --live   real data (needs GH_TOKEN and GH_USER)
python scripts/build.py          sample data, for local previews
"""
import base64, datetime as dt, html, json, os, random, re, shutil, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PHT = dt.timezone(dt.timedelta(hours=8))

# ---------- edit these ----------
INFO = [("os", "Windows (not arch btw)"), ("host", "i9-13900H · 8GB · no dGPU"), ("shell", "powershell"),
        ("lang", "python, html/css"), ("focus", "ai/ml, astrophysics, cybersecurity"),
        ("learn", None), ("open", "research, internships")]   # learn comes from profile.yml
BUTTONS = [("e", "email"), ("l", "linkedin"), ("i", "instagram"), ("p", "portfolio")]
# RON wordmark: (x offset, path)
MARK = [(0, "M0,100L0,16L40,0L72,16L72,52L56,66L80,100L46,100L34,40L22,100Z"),
        (79, "M0,22L22,0L50,0L72,22L72,78L50,100L22,100L0,78ZM22,30L30,22L42,22L50,30L50,70L42,78L30,78L22,70Z"),
        (158, "M0,100L0,16L14,0L28,16L56,0L70,16L70,100L46,100L34,40L22,100Z")]
TH = {"dark": dict(bg="#0b0b0c", win="#121214", fg="#e8e6e3", mut="#7d7a76", line="#2c2c30", paper="#ebe8e2"),
      "light": dict(bg="#e9e7e2", win="#faf9f6", fg="#171717", mut="#77736d", line="#c9c5be", paper="#ffffff")}


def font(weight):
    data = (ROOT / f"scripts/fonts/jetbrains-mono-latin-{weight}-normal.woff2").read_bytes()
    return f"@font-face{{font-family:M;font-weight:{weight};src:url(data:font/woff2;base64,{base64.b64encode(data).decode()})}}"


CSS = (font(400) + font(700) + "text{font-family:M,ui-monospace,monospace}"
       ".in{animation:in .3s both}@keyframes in{from{opacity:0}}"
       ".mk{stroke-dasharray:1;animation:draw 3.5s ease-in-out both,fill 2s ease both}.glint{stroke-dasharray:.18 .82;stroke-dashoffset:.18;animation:glint 8s linear infinite}@keyframes glint{to{stroke-dashoffset:-.82}}.breathe{animation:breathe 3s ease-in-out infinite}@keyframes breathe{50%{opacity:.2}}.scan{animation:scan 3s 3s ease-in-out infinite alternate both;opacity:.9}@keyframes scan{to{transform:translateX(216px)}}.wipe2{animation:wipe2 50s cubic-bezier(.7,0,.2,1) infinite both}@keyframes wipe2{1.2%,5.2%{transform:translateX(202px)}6.4%,100%{transform:translateX(404px)}}.rise{animation:rise 50s cubic-bezier(.2,1.6,.4,1) infinite both}@keyframes rise{0%,.5%{transform:translateY(30px)}1.9%,100%{transform:none}}.fly{animation:fly 50s ease-in-out infinite both}@keyframes fly{0%,2.4%{transform:none}3.2%{transform:translate(18px,-18px)}3.21%{transform:translate(-18px,18px)}4.2%,100%{transform:none}}.run{stroke-dasharray:.22 .78;stroke-dashoffset:.22;opacity:0;animation:run 50s linear infinite}@keyframes run{0%{stroke-dashoffset:.22;opacity:1}5.4%{stroke-dashoffset:-1.28;opacity:1}5.5%,100%{stroke-dashoffset:-1.28;opacity:0}}.burst{opacity:0;transform-box:fill-box;transform-origin:center;animation:burst 50s ease-out infinite both}@keyframes burst{0%,5.9%{opacity:0;transform:none}6%{opacity:1;transform:none}8%,100%{opacity:0;transform:scale(1.04,1.2)}}@keyframes fill{from{fill-opacity:0}}"
       ".feed{animation:feed 2.4s steps(30,end) both}@keyframes feed{from{transform:translateY(-660px)}}"
       ".dr{stroke-dasharray:1;animation:draw 2.8s 1.2s cubic-bezier(.4,0,.2,1) both}@keyframes draw{from{stroke-dashoffset:1}}"
       ".wipe{animation:in 1.2s 2.6s both}"
       ".ping{animation:ping 2s ease-out infinite;transform-box:fill-box;transform-origin:center}"
       "@keyframes ping{from{transform:scale(1);opacity:.9}to{transform:scale(3.4);opacity:0}}"
       "@media (prefers-reduced-motion:reduce){*{animation:none!important}.ping,.scan{opacity:0}}")


class SVG:
    def __init__(s, w, h, theme):
        s.w, s.h, s.o = w, h, []
        s.c = dict(TH[theme], ink="#161616", grey="#6f6b66")

    def add(s, x):
        s.o.append(x)

    def rect(s, x, y, w, h, fill="none", stroke=None, sw=1, cls=""):
        st = f' stroke="{s.c[stroke]}" stroke-width="{sw}"' if stroke else ""
        s.add(f'<rect class="{cls}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{s.c.get(fill, fill)}"{st}/>')

    def text(s, x, y, t, fill="fg", size=13, bold=False, anchor="start", cls="", delay=None):
        sty = f' style="animation-delay:{delay:.2f}s"' if delay is not None else ""
        s.add(f'<text class="{cls}"{sty} x="{x:g}" y="{y:g}" fill="{s.c[fill]}" font-size="{size}" '
              f'font-weight="{700 if bold else 400}" text-anchor="{anchor}" xml:space="preserve">{html.escape(str(t))}</text>')

    def window(s, x, y, w, h, focus=False):
        s.rect(x, y, w, h, "win", "fg" if focus else "line", 2 if focus else 1.5)

    def prompt(s, x, y, cmd):
        """First line of a window whose top-left corner is (x, y)."""
        s.text(x + PAD, y + PAD + 9, "$ " + cmd, "mut", 12)

    def render(s):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}">'
                f'<style>{CSS}</style>' + "".join(s.o) + "</svg>")


PAD = 16  # the one inner margin every window uses


def learning():
    for line in (ROOT / "profile.yml").read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("- [~]"):
            return line.split("[~]", 1)[1].strip()[:30]
    return "picking the next course"


def hero(theme, mobile):
    W, H = (420, 380) if mobile else (900, 228)
    s = SVG(W, H, theme)
    s.rect(0, 0, W, H, "bg")
    s.window(4, 4, W - 8, 24)
    for i, n in enumerate("1234"):
        if i == 0:
            s.rect(9, 7, 20, 18, "fg")
        s.text(19 + i * 24, 21, n, "bg" if i == 0 else "mut", 12, True, "middle")
    s.text(W / 2, 21, "ron@thinkpad: ~", "mut", 12, anchor="middle")
    s.text(W - 28, 21, "PHT" if mobile else "bohol, ph · UTC+8", "mut", 12, anchor="end")
    s.add(f'<circle class="breathe" cx="{W - 14}" cy="16" r="5" fill="{s.c["fg"]}"/>')

    def mark(x, y, k):
        paths = "".join(
            f'<path class="mk" style="animation-delay:{i * .9:.1f}s,{2.6 + i * .5:.1f}s" transform="translate({dx},0)" d="{d}" pathLength="1" '
            f'fill="{s.c["fg"]}" fill-rule="evenodd" stroke="{s.c["fg"]}" stroke-width="2" stroke-linejoin="round"/>'
            for i, (dx, d) in enumerate(MARK))
        glint = "".join(
            f'<path class="glint" style="animation-delay:{6 + i * .7:.1f}s" transform="translate({dx},0)" d="{d}" pathLength="1" '
            f'fill="none" stroke="{s.c["mut"]}" stroke-width="3.5" stroke-linejoin="round"/>'
            for i, (dx, d) in enumerate(MARK))
        s.add(f'<g transform="translate({x},{y}) scale({k})">{paths}{glint}</g>')

    if mobile:
        s.window(4, 36, 412, 144, True)
        s.prompt(4, 36, "./ron")
        mark(135, 72, .64)
        s.text(210, 161, "ron araneta", "mut", 12, anchor="middle")
        x, y, w, h = 4, 188, 412, 188
    else:
        s.window(4, 36, 344, 188, True)
        s.prompt(4, 36, "./ron")
        mark(82.4, 72, .8)
        s.text(176, 183, "ron araneta", "fg", 19, True, "middle")
        s.text(176, 205, "student · builder · founder", "mut", 12, anchor="middle")
        x, y, w, h = 356, 36, 540, 188
    s.window(x, y, w, h)
    s.prompt(x, y, "neofetch")
    X, fs = x + PAD, 13 if mobile else 14
    for i, (k, v) in enumerate(INFO):
        yy, d = y + 49 + i * 20, .4 + i * .15
        s.text(X, yy, k, "fg", fs, True, cls="in", delay=d)
        s.text(X + 64, yy, v or learning(), "fg", fs, cls="in", delay=d)
    return s.render()


def stats(days):
    """days: [(date, count)] ascending, starting on the 1st of a month."""
    counts = [c for _, c in days]
    months = {}
    for d, c in days:
        months[(d.year, d.month)] = months.get((d.year, d.month), 0) + c
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    best = max(days, key=lambda x: x[1])
    return dict(total=sum(counts), active=sum(1 for c in counts if c), longest=longest, best=best,
                months=[(dt.date(y, m, 1).strftime("%b").lower(), v) for (y, m), v in months.items()])


def progress(days, theme, mobile):
    st = stats(days)
    W, H = (420, 736) if mobile else (900, 432)
    s = SVG(W, H, theme)
    T, add, c = s.text, s.add, s.c
    F, MU, L, INK, GREY = c["fg"], c["mut"], c["line"], c["ink"], c["grey"]
    s.rect(0, 0, W, H, "bg")
    total, today = st["total"], days[-1][0]
    months = st["months"]
    mm = max(v for _, v in months) or 1
    best_d, best_v = st["best"]

    # receipt
    rw = 412 if mobile else 344
    s.window(4, 4, rw, 424)
    s.prompt(4, 4, "lpr receipt.txt")
    x0 = 4 + (rw - 300) / 2
    x1, m = x0 + 300, x0 + 150
    s.rect(x0 - 6, 38, 312, 10, "bg", "mut", 1.5)
    add(f'<clipPath id="slot"><rect x="0" y="44" width="{W}" height="370"/></clipPath><g clip-path="url(#slot)"><g class="feed">')
    w = 300 / 30
    pts = f"{x0},44 {x1},44 " + " ".join(f"{x1 - i * w:g},{405 + (7 if i % 2 else 0)}" for i in range(31))
    add(f'<polygon points="{pts}" fill="{c["paper"]}" stroke="{L}"/>')

    def dash(y, kind="4 4"):
        add(f'<line x1="{x0 + 18:g}" y1="{y}" x2="{x1 - 18:g}" y2="{y}" stroke="{INK}" stroke-dasharray="{kind}" opacity=".7"/>')

    T(m, 68, "COMMIT RECEIPT", "ink", 20, True, "middle")
    T(x0 + 18, 84, "last 12 months", "grey", 10)
    T(x1 - 18, 84, today.strftime("%d %b %Y").upper(), "grey", 10, anchor="end")
    dash(92)
    for i, (label, v) in enumerate(months):
        y, peak = 108 + i * 14, v == mm and v > 0
        T(x0 + 18, y, label.upper(), "ink", 12, peak)
        segments = max(int(v / mm * 150 // 5), 1 if v else 0)
        for k in range(segments):
            s.rect(x0 + 62 + k * 5, y - 9, 3, 10, "ink")
        if not v:
            s.rect(x0 + 62, y - 9, 1.5, 10, "grey")
        add(f'<line x1="{x0 + 68 + segments * 5:g}" y1="{y - 3}" x2="{x1 - 56:g}" y2="{y - 3}" stroke="{GREY}" stroke-dasharray="1 4" opacity=".6"/>')
        T(x1 - 18, y, v, "ink", 12, peak, "end")
    dash(271)
    s.rect(x0 + 12, 278, 276, 26, "ink")
    add(f'<text x="{x0 + 24:g}" y="296" fill="{c["paper"]}" font-size="15" font-weight="700">TOTAL</text>'
        f'<text x="{x1 - 24:g}" y="296" fill="{c["paper"]}" font-size="17" font-weight="700" text-anchor="end">{total}</text>')
    when = best_d.strftime("%b %d").lower() if best_v else "-"
    for i, (k, v) in enumerate([("active days", st["active"]), ("best streak", f'{st["longest"]} days'), (f"best day ({when})", best_v)]):
        T(x0 + 18, 318 + i * 15, k, "ink", 11)
        T(x1 - 18, 318 + i * 15, v, "ink", 11, True, "end")
    dash(357)
    r, x = random.Random(4), x0 + 38
    while x < x1 - 44:
        bw = r.choice([1.5, 3, 4.5])
        s.rect(x, 364, bw, 18, "ink")
        x += bw + r.choice([2, 3])
    s.rect(x0 + 38, 361, 3, 24, "grey", cls="scan")
    T(m, 397, "thank you for scrolling", "grey", 10, anchor="middle")
    add("</g></g>")
    s.rect(x0, 43, 300, 3, "fg")

    # climb
    ox, oy, cw = (4, 436, 412) if mobile else (356, 4, 540)
    ch = 296 if mobile else 424
    s.window(ox, oy, cw, ch)
    s.prompt(ox, oy, "./climb --12mo")
    T(ox + PAD, oy + 66, total, "fg", 38, True)
    T(ox + PAD, oy + 84, "contributions, and counting", "mut", 12)
    T(ox + cw - PAD, oy + 50, f"+{months[-1][1]} in {months[-1][0]}", "fg", 16, True, "end")
    T(ox + cw - PAD, oy + 69, f'{total / max(st["active"], 1):.1f} per active day', "mut", 12, anchor="end")
    gx0, gx1, gy0, gy1 = ox + PAD + 26, ox + cw - PAD - 5, oy + 118, oy + ch - 48
    # round the y axis and pick a milestone spacing that gives at most 5 lines
    step = next(n for n in (100, 200, 250, 500, 1000, 2000, 2500, 5000, 10000, 20000) if total / n < 5)
    top = (total // step + 1) * step
    n = len(days)
    cum = [0]
    for _, v in days:
        cum.append(cum[-1] + v)
    X = lambda i: gx0 + i / n * (gx1 - gx0)
    Y = lambda v: gy1 - v / top * (gy1 - gy0)
    for v in range(0, top + 1, step):
        add(f'<line x1="{gx0}" y1="{Y(v):.1f}" x2="{gx1}" y2="{Y(v):.1f}" stroke="{L}" stroke-dasharray="2 4"/>')
        T(gx0 - 8, round(Y(v) + 4, 1), v, "mut", 10, anchor="end")
    line = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(cum))
    add(f'<defs><pattern id="h" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<line x1="0" y1="0" x2="0" y2="6" stroke="{F}" stroke-width="1.4" opacity=".3"/></pattern></defs>')
    add(f'<polygon class="wipe" points="{gx0},{gy1} {line} {gx1},{gy1}" fill="url(#h)"/>')
    add(f'<polyline class="dr" pathLength="1" points="{line}" fill="none" stroke="{F}" stroke-width="2.6" stroke-linejoin="round"/>')
    last_y = None
    for k, mark in enumerate(range(step, total + 1, step)):
        i = next(i for i, v in enumerate(cum) if v >= mark)
        x, y = X(i), Y(cum[i])
        if last_y is not None and last_y - y < 34:   # one big day can cross two marks
            continue
        last_y = y
        add(f'<g class="in" style="animation-delay:{2.4 + k * .35:.2f}s"><line x1="{x:.1f}" y1="{y:.1f}" x2="{x - 26:.1f}" y2="{y - 22:.1f}" stroke="{MU}"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{c["win"]}" stroke="{F}" stroke-width="2"/>')
        anchor, tx = ("end", x - 30) if x - 80 > gx0 else ("start", x - 20)
        T(round(tx, 1), round(y - 28, 1), mark, "fg", 14, True, anchor)
        T(round(tx, 1), round(y - 15, 1), days[i - 1][0].strftime("%b %d").lower(), "mut", 10, anchor=anchor)
        add("</g>")
    ex, ey = X(n), Y(total)
    add(f'<circle class="ping" cx="{ex:.1f}" cy="{ey:.1f}" r="5" fill="none" stroke="{F}"/><circle cx="{ex:.1f}" cy="{ey:.1f}" r="5" fill="{F}"/>')
    T(round(ex - 2, 1), round(ey - 14, 1), "now", "fg", 11, True, "end")
    start = 0
    for label, v in months:
        first = days[start][0]
        length = sum(1 for d, _ in days[start:] if (d.year, d.month) == (first.year, first.month))
        add(f'<line x1="{X(start):.1f}" y1="{gy1}" x2="{X(start):.1f}" y2="{gy1 + 5}" stroke="{MU}"/>')
        if length >= 15:   # a month that just started has no room for a label
            cx = round(X(start + length / 2), 1)
            T(cx, gy1 + 16, label[0] if mobile else label, "mut", 10, anchor="middle")
            T(cx, gy1 + 30, f"+{v}", "fg" if v else "mut", 10, v == mm and v > 0, "middle")
        start += length
    return s.render()


def combine(days, theme, mobile):
    """About panel and stats in one image, so GitHub can't put a gap between them."""
    top, low = hero(theme, mobile), progress(days, theme, mobile)
    size = lambda x: [int(n) for n in re.search(r'viewBox="0 0 (\d+) (\d+)"', x).groups()]
    (w, h), (_, h2) = size(top), size(low)
    y = h  # both halves keep a 4px margin, so the gutter is 8px like everywhere else
    low = re.sub(r"<style>.*?</style>", "", low, flags=re.S).replace("<svg ", f'<svg y="{y}" ', 1)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {y + h2}" width="{w}" height="{y + h2}">'
            f'<rect width="{w}" height="{y + h2}" fill="{TH[theme]["bg"]}"/>{top}{low}</svg>')


def button(theme, key, label, mobile=False):
    """A tile a quarter of the page wide. Plays once every 50s."""
    d = 2.5 + [k for k, _ in BUTTONS].index(key) * .35
    W, H, w, h = (105, 58, 97, 50) if mobile else (225, 46, 217, 38)
    s = SVG(W, H, theme)
    fg = s.c["fg"]
    at = lambda extra=0: f'style="animation-delay:{d + extra:.2f}s"'
    size = 12 if mobile else 14
    box = (43, 12, 19, 18) if mobile else (12, 12, 22, 22)
    kx, ky = box[0] + box[2] / 2, box[1] + box[3] - 5
    lx, ly = (W / 2 - len(label) * size * .3, 43) if mobile else (44, 28)

    def face(back, front, bold, rise):
        s.rect(*box, front)
        s.add(f'<g class="rise" {at()}>' if rise else '<g>')
        s.text(kx, ky, key, back, 12, True, "middle")
        s.add('</g>')
        for i, ch in enumerate(label):
            s.add(f'<g class="rise" {at(.05 * (i + 1))}>' if rise else '<g>')
            s.text(round(lx + i * size * .6, 1), ly, ch, front, size, bold)
            s.add('</g>')

    s.rect(0, 0, W, H, "bg")
    s.window(4, 4, w, h)
    face("bg", "fg", False, False)
    if not mobile:
        s.text(W - 12, ly, "↗", "fg", 14, anchor="end")
    s.add(f'<style>@keyframes wipe2{{1.2%,5.2%{{transform:translateX({w}px)}}6.4%,100%{{transform:translateX({2 * w}px)}}}}</style>'
          f'<clipPath id="w"><rect class="wipe2" {at()} x="{4 - w}" y="4" width="{w}" height="{h}"/></clipPath>'
          f'<clipPath id="a"><rect x="{W - 28}" y="11" width="20" height="24"/></clipPath><g clip-path="url(#w)">')
    s.rect(4, 4, w, h, "fg")
    face("fg", "bg", True, True)
    if not mobile:
        s.add(f'<g clip-path="url(#a)"><g class="fly" {at()}>')
        s.text(W - 12, ly, "↗", "bg", 14, True, "end")
        s.add('</g></g>')
    s.add('</g>')
    r, b = 4 + w, 4 + h
    for path in (f"M4 4H{r}V{b}H4Z", f"M{r} {b}H4V4H{r}Z"):
        s.add(f'<path class="run" {at()} d="{path}" pathLength="1" fill="none" stroke="{fg}" stroke-width="2.5"/>')
    s.add(f'<rect class="burst" {at()} x="4" y="4" width="{w}" height="{h}" fill="none" stroke="{fg}" stroke-width="1.5"/>')
    return s.render()


def window_start(today):
    """1st of the month 11 months ago, so the receipt always has 12 rows."""
    y, m = (today.year, today.month - 11) if today.month == 12 else (today.year - 1, today.month + 1)
    return dt.date(y, m, 1)


def fetch(today):
    query = """query($u:String!,$from:DateTime!,$to:DateTime!){user(login:$u){contributionsCollection(from:$from,to:$to){
    contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""
    start = window_start(today)
    variables = {"u": os.environ["GH_USER"], "from": dt.datetime.combine(start, dt.time(0), PHT).isoformat(),
                 "to": dt.datetime.combine(today, dt.time(23, 59, 59), PHT).isoformat()}
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query, "variables": variables}).encode(),
                                 {"Authorization": f"Bearer {os.environ['GH_TOKEN']}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        raise RuntimeError(data["errors"])
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    cal = {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}
    span = (today - start).days + 1
    return [(start + dt.timedelta(i), cal.get((start + dt.timedelta(i)).isoformat(), 0)) for i in range(span)]


def sample(today):
    r, start = random.Random(7), window_start(today)
    return [(start + dt.timedelta(i), r.randint(1, 9) if i > 160 and r.random() < .4 else 0) for i in range((today - start).days + 1)]


def build(days):
    out = {}
    for theme in TH:
        for mobile in (False, True):
            suffix = theme + ("-mobile" if mobile else "")
            out[f"hero-{suffix}.svg"] = combine(days, theme, mobile)
        for key, label in BUTTONS:
            out[f"btn-{label}-{theme}.svg"] = button(theme, key, label)
            out[f"btn-{label}-{theme}-mobile.svg"] = button(theme, key, label, True)
    shutil.rmtree(ROOT / "assets", ignore_errors=True)
    (ROOT / "assets").mkdir()
    for name, svg in out.items():
        (ROOT / "assets" / name).write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    today = dt.datetime.now(PHT).date()
    days = fetch(today) if "--live" in sys.argv else sample(today)   # fetch raises, so bad data never overwrites good
    build(days)
    print(f"built: {stats(days)['total']} contributions")
