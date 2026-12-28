# Scripts

Two small tools keep the profile pages current. Both need only the Python
standard library and run from the repository root.

## sync_versions.py

```bash
python3 scripts/sync_versions.py
```

- Works on `PROJECTS.md`.
- Sets the version tag at the end of each project line to that project's
  latest GitHub release. Projects owned by someone else are skipped.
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
can take two. `PROJECTS.md` lists every project, so a run without a token can
hit that limit. Set `GITHUB_TOKEN` before a run by hand to raise that limit:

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

- Builds the tech stack wall in `assets/stack/wall.svg` and the header icons
  in `assets/icons/`.
- `COLUMNS` at the top of the script sets the wall: columns of four related
  tiles, side by side, with no labels. A skill does not need a featured
  project to be on the wall.
- A name in `COLUMNS` is a [skillicons.dev](https://skillicons.dev) id, or a key
  of `CUSTOM` further down. For an icon skillicons does not have, add it to
  `CUSTOM` first: `glyph_tile` draws one from its Simple Icons name. A name in
  neither place stops the build with an error.
- `HEADER` lists the single icons the script builds: the header icons, and the
  Cydia and SideStore icons, which no page shows now. The Gmail and
  LinkedIn icons are not in it, because the README loads them from
  skillicons.dev.
- `TECH` lists the small icons on the project lines of `PROJECTS.md`, one file
  each in `assets/tech/`. The names work as in `COLUMNS`. Tech with no logo
  stays a text tag on the line.
- Also builds the Engines & Tools rows of the Paper Trail Development README
  in `assets/papertrail/`, from `STUDIO_ROWS`. That README links to them here,
  so a rebuild updates it too.
- Most icons come from skillicons.dev or Simple Icons. Official logos that
  neither has are kept in `assets/icons/src/`, with the source of each one in
  a comment next to the function that draws it.

Run it after changing `COLUMNS` or a logo, then commit the files it writes and
update the alt text of the wall image in `INFO.md`, which lists every tile by
name.
