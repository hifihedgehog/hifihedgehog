"""Draws assets/numbers*.svg and assets/releases*.svg from data/releases.json,
and writes what they show into the alt texts of README.md.

    python tools/draw.py            draw from the data on disk
    python tools/draw.py --fetch    read the releases from GitHub first

Every picture has a wide form for a desktop column and a tall one for a phone.
The colors and the type are the ones padforge.org uses.
"""
import collections
import datetime as dt
import json
import os
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "releases.json"
README = ROOT / "README.md"
ADOPTERS = "https://raw.githubusercontent.com/hifihedgehog/hidmaestro.org/HEAD/_adopters.json"
REPOS = {"PadForge": "PadForge", "HIDMaestro": "HIDMaestro", "PadForge Embedded": "PadForge-Embedded"}

GROUND, TEXT_1, TEXT_2, TEXT_3 = "#0a0e15", "#eef2f7", "#a9b4c4", "#8693a6"
STEEL, EMBER = "#62728a", "#ff6b2c"
DISPLAY = "'Segoe UI Variable Display','Segoe UI',system-ui,-apple-system,'Helvetica Neue',Roboto,sans-serif"
TEXT = "'Segoe UI Variable Text','Segoe UI',system-ui,-apple-system,'Helvetica Neue',Roboto,sans-serif"


def fetch():
    """Read every full release and its downloads. A pre-release or a release candidate is no dot."""
    old = json.loads(DATA.read_text(encoding="utf-8"))
    head = {"Accept": "application/vnd.github+json", "User-Agent": "profile-page"}
    if os.environ.get("GITHUB_TOKEN"):
        head["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    downloads, releases = 0, {}
    for name, repo in REPOS.items():
        rows, page = [], 1
        while True:
            url = f"https://api.github.com/repos/hifihedgehog/{repo}/releases?per_page=100&page={page}"
            with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=30) as answer:
                batch = json.load(answer)
            for r in batch:
                downloads += sum(a["download_count"] for a in r["assets"])
                version = r["tag_name"].lstrip("v")
                if not r["draft"] and not r["prerelease"] and version.replace(".", "").isdigit():
                    rows.append([version, r["published_at"][:10]])
            if len(batch) < 100:
                break
            page += 1
        releases[name] = sorted(rows, key=lambda x: (x[1], [int(n) for n in x[0].split(".")]))
        if len(releases[name]) < len(old["releases"].get(name, [])):
            sys.exit(f"{name}: fewer releases than last time, so nothing was changed")
    with urllib.request.urlopen(ADOPTERS, timeout=30) as answer:
        adopters = len(json.load(answer)["projects"])
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    old.update(as_of=today, downloads=downloads, adopters=adopters, releases=releases)
    DATA.write_text(json.dumps(old, indent=0), encoding="utf-8")


def text(x, y, s, size, color, weight=400, anchor="start", family=TEXT, track=0):
    spacing = f' letter-spacing="{track}"' if track else ""
    return (f'<text x="{x:g}" y="{y:g}" font-family="{family}" font-size="{size:g}" font-weight="{weight}" '
            f'fill="{color}" text-anchor="{anchor}"{spacing}>{s}</text>')


def svg(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" width="{w:g}" height="{h:g}" role="img" '
            f'aria-label="{title}"><title>{title}</title><rect width="{w:g}" height="{h:g}" rx="28" fill="{GROUND}"/>'
            + "".join(body) + "</svg>\n")


def numbers(data, phone):
    total = sum(len(v) for v in data["releases"].values())
    newest = max(day for rows in data["releases"].values() for _, day in rows)
    cells = [(f"{data['downloads'] // 1000},000+", "downloads"), (f"{total}", "releases in 2026" if newest < "2027" else "releases since 2026"),
             (f"{data['adopters']}", "projects on HIDMaestro"), ("1", "maintainer")]
    title = ", ".join(f"{a} {b}" for a, b in cells)
    w, h, size = (400, 254, 46) if phone else (846, 180, 56)
    at = [(28, 82), (232, 82), (28, 190), (232, 190)] if phone else [(44, 95), (318, 95), (500, 95), (724, 95)]
    body = []
    for (x, y), (big, label) in zip(at, cells):
        body.append(text(x - size * .05, y, big, size, TEXT_1, 600, "start", DISPLAY, round(-.036 * size, 2)))
        body.append(text(x, y + (28 if phone else 35), label, 16, TEXT_2))
    return svg(w, h, title, body), title


