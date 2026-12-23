# Publishing a skill in this catalog

This is the contract for a skill owner who wants their skill listed in the
ZhEaIsNsAaBn catalog. You publish from your own repository; this repository
only records the entry, pinned to an exact commit.

## 1. Bundle layout in your own repository

Your skill lives in its own public repository with this layout:

```text
skills/<name>/SKILL.md          # the skill itself
.claude-plugin/plugin.json      # plugin manifest
README.md                       # what it does, how to install it
LICENSE                         # your license
```

- `SKILL.md` frontmatter carries `name` and `description`. The `name`
  matches the folder name under `skills/`. If you declare `allowed-tools`,
  write it as a string, not a YAML list — validators reject the list form.
- `plugin.json` carries `name`, `version`, `description`, `author`,
  `homepage`, `repository`, and `license`. The `version` here is the
  version the catalog will list.
- The README is visitor-facing: what the skill does, how to install it,
  and what it needs. No internal references, no secrets, no employer
  details in anything public.

## 2. Gates in your repository

Before a version is listed, your repository runs, on every pull request:

- your unit tests,
- SlopThreshold (`zh check`), pinned to a published release,
- SkillSpector, because your repository contains a skill.

A version that has not passed its own gates does not get a catalog entry.

## 3. Release from Prod

Release from your `Prod` branch with a version bump in `plugin.json`.
Never publish a catalog entry pointing at `Dev` or `UAT` — those branches
move, and the catalog must pin something stable. Note the full 40-character
commit SHA of the `Prod` head you are releasing.

## 4. Open a pull request to this repository

Add or update exactly your entry in **both** catalog files, in one pull
request into `Dev`:

In `.claude-plugin/marketplace.json`, under `plugins`:

```json
{
  "name": "your-skill",
  "description": "One line: what it does and when to use it.",
  "version": "1.0.0",
  "source": {
    "source": "github",
    "repo": "ZHEAISNSAABN/YourSkillRepo",
    "ref": "Prod",
    "sha": "<full 40-character Prod commit SHA>"
  }
}
```

In `registry.json`, under `skills`:

```json
{
  "name": "your-skill",
  "version": "1.0.0",
  "description": "One line: what it does and when to use it.",
  "repository": "ZHEAISNSAABN/YourSkillRepo",
  "ref": "Prod",
  "commit": "<full 40-character Prod commit SHA>",
  "path": "skills/your-skill",
  "license": "MIT",
  "homepage": "https://github.com/ZHEAISNSAABN/YourSkillRepo"
}
```

The two entries must agree on name, version, and commit — CI checks this
(`scripts/validate_registry.py`) and fails the pull request if they drift.
Pin by the full commit SHA, never by branch alone: the branch moves, the
pin does not.

Also add your row to the catalog table in `README.md` in the same pull
request.

## 5. Every new version repeats step 4

Each release is a new pull request that moves `version` and the pinned
SHA together, in both files. No silent updates: if the catalog still says
the old version, users keep installing the old version, by design. Notify
the store maintainer when your pull request is up so it can be reviewed
and promoted `Dev` → `UAT` → `Prod`.

## 6. Public means public

Nothing internal goes in your skill, your README, or your catalog entry:
no internal references, no secrets or tokens, no employer details, no
private paths or hostnames. If a value would embarrass you on a public
page, it does not belong in the bundle.
