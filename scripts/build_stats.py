"""Draws a plain pixel-font GitHub stats card with a transparent background, for light and dark pages.

Usage: GITHUB_TOKEN=... python3 scripts/build_stats.py   fetch fresh numbers, then draw
       python3 scripts/build_stats.py                    redraw from assets/stats.json
Writes assets/stats-day.svg and assets/stats-night.svg. No dependencies.
"""
import json
import os
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

from pixels import BIG, SMALL, Layer

LOGIN = os.environ.get("GITHUB_REPOSITORY_OWNER", "busecoban")
ASSETS = Path(__file__).resolve().parent.parent / "assets"
W, H = 212, 62

THEMES = {
    "day": dict(text="#17324d", accent="#c8461f", label="#2b7a99", dim="#5f7a8c", line="#b9d9e3"),
    "night": dict(text="#f4f1de", accent="#ffd66b", label="#a9b4e8", dim="#7f8bc4", line="#2f3670"),
}


# --- data --------------------------------------------------------------------

def api(path, token, body=None):
    request = urllib.request.Request(
        f"https://api.github.com/{path}", data=json.dumps(body).encode() if body else None,
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "User-Agent": "profile-stats"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def graphql(query, token, **variables):
    result = api("graphql", token, {"query": query, "variables": variables})
    if result.get("errors"):
        raise RuntimeError(result["errors"])
    return result["data"]["user"]


def streaks(days, today):
    """Takes {date: count}; returns (current, longest), each as [length, first day, last day]."""
    current, longest, start = [0, None, None], [0, None, None], None
    for day in sorted(d for d in days if d <= today):
        if days[day]:
            start = start or day
            current = [(day - start).days + 1, start, day]
            if current[0] > longest[0]:
                longest = current
        elif day != today:  # an empty today does not end the streak yet
            start, current = None, [0, None, None]
    return current, longest


def fetch(token):
    user = graphql("""query($login: String!) { user(login: $login) {
        contributionsCollection { contributionYears }
        pullRequests { totalCount } issues { totalCount }
        repositories(first: 100, ownerAffiliations: OWNER, orderBy: {field: STARGAZERS, direction: DESC}) {
          nodes { stargazerCount } } } }""", token, login=LOGIN)
    days = {}
    for year in user["contributionsCollection"]["contributionYears"]:
        calendar = graphql("""query($login: String!, $from: DateTime!, $to: DateTime!) { user(login: $login) {
            contributionsCollection(from: $from, to: $to) {
              contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }""", token, login=LOGIN,
                           **{"from": f"{year}-01-01T00:00:00Z", "to": f"{year}-12-31T23:59:59Z"})
        for week in calendar["contributionsCollection"]["contributionCalendar"]["weeks"]:
            for day in week["contributionDays"]:
                days[date.fromisoformat(day["date"])] = day["contributionCount"]
    current, longest = streaks(days, datetime.now(timezone.utc).date())
    return {
        "contributions": sum(days.values()),
        "since": str(min((d for d, n in days.items() if n), default="")),
        "current": [current[0], str(current[1] or ""), str(current[2] or "")],
        "longest": [longest[0], str(longest[1] or ""), str(longest[2] or "")],
        "stars": sum(repo["stargazerCount"] for repo in user["repositories"]["nodes"]),
        "commits": api(f"search/commits?q=author:{LOGIN}&per_page=1", token)["total_count"],
        "pull_requests": user["pullRequests"]["totalCount"],
        "issues": user["issues"]["totalCount"],
    }


# --- drawing -----------------------------------------------------------------

def span(first, last):
    if not first:
        return "BACK SOON"
    first, last = date.fromisoformat(first), date.fromisoformat(last)
    end = f"{last:%b} {last.day}" if first != last else ""
    return " - ".join(filter(None, [f"{first:%b} {first.day}", end])).upper()


def draw(name, s):
    t = THEMES[name]
    g = Layer()
    since = f"SINCE {date.fromisoformat(s['since']):%b %Y}".upper() if s["since"] else ""
    big = [(36, f"{s['contributions']:,}", "CONTRIBUTIONS", since),
           (106, str(s["current"][0]), "CURRENT STREAK", span(*s["current"][1:])),
           (176, str(s["longest"][0]), "LONGEST STREAK", span(*s["longest"][1:]))]
    for cx, number, label, note in big:
        g.centered(cx, 1, number, t["accent"] if cx == 106 else t["text"], BIG, 2)
        g.centered(cx, 19, label, t["label"], SMALL)
        g.centered(cx, 26, note, t["dim"], SMALL)
    for x in range(4, W - 4, 4):  # a dotted wave as divider
        g.rect(x, 38 - (x // 4 % 4 in (1, 2)), 2, 1, t["line"])
    small = [(32, s["commits"], "COMMITS"), (84, s["pull_requests"], "PULL REQUESTS"), (137, s["issues"], "ISSUES"),
             (184, s["stars"], "STARS")]
    for cx, number, label in small:
        g.centered(cx, 45, f"{number:,}", t["text"], BIG)
        g.centered(cx, 55, label, t["label"], SMALL)
    title = (f"{s['contributions']:,} contributions, current streak {s['current'][0]} days, longest streak {s['longest'][0]} days, "
             f"{s['commits']:,} commits, {s['pull_requests']} pull requests, {s['issues']} issues, {s['stars']} stars")
    (ASSETS / f"stats-{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W * 3}" height="{H * 3}" '
        f'shape-rendering="crispEdges" role="img"><title>{title}</title>{g.svg()}</svg>\n')


if __name__ == "__main__":
    cache = ASSETS / "stats.json"
    if os.environ.get("GITHUB_TOKEN"):
        cache.write_text(json.dumps(fetch(os.environ["GITHUB_TOKEN"]), indent=2) + "\n")
    stats = json.loads(cache.read_text())
    for theme in THEMES:
        draw(theme, stats)