def timeline(data, phone):
    zero = dt.date(2026, 2, 23)
    days = lambda s: (dt.date.fromisoformat(s) - zero).days
    span = 7 if phone else 3.5                                   # days in one column
    last = max(days(v[-1][1]) for v in data["releases"].values())
    cols = max(int(last // span) + 1, 44 if phone else 88)
    w, pad = (400, 24) if phone else (846, 44)
    pitch = (w - 2 * pad) / cols
    r = pitch * .41
    up = sorted(data["releases"]["PadForge"] + data["releases"]["PadForge Embedded"], key=lambda x: x[1])
    down = data["releases"]["HIDMaestro"]
    n_up, n_down, newest = len(data["releases"]["PadForge"]), len(down), up[-1][1]
    small, size, name = (14, 14, 18) if phone else (15, 15, 20)

    def stack(rows):
        bins = collections.defaultdict(list)
        for version, day in rows:
            bins[int(days(day) // span)].append((version, day))
        return bins

    def firsts(rows):                                            # the first release under each whole number
        seen = {}
        for version, day in rows:
            seen.setdefault(version.split(".")[0], (version, day))
        return seen

    above, below, first_up, first_down = stack(up), stack(down), firsts(up), firsts(down)
    height = lambda bins, c, reach: max(len(bins.get(k, ())) for k in range(c - reach, c + reach + 1))
    base = 88 + max(map(len, above.values())) * pitch            # the foot of the upper row
    foot = base + 34                                             # the head of the lower one
    h = foot + max(map(len, below.values())) * pitch + 42
    x = lambda c: pad + pitch * (c + .5)
    body = []
    for bins, heads, y in ((above, first_up, lambda k: base - pitch * (k + .5)), (below, first_down, lambda k: foot + pitch * (k + .5))):
        for c, rows in bins.items():
            for k, row in enumerate(rows):
                live = bins is above and row[1] == newest
                color = EMBER if live else TEXT_1 if row in heads.values() else STEEL
                body.append(f'<circle cx="{x(c):.2f}" cy="{y(k):.2f}" r="{r:.2f}" fill="{color}"/>')

    month = dt.date(2026, 3, 1)                                  # the months, between the two rows
    while days(month.isoformat()) <= cols * span - 12:
        if not phone or month.month % 2:
            body.append(text(pad + pitch * days(month.isoformat()) / span, base + 21.5, month.strftime("%b"), 13, TEXT_3))
        month = (month.replace(day=28) + dt.timedelta(days=4)).replace(day=1)

    mark = (lambda head: head) if phone else (lambda head: f"{head}.0")
    for head, (version, day) in first_up.items():                # the versions that began something
        c = int(days(day) // span)
        y = base - pitch * height(above, c, 1) - 9
        if c > cols - 4:
            body.append(text(x(c) + r, y, mark(head), size, TEXT_1, 600, "end", DISPLAY))
        else:
            body.append(text(x(c) if c else x(c) - r, y, mark(head), size, TEXT_1, 600, "middle" if c else "start", DISPLAY))
    for i, (head, (version, day)) in enumerate(first_down.items()):
        c = int(days(day) // span)
        if i:
            body.append(text(x(c), foot + pitch * height(below, c, 1) + size + 3, mark(head), size, TEXT_1, 600, "middle", DISPLAY))
        else:
            body.append(text(x(c) - r - 7, foot + pitch / 2 + size * .36, mark(head), size, TEXT_1, 600, "end", DISPLAY))

    def named(px, py, who, count, anchor="start"):
        return (f'<text x="{px:g}" y="{py:g}" text-anchor="{anchor}"><tspan font-family="{DISPLAY}" font-size="{name}" font-weight="600" '
                f'letter-spacing="-.3" fill="{TEXT_1}">{who}</tspan><tspan dx="9" font-family="{TEXT}" font-size="{small}" '
                f'fill="{TEXT_3}">{count} releases</tspan></text>')

    weeks = collections.Counter(days(d) // 7 for _, d in down)   # the one week worth a word
    week, count = weeks.most_common(1)[0]
    a = zero + dt.timedelta(days=7 * week)
    b = a + dt.timedelta(days=6)
    deep = foot + pitch * max(len(rows) for c, rows in below.items() if week * 7 <= c * span < (week + 1) * 7)
    right = pad + pitch * (week + 1) * 7 / span + (12 if phone else 10)
    body.append(text(right, deep - 20, f"{count} releases in one week", small, TEXT_2))
    body.append(text(right, deep, f"{a:%B} {a.day} to {b.day}", small, TEXT_3))
    body.append(named(pad, 48, "PadForge", n_up))
    if phone:
        body.append(named(w - pad, foot + 128, "HIDMaestro", n_down, "end"))
        body.append(text(w - pad, foot + 172, "Every dot is a release.", 24, TEXT_1, 600, "end", DISPLAY, -.8))
    else:
        body.append(text(pad, deep - 23, "HIDMaestro", name, TEXT_1, 600, "start", DISPLAY, -.3))
        body.append(text(pad, deep, f"{n_down} releases", small, TEXT_3))
        body.append(text(w - pad, deep, "Every dot is a release.", 40, TEXT_1, 600, "end", DISPLAY, -1.4))
    newest_version = up[-1][0].removesuffix(".0")
    title = (f"Every dot is a release, from February 2026 on. PadForge stands above the line with {n_up} releases, "
             f"from 1.0 on February 23 to {newest_version} on {dt.date.fromisoformat(newest):%B} {dt.date.fromisoformat(newest).day}. "
             f"HIDMaestro hangs below it with {n_down}, {count} of them in one week of {a:%B}.")
    return svg(w, round(h, 1), title, body), title


def main():
    if "--fetch" in sys.argv:
        fetch()
    data = json.loads(DATA.read_text(encoding="utf-8"))
    page = README.read_text(encoding="utf-8")
    for name, draw in (("numbers", numbers), ("releases", timeline)):
        for phone in (False, True):
            path = ROOT / "assets" / f"{name}{'-phone' if phone else ''}.svg"
            picture, title = draw(data, phone)
            path.write_text(picture, encoding="utf-8", newline="\n")
            print(path.name, path.stat().st_size, "bytes")
        page, n = re.subn(rf'(<img src="assets/{name}\.svg"[^>]*? alt=")[^"]*(")', lambda m: m[1] + title + m[2], page)
        if n != 1:
            sys.exit(f"README.md shows {name}.svg {n} times, not once")
    README.write_text(page, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
