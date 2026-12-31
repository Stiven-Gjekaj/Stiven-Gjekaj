"""Sync the version tags in PROJECTS.md with each project's latest GitHub release.

The owner of each repository comes from the link of its line, so projects can
be on different accounts or organizations.

A project line ends with its version, such as `v1.2`. The tag is vX.Y when the
patch is 0, and the full tag otherwise. A tag that is already shown in full,
such as `v1.1.0`, stays in full. A pre-release keeps its label, such as
`v0.4-alpha`, and is used only while the project has no full release.
A book released by edition, such as `edition-2`, is shown as `Edition 2`.
Projects with no release are left alone.

It also keeps the act and chapter counts of the Soultale line in step with
the OPDS catalog of readsoultale.com. The book lines, Soultale and the
edition tags, moved to the Paper Trail Development README, so on this page
both steps find nothing to change and are kept for a book line added back.

Usage, from the repository root:

    python3 scripts/sync_versions.py

Set GITHUB_TOKEN to raise the API rate limit. Only the Python standard
library is needed. It prints each change and writes PROJECTS.md in place.
"""
import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = [ROOT / "PROJECTS.md"]

# The link of a line gives the repository with its owner, so a project can be on
# any account or organization. A line is a list entry, `- **[Name](link)** ...`, or
# the heading of a card, `### [Name](link)`.
LINE = re.compile(r"^(?:- \*\*.*?|### )\[(?P<name>[^\]]+)\]\(https://github\.com/(?P<repo>[^)/]+/[^)/]+)\)(?:\*\*.*|(?: `[^`]+`)?)$")
TAG = re.compile(r" `(v\d+(?:\.\d+)*(?:-[0-9A-Za-z.]+)?)`$")
VERSION = re.compile(r"^v?(\d+(?:\.\d+)*)(-[0-9A-Za-z.]+)?$")
EDITION_RELEASE = re.compile(r"^edition-(\d+)$")
EDITION_TAG = re.compile(r" `(Edition \d+)`$")


def api(path):
    """The parsed JSON of a GitHub API path, or None on a 404."""
    req = urllib.request.Request(f"https://api.github.com/repos/{path}",
                                 headers={"Accept": "application/vnd.github+json", "User-Agent": "sync_versions"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if attempt == 3:
                raise
        except OSError:
            if attempt == 3:
                raise
        time.sleep(2 * (attempt + 1))


def latest(repo):
    """The tag of the latest full release of `owner/name`, else of its newest pre-release, or None."""
    release = api(f"{repo}/releases/latest")
    if release:
        return release["tag_name"]
    # A token that can push to the repository also sees its draft releases, so
    # skip those: a draft is not out yet.
    newest = [r for r in api(f"{repo}/releases?per_page=10") or [] if not r.get("draft")]
    return newest[0]["tag_name"] if newest else None


def key(tag):
    """What a tag means, so `v1.2` and `v1.2.0` compare equal but `v1.2-alpha` does not."""
    m = VERSION.match(tag)
    parts = [int(p) for p in m.group(1).split(".")]
    while len(parts) > 2 and parts[-1] == 0:
        parts.pop()
    return parts, m.group(2) or ""


def shown(release, current):
    """How the release tag is written, given the tag shown now (or None)."""
    m = VERSION.match(release)
    parts = m.group(1).split(".")
    full = current is not None and VERSION.match(current).group(1).count(".") >= 2
    if not full and len(parts) > 2 and all(p == "0" for p in parts[2:]):
        parts = parts[:2]
    return "v" + ".".join(parts) + (m.group(2) or "")


SOULTALE_OPDS = "https://readsoultale.com/opds/catalog.xml"
SOULTALE = re.compile(r"(\[Soultale\]\(https://readsoultale\.com\)\*\* · .*? in )(\w+) acts across (\d+) chapters")


def soultale(lines):
    """Set the Soultale line's acts and chapters from the site. True if it changed."""
    if not any(SOULTALE.search(line) for line in lines):
        # No Soultale line, so there is nothing to set and no need to read the site.
        return False
    try:
        req = urllib.request.Request(SOULTALE_OPDS, headers={"User-Agent": "sync_versions"})
        with urllib.request.urlopen(req, timeout=30) as r:
            feed = r.read().decode()
    except OSError as e:
        print(f"Soultale: could not read the catalog ({e}), left as it is.")
        return False
    acts = re.search(r"<subtitle>[^<]*? in (\w+) acts", feed)
    counts = re.findall(r"<summary>Act \d+ of Soultale, (\d+) chapters?\.</summary>", feed)
    if not acts or not counts:
        print("Soultale: the catalog has a new shape, left as it is.")
        return False
    acts, chapters = acts.group(1), str(sum(int(c) for c in counts))
    for i, line in enumerate(lines):
        m = SOULTALE.search(line)
        if m and (m.group(2), m.group(3)) != (acts, chapters):
            lines[i] = line[:m.start()] + f"{m.group(1)}{acts} acts across {chapters} chapters" + line[m.end():]
            print(f"Soultale: {m.group(2)} acts, {m.group(3)} chapters -> {acts} acts, {chapters} chapters")
            return True
    return False


def sync(path):
    """Update the version tags of one file. True if it changed."""
    lines = path.read_text(encoding="utf-8").split("\n")
    changed = soultale(lines)
    for i, line in enumerate(lines):
        m = LINE.match(line)
        if not m:
            continue
        release = latest(m["repo"])
        edition = EDITION_RELEASE.match(release or "")
        if edition:
            # A book released by edition, such as `edition-2`, is shown as `Edition 2`.
            t = EDITION_TAG.search(line)
            new = f"Edition {edition.group(1)}"
            if not t or t.group(1) != new:
                lines[i] = (line[:t.start()] if t else line) + f" `{new}`"
                print(f"{path.name}: {m['name']}: {t.group(1) if t else 'no tag'} -> {new}")
                changed = True
            continue
        if not release or not VERSION.match(release):
            continue
        t = TAG.search(line)
        current = t.group(1) if t else None
        if current and key(current) == key(release):
            continue
        new = shown(release, current)
        lines[i] = (line[:t.start()] if t else line) + f" `{new}`"
        print(f"{path.name}: {m['name']}: {current or 'no tag'} -> {new}")
        changed = True
    if changed:
        path.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    return changed


def main():
    if not any([sync(path) for path in FILES]):
        print("All versions are up to date.")


if __name__ == "__main__":
    main()
