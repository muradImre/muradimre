"""Rewrite the "Recently shipped" block of README.md from my public GitHub repos.

Only public, non-fork, non-archived repos are listed, so nothing private can leak.
Run locally with:  python scripts/update_readme.py
"""

import datetime as dt
import json
import os
import pathlib
import re
import urllib.request

USER = "muradImre"
SKIP = {"muradimre"}  # this profile repo
LIMIT = 5
README = pathlib.Path(__file__).resolve().parent.parent / "README.md"


def fetch_repos():
    req = urllib.request.Request(
        f"https://api.github.com/users/{USER}/repos?type=owner&sort=pushed&per_page=50",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-readme-updater"},
    )
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def render(repos):
    lines = []
    for r in repos:
        if r["fork"] or r["archived"] or r["private"] or r["name"].lower() in SKIP:
            continue
        pushed = dt.datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00"))
        desc = (r.get("description") or "").strip().rstrip(".")
        line = f"- **[{r['name']}]({r['html_url']})**"
        if desc:
            line += f": {desc}"
        line += f" <sub>· {pushed:%b} {pushed.day}, {pushed.year}</sub>"
        lines.append(line)
        if len(lines) == LIMIT:
            break
    return "\n".join(lines)


def main():
    text = README.read_text()
    block = render(fetch_repos())
    new = re.sub(
        r"(<!-- recent:start -->\n).*?(<!-- recent:end -->)",
        lambda m: m.group(1) + block + "\n" + m.group(2),
        text,
        flags=re.S,
    )
    if new != text:
        README.write_text(new)
        print("README updated")
    else:
        print("No changes")


if __name__ == "__main__":
    main()
