"""Rebuild the project tables in profile/README.md from maurice-frank.com's Selected Software section."""

import html
import re
import sys
import urllib.request
from pathlib import Path

SITE = "https://maurice-frank.com"
RAW = "https://raw.githubusercontent.com/morris-frank/maurice-frank.com/main/"
README = Path(__file__).parent / "profile" / "README.md"
START, END = "<!-- projects:start -->", "<!-- projects:end -->"

page = urllib.request.urlopen(RAW + "index.html").read().decode()
section = re.search(r'<section id="software".*?</section>', page, re.S).group(0)

token = re.compile(
    r'software-group-label">(?P<group>[^<]+)</h3>'
    r'|class="software-icon[^"]*"\s+src="(?P<icon>[^"]+)"'
    r'|<a href="(?P<href>[^"]+)"[^>]*class="software-name">(?P<name>[^<]+)</a>'
    r'|class="software-summary">(?P<summary>.*?)</span>',
    re.S,
)

out, item = [], {}
for m in token.finditer(section):
    if m["group"]:
        if out:
            out.append("</table>\n")
        out += [f"**{m['group'].strip().lower()}**\n", "<table>"]
    elif m["icon"]:
        item = {"icon": m["icon"] if "://" in m["icon"] else RAW + m["icon"].lstrip("/")}
    elif m["name"]:
        href = m["href"]
        item |= {"href": href if "://" in href else SITE + "/" + href.lstrip("/"), "name": m["name"]}
    else:
        summary = html.unescape(re.sub(r"<[^>]+>", "", m["summary"])).strip().rstrip(".")
        out += [
            "<tr>",
            f'<td><img src="{item["icon"]}" width="40" alt=""></td>',
            f'<td><a href="{item["href"]}"><b>{item["name"]}</b></a></td>',
            f"<td>{summary}</td>",
            "</tr>",
        ]
if not out:
    sys.exit("no projects found on the site; markup changed?")
out.append("</table>")

text = README.read_text()
head, rest = text.split(START)
tail = rest.split(END)[1]
README.write_text(f"{head}{START}\n\n" + "\n".join(out) + f"\n\n{END}{tail}")
