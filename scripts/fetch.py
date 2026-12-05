"""Pulls real GitHub data for the telemetry cards. Stdlib only.

Env: GH_TOKEN (GITHUB_TOKEN works; a PROFILE_TOKEN PAT adds private-repo activity), GH_USER.
Private repos only ever feed aggregates (hours, languages, totals). Names and commit
messages shown on the cards come from public repos only.
"""
import datetime as dt, json, os, urllib.request, urllib.error
from pathlib import Path

API = "https://api.github.com"
PHT = dt.timezone(dt.timedelta(hours=8))
SHORT = {"JavaScript": "JS", "TypeScript": "TS", "Jupyter Notebook": "Jupyter", "C++": "C++", "HTML": "HTML", "CSS": "CSS"}


class GH:
    def __init__(self, token):
        self.h = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "User-Agent": "ne-tyr0-telemetry"}

    def get(self, path, params=None):
        q = ("?" + "&".join(f"{k}={v}" for k, v in params.items())) if params else ""
        req = urllib.request.Request(API + path + q, headers=self.h)
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)

    def pages(self, path, params=None, limit=10):
        params = dict(params or {}, per_page=100)
        out = []
        for p in range(1, limit + 1):
            try:
                batch = self.get(path, dict(params, page=p))
            except urllib.error.HTTPError as e:
                if e.code in (404, 409):  # missing or empty repo
                    return out
                raise
            out += batch
            if len(batch) < 100:
                break
        return out

    def graphql(self, query, variables):
        body = json.dumps({"query": query, "variables": variables}).encode()
        req = urllib.request.Request(API + "/graphql", data=body, headers=dict(self.h, **{"Content-Type": "application/json"}))
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.load(r)
        if d.get("errors"):
            raise RuntimeError(d["errors"])
        return d["data"]


CAL = """query($u:String!,$from:DateTime!,$to:DateTime!){user(login:$u){contributionsCollection(from:$from,to:$to){
contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""


def collect(user=None, token=None, root=None):
    user = user or os.environ["GH_USER"]
    gh = GH(token or os.environ["GH_TOKEN"])
    root = Path(root or Path(__file__).resolve().parent.parent)
    now = dt.datetime.now(PHT)
    today = now.date()
    since = (now - dt.timedelta(days=365)).astimezone(dt.timezone.utc)

    # 1. contribution calendar, last 365 days
    frm = dt.datetime.combine(today - dt.timedelta(days=364), dt.time(0), PHT)
    to = dt.datetime.combine(today, dt.time(23, 59, 59), PHT)
    weeks = gh.graphql(CAL, {"u": user, "from": frm.isoformat(), "to": to.isoformat()})["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    cal = {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}
    days = [(today - dt.timedelta(days=364 - i), cal.get((today - dt.timedelta(days=364 - i)).isoformat(), 0)) for i in range(365)]

    # 2. repos (own, not forks, not this profile repo)
    try:
        repos = gh.pages("/user/repos", {"affiliation": "owner", "sort": "pushed"})
        if not any(r["owner"]["login"].lower() == user.lower() for r in repos):
            raise ValueError
    except Exception:
        repos = gh.pages(f"/users/{user}/repos", {"sort": "pushed"})
    repos = [r for r in repos if not r["fork"] and r["name"].lower() != user.lower() and not r.get("archived")]

    # 3. commits per repo in the last year
    hours = [0] * 24
    per_repo, log, week_count = {}, [], {}
    for r in repos:
        if dt.datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00")) < since:
            continue
        commits = gh.pages(f"/repos/{r['full_name']}/commits", {"author": user, "since": since.strftime("%Y-%m-%dT%H:%M:%SZ")}, limit=10)
        per_repo[r["name"]] = (len(commits), r["private"])
        for c in commits:
            t = dt.datetime.fromisoformat(c["commit"]["author"]["date"].replace("Z", "+00:00")).astimezone(PHT)
            hours[t.hour] += 1
            if (now - t).days < 7:
                week_count[r["name"]] = week_count.get(r["name"], 0) + 1
            if not r["private"]:
                log.append((t, r["name"], c["commit"]["message"].splitlines()[0]))

    # 4. languages (bytes, all own repos)
    lang = {}
    for r in repos:
        try:
            for k, v in gh.get(f"/repos/{r['full_name']}/languages").items():
                lang[k] = lang.get(k, 0) + v
        except urllib.error.HTTPError:
            pass
    tot = sum(lang.values()) or 1
    top = sorted(lang.items(), key=lambda kv: -kv[1])[:3]
    langs = [(SHORT.get(k, k)[:7], round(100 * v / tot)) for k, v in top]
    langs.append(("Other", max(0, 100 - sum(p for _, p in langs))))
    while len(langs) < 4:
        langs.insert(-1, ("-", 0))

    # 5. golden record: top public repos by commits this year
    pub = sorted(((n, c) for n, (c, priv) in per_repo.items() if not priv and c > 0), key=lambda x: -x[1])[:6]
    if not pub:
        pub = [("no-commits-yet", 1)]

    # 6. mission log: 5 latest public commits
    log.sort(key=lambda x: x[0], reverse=True)
    log = [(t.strftime("%m-%d"), n, m) for t, n, m in log[:5]] or [(today.strftime("%m-%d"), "-", "standing by")]

    # 7. currently building: status.yml wins, else most active public repo this week
    building = None
    st = root / "status.yml"
    if st.exists():
        kv = dict(l.split(":", 1) for l in st.read_text().splitlines() if ":" in l and not l.strip().startswith("#"))
        name, note = kv.get("name", "").strip().strip('"'), kv.get("note", "").strip().strip('"')
        if name:
            building = (name, note or "in progress")
    if not building:
        public_week = {n: c for n, c in week_count.items() if not per_repo.get(n, (0, True))[1]}
        if public_week:
            n = max(public_week, key=public_week.get)
            desc = next((r["description"] for r in repos if r["name"] == n), None)
            building = (n, (desc or "in progress")[:30])
        else:
            building = ("between missions", "recharging")

    return {"updated": now.strftime("%Y-%m-%d %H:%M PHT"), "days": days, "hours": hours, "langs": langs,
            "repos": pub, "log": log, "building": building}
