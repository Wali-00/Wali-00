"""Refresh the "Latest work" list in README.md with the most recently pushed repositories."""
import html
import json
import os
import re
import urllib.request
from datetime import datetime

OWNER = os.environ["GITHUB_REPOSITORY_OWNER"]
COUNT = 5
START, END = "<!-- LATEST-WORK:START -->", "<!-- LATEST-WORK:END -->"

request = urllib.request.Request(
    f"https://api.github.com/users/{OWNER}/repos?sort=pushed&per_page=100",
    headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
    },
)
with urllib.request.urlopen(request, timeout=30) as response:
    repos = json.load(response)

# Leave out forks and the profile repository itself.
repos = [r for r in repos if not r["fork"] and r["name"].lower() != OWNER.lower()]


def cell(text):
    return html.escape(" ".join((text or "").split())).replace("|", "&#124;") or "–"


rows = ["| Repository | Language | Last push |", "| :--- | :--- | :--- |"]
for r in repos[:COUNT]:
    day = datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00"))
    rows.append(f"| [{cell(r['name'])}]({r['html_url']}) | {cell(r['language'])} | {day.day} {day:%b %Y} |")

with open("README.md", encoding="utf-8") as f:
    readme = f.read()
if START not in readme or END not in readme:
    raise SystemExit("The LATEST-WORK markers are missing from README.md")
block = f"{START}\n\n" + "\n".join(rows) + f"\n\n{END}"
readme = re.sub(re.escape(START) + ".*?" + re.escape(END), lambda _: block, readme, flags=re.S)
with open("README.md", "w", encoding="utf-8") as f:
    f.write(readme)
