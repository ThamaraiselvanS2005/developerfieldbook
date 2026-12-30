#!/usr/bin/env python3
"""Draw the Contributors picture shown at the end of README.md.

Contributors are everyone with a commit on the default branch (the
contributors API) plus every author of a merged pull request. Bots are left
out. The result is one SVG with a round avatar for each person. The workflow
puts it on the "contributors" branch, because main only accepts reviewed pull
requests.

Usage: update_contributors.py OUTPUT.svg

Environment: GITHUB_REPOSITORY (owner/name), and GITHUB_TOKEN or GH_TOKEN.
"""

import base64
import json
import os
import re
import sys
import urllib.request

API = os.environ.get("GITHUB_API_URL", "https://api.github.com")
SIZE, GAP, PER_ROW = 40, 4, 16  # avatar size and spacing in pixels
EXCLUDED = {"dependabot", "github-actions", "renovate"}
LOGIN_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")


def request(url, accept="application/vnd.github+json"):
    headers = {"Accept": accept, "User-Agent": "contributors-readme-updater"}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token and url.startswith(API):
        headers["Authorization"] = f"Bearer {token}"
        headers["X-GitHub-Api-Version"] = "2022-11-28"
    return urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30)


def get_all(path):
    """Return every item of a paginated GitHub API list."""
    items, page = [], 1
    sep = "&" if "?" in path else "?"
    while True:
        with request(f"{API}/{path}{sep}per_page=100&page={page}") as resp:
            if resp.status == 204:
                return items
            batch = json.load(resp)
        items.extend(batch)
        if len(batch) < 100:
            return items
        page += 1


def is_bot(user):
    login = user.get("login", "")
    return (
        user.get("type") != "User"
        or login.endswith("[bot]")
        or login.lower() in EXCLUDED
        or not LOGIN_RE.match(login)
    )


def collect(repo):
    people = {}

    def add(user, count):
        if not user or is_bot(user):
            return
        key = user["login"].lower()
        entry = people.setdefault(
            key, {"login": user["login"], "avatar": user.get("avatar_url"), "count": 0}
        )
        entry["count"] = max(entry["count"], count)
        entry["avatar"] = entry["avatar"] or user.get("avatar_url")

    for user in get_all(f"repos/{repo}/contributors"):
        add(user, user.get("contributions", 0))

    merged = {}
    for pr in get_all(f"repos/{repo}/pulls?state=closed"):
        user = pr.get("user")
        if pr.get("merged_at") and user and not is_bot(user):
            merged.setdefault(user["login"].lower(), [user, 0])[1] += 1
    for user, count in merged.values():
        add(user, count)

    return sorted(people.values(), key=lambda p: (-p["count"], p["login"].lower()))


def picture(person):
    url = person["avatar"]
    url += ("&" if "?" in url else "?") + f"s={SIZE * 2}"
    with request(url, accept="image/*") as resp:
        kind = resp.headers.get_content_type()
        data = resp.read()
    if kind not in ("image/png", "image/jpeg", "image/gif", "image/webp"):
        kind = "image/png"
    return f"data:{kind};base64,{base64.b64encode(data).decode('ascii')}"


def draw(people):
    step = SIZE + GAP
    width = min(len(people), PER_ROW) * step - GAP
    height = ((len(people) - 1) // PER_ROW + 1) * step - GAP
    r = SIZE / 2
    names = ", ".join(p["login"] for p in people)
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">',
        f"  <title>{len(people)} contributors: {names}</title>",
        f'  <defs><clipPath id="c"><circle cx="{r:g}" cy="{r:g}" r="{r:g}"/></clipPath></defs>',
    ]
    for n, person in enumerate(people):
        x, y = n % PER_ROW * step, n // PER_ROW * step
        lines += [
            f'  <g transform="translate({x} {y})"><title>{person["login"]}</title>',
            f'    <image width="{SIZE}" height="{SIZE}" clip-path="url(#c)" preserveAspectRatio="xMidYMid slice" href="{picture(person)}"/>',
            f'    <circle cx="{r:g}" cy="{r:g}" r="{r - 0.25:g}" fill="none" stroke="#1f2328" stroke-opacity="0.15" stroke-width="0.5"/></g>',
        ]
    return "\n".join([*lines, "</svg>", ""])


def main():
    repo = os.environ.get("GITHUB_REPOSITORY")
    if not repo or len(sys.argv) != 2:
        sys.exit("Usage: GITHUB_REPOSITORY=owner/name update_contributors.py OUTPUT.svg")
    people = collect(repo)
    if not people:
        sys.exit("The API returned no contributors.")
    with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f:
        f.write(draw(people))
    print(f"{len(people)} contributors")


if __name__ == "__main__":
    main()
