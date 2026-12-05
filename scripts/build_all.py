"""Regenerates every SVG in assets/. The scheduled Action will swap sample_data() for real GitHub data."""
import sys, time, shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import header as H, telemetry as TM, contact as C, profile as P

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "assets"


def main(data=None):
    data = data or TM.sample_data()
    s = TM.stats(data)
    out = {
        "header-animated.svg": H.header(), "header-mobile.svg": H.header_mobile(), "banner-static.svg": H.banner_static(),
        "ui/btn-email.svg": H.button("email", 0), "ui/btn-linkedin.svg": H.button("linkedin", .6), "ui/btn-github.svg": H.button("github", 1.2),
        "ui/loadout.svg": H.loadout(), "ui/loadout-mobile.svg": H.loadout(True),
        "about.svg": P.personnel(), "about-mobile.svg": P.personnel(True),
        **{f"missions/{k}": v for k, v in P.missions().items()},
        "contact.svg": C.contact(), "contact-mobile.svg": C.contact(True),
        "telemetry/galaxy.svg": TM.galaxy(data, s), "telemetry/galaxy-mobile.svg": TM.galaxy(data, s, True),
        "telemetry/dashboard.svg": TM.dashboard(data, s), "telemetry/dashboard-mobile.svg": TM.dashboard(data, s, True),
        "telemetry/orbit-clock.svg": TM.orbit_clock(data), "telemetry/golden-record.svg": TM.golden_record(data),
        "telemetry/mission-log.svg": TM.mission_log(data), "telemetry/transmission.svg": TM.transmission(data, s),
    }
    if A.exists():
        shutil.rmtree(A)
    sizes = {}
    for rel, svg in out.items():
        p = A / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(svg)
        sizes[rel] = p.stat().st_size
    return sizes


if __name__ == "__main__":
    t = time.time()
    data = None
    if "--live" in sys.argv:
        import fetch
        data = fetch.collect()  # raises on API failure, so sample data never overwrites real data
        print(f"live data: {sum(c for _, c in data['days'])} contributions, {len(data['repos'])} repos")
    sz = main(data)
    for k, v in sz.items():
        print(f"{v / 1024:6.1f} KB  {k}")
    print(f"total {sum(sz.values()) / 1024:.0f} KB in {time.time() - t:.1f}s")
