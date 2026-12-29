# ZhEaIsNsAaBn Skills

Public catalog of ZhEaIsNsAaBn agent skills and plugins.

This repository is a storefront, not a skill itself. It holds two catalog
files that point at skills living in their own repositories:

- [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json) — a
  Claude Code plugin marketplace. Add it once, then install any listed
  plugin by name.
- [`registry.json`](registry.json) — a generic index of the same skills
  (name, version, repository, pinned commit, license) for other tools.

Every entry is pinned to an exact commit in the skill's own repository, so
what you install is exactly the version the catalog lists — never whatever
happens to be on a branch today.

## Install

Claude Code:

```bash
claude plugin marketplace add ZHEAISNSAABN/ZhEaIsNsAaBn.Skills
claude plugin install <name>@zheaisnsaabn
```

Other agents (per skill, from the skill's own repository):

```bash
npx skills add <owner>/<repo>
```

## Catalog

| Name | Version | Description | Repository |
| --- | --- | --- | --- |
| search-unsearchable | 2.5.4 | Taxonomy-first search skill: Phase 0 map, category enumeration, deep search opening pages, relations verification, coverage gate and counted diagnostic. | [ZhEaIsNsAaBn.SearchUnsearchable](https://github.com/ZHEAISNSAABN/ZhEaIsNsAaBn.SearchUnsearchable) |
| branding-maker | 0.1.15 | Brand naming and logo maker with evidence gates | [ZhEaIsNsAaBn.BrandingMaker](https://github.com/ZHEAISNSAABN/ZhEaIsNsAaBn.BrandingMaker) |
| slopthreshold-review | 2.9.1 | SlopThreshold Review (Core): senior-level code review for .NET, Python, Angular, React, React Native and Astro, with a tiered style guide and judgment-only findings. Sonar and ZhEaIsNsAaBn editions ride in the same bundle under skills/. | [ZhEaIsNsAaBn.SlopThreshold](https://github.com/ZHEAISNSAABN/ZhEaIsNsAaBn.SlopThreshold) |

## Publish your skill here

Skill owners: see [PUBLISHING.md](PUBLISHING.md) for the bundle layout,
the quality gates your own repository must run, and how to add or update
your catalog entry. Every new version is a new pull request that moves the
version and the pinned commit together.

## Quality gates

This repository contains catalog JSON only; entries point at external
repositories, so there is no skill code here for a skill scanner to scan.
Instead, CI validates both catalog files and their agreement with each
other (`scripts/validate_registry.py`), runs the unit tests, and runs
SlopThreshold (`zh check`) on every pull request and on pushes to `Dev`,
`UAT`, and `Prod`. Each listed skill runs its own gates — tests,
SlopThreshold, and SkillSpector — in its own repository before it is
listed here; see [PUBLISHING.md](PUBLISHING.md).

## Branches

`Dev` → `UAT` → `Prod`. The released catalog is `Prod`; install from there.
Catalog changes arrive as pull requests into `Dev` and are promoted.

## License

MIT — see [LICENSE](LICENSE). Each listed skill carries its own license in
its own repository; the catalog records it per entry.
