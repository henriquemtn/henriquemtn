"""Draws the Activity cards from the GitHub API. Runs daily in GitHub Actions.

Usage: GITHUB_TOKEN=... python scripts/activity.py <login>
       python scripts/activity.py --placeholder
"""
import json
import os
import sys
import urllib.request
from collections import defaultdict
from datetime import date

from theme import THEMES, frame, save, text

QUERY = """query($login:String!){user(login:$login){
  contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel weekday}}}}
  repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,orderBy:{field:PUSHED_AT,direction:DESC}){totalCount
    nodes{isFork languages(first:20){edges{size node{name}}}}}}}"""
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
HUES = ["blue", "green", "gold", "red", "violet"]


def fetch(login):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if body.get("errors") or not body["data"]["user"]:
        sys.exit(f"GitHub API error: {body.get('errors') or 'user not found'}")
    return body["data"]["user"]


def streaks(counts):
    best = run = 0
    for c in counts:
        run = run + 1 if c else 0
        best = max(best, run)
    # today may still be empty without breaking the current streak
    tail = counts[:-1] if counts and not counts[-1] else counts
    current = 0
    for c in reversed(tail):
        if not c:
            break
        current += 1
    return best, current


def languages(repos):
    """Average share per repository, so one big repo doesn't hide the others."""
    share, n = defaultdict(float), 0
    for repo in repos:
        edges = repo["languages"]["edges"]
        total = sum(e["size"] for e in edges)
        if repo["isFork"] or not total:
            continue
        n += 1
        for e in edges:
            share[e["node"]["name"]] += e["size"] / total
    return sorted(((k, 100 * v / n) for k, v in share.items()), key=lambda x: -x[1])[:5]


def days(n):
    return f"{n} day" if n == 1 else f"{n} days"


def draw(user):
    if user:
        cal = user["contributionsCollection"]["contributionCalendar"]
        weeks = cal["weeks"]
        counts = [d["contributionCount"] for w in weeks for d in w["contributionDays"]]
        best, current = streaks(counts)
        head = f"{cal['totalContributions']:,} contributions in the last 12 months"
        rows = [("Contributions, last 12 months", f"{cal['totalContributions']:,}"), ("Active days", f"{sum(map(bool, counts))}"),
                ("Longest streak", days(best)), ("Current streak", days(current)),
                ("Public repositories", f"{user['repositories']['totalCount']}")]
        langs = languages(user["repositories"]["nodes"])
    else:
        weeks = [{"contributionDays": [{"date": None, "weekday": d, "contributionLevel": "NONE"} for d in range(7)]} for _ in range(53)]
        head = "Contributions show up after the first workflow run"
        rows = [(k, "–") for k in ("Contributions, last 12 months", "Active days", "Longest streak", "Current streak", "Public repositories")]
        langs = []
    for mode, t in THEMES.items():
        o, last, last_x = [frame(828, 208, t), text(24, 36, head, 16, t["text"], 600)], None, -99
        for i, week in enumerate(weeks):
            x = 24 + i * 14.75
            first = week["contributionDays"][0]["date"]
            if first:
                d = date.fromisoformat(first)
                if d.month != last:
                    if x - last_x > 36 and x < 780:
                        o.append(text(round(x, 2), 68, d.strftime("%b"), 13, t["muted"]))
                        last_x = x
                    last = d.month
            for day in week["contributionDays"]:
                o.append(f'<rect x="{x:.2f}" y="{80+day["weekday"]*15}" width="12" height="12" rx="3" fill="{t["heat"][LEVELS.index(day["contributionLevel"])]}"/>')
        save("stats-heatmap", mode, 828, 214, head, "".join(o))
        o = [frame(412, 232, t), text(24, 40, "Totals", 16, t["text"], 600)]
        for i, (k, v) in enumerate(rows):
            o.append(text(24, 76 + i * 32, k, 15, t["muted"]) + text(388, 76 + i * 32, v, 15, t["text"], 600, "end"))
        save("stats-totals", mode, 412, 238, "Totals. " + ". ".join(f"{k}: {v}" for k, v in rows), "".join(o))
        o = [frame(412, 232, t), text(24, 40, "Languages", 16, t["text"], 600), text(388, 40, "average per repo", 14, t["muted"], 400, "end")]
        for i in range(5):
            y = 76 + i * 32
            name, pct = langs[i] if i < len(langs) else ("", 0)
            if not name and user:
                continue
            o.append(text(24, y, name or "–", 15, t["muted"]) + f'<rect x="150" y="{y-8}" width="172" height="6" rx="3" fill="{t["track"]}"/>')
            if pct:
                o.append(f'<rect x="150" y="{y-8}" width="{max(6, 1.72*pct):.1f}" height="6" rx="3" fill="{t[HUES[i]][0]}"/>' + text(388, y, f"{pct:.1f}%", 15, t["text"], 600, "end"))
        save("stats-languages", mode, 412, 238, "Languages. " + ", ".join(f"{k} {v:.1f}%" for k, v in langs), "".join(o))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    draw(None if sys.argv[1] == "--placeholder" else fetch(sys.argv[1]))
