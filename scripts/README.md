# Scripts

Two small tools keep the profile pages current. Both need only the Python
standard library and run from the repository root.

## sync_versions.py

```bash
python3 scripts/sync_versions.py
```

- Works on `PROJECTS.md`.
- Sets the version tag at the end of each project line, or of the heading of
  each project card, to that project's latest GitHub release.
- Reads the owner of each project from its link, so projects can be on
  different accounts or organizations.
- Writes `vX.Y` when the patch is 0, and the full tag otherwise. A tag that
  is already shown in full stays in full.
- Uses a pre-release, such as `v0.4-alpha`, only while a project has no full
  release.
- Shows a book released by edition, such as `edition-2`, as `Edition 2`.
- Sets the act and chapter counts of the Soultale line from the OPDS catalog
  of readsoultale.com.
- The book lines now live in the Paper Trail Development README, so the
  edition and Soultale steps change nothing here until a book line comes back.

Without a token, GitHub allows 60 API requests an hour, and each project line
can take two. Several runs close together without a token can hit that limit.
Set `GITHUB_TOKEN` before a run by hand to raise that limit:

```bash
GITHUB_TOKEN=$(gh auth token) python3 scripts/sync_versions.py
```

`.github/workflows/sync-versions.yml` runs it once a day and commits any
change under the profile owner's name, with the list of changes in the commit
body. Run it by hand from **Actions > Sync versions > Run workflow**.

## build_stack.py

```bash
python3 scripts/build_stack.py
```

- Builds the small tech icons in `assets/tech/` and the header icons in
  `assets/icons/`.
- `TECH` lists the icons on the lines of `PROJECTS.md`, `CONTRIBUTIONS.md`, and
  `INFO.md`. Tech with no logo stays a text tag on the line.
- `ISSUERS` lists the issuer icons on the lines of `CERTIFICATIONS.md`. They go
  in `assets/tech/` too.
- A name in `TECH` is a [skillicons.dev](https://skillicons.dev) id, or a key
  of `CUSTOM` further down. For an icon skillicons does not have, add it to
  `CUSTOM` first: `glyph_tile` draws one from its Simple Icons name. A name in
  neither place stops the build with an error.
- `HEADER` lists the single icons the script builds: the header icons, and the
  Cydia and SideStore icons, which no page shows now. The Gmail and
  LinkedIn icons are not in it, because the README loads them from
  skillicons.dev.
- Also builds the images of the Paper Trail Development pages in
  `assets/papertrail/`: the small icons on its project lines, from `STUDIO`,
  and the Engines & Tools rows of its info page, from `STUDIO_ROWS`. Those
  pages link to them here, so a rebuild updates them too.
- Most icons come from skillicons.dev or Simple Icons. Official logos that
  neither has are kept in `assets/icons/src/`, with the source of each one in
  a comment next to the function that draws it.

Run it after changing `TECH`, `ISSUERS`, `STUDIO`, `STUDIO_ROWS`, or a logo, then commit the files it writes.
