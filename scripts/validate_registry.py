"""Validate the skill catalog: marketplace.json and registry.json.

Both files describe the same catalog for different consumers, so they must
agree entry for entry: same names, same versions, same pinned commits.
Exits non-zero with one clear message per problem when they do not.
"""

import json
import re
import sys
from pathlib import Path

SHA_PATTERN = re.compile(r"^[0-9a-f]{40}$")
REPO_PATTERN = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")

ROOT = Path(__file__).resolve().parent.parent
MARKETPLACE_PATH = ROOT / ".claude-plugin" / "marketplace.json"
REGISTRY_PATH = ROOT / "registry.json"


def load_json(path, errors):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append(f"{path.name}: file not found at {path}")
    except json.JSONDecodeError as exc:
        errors.append(f"{path.name}: invalid JSON: {exc}")
    return None


def check_marketplace(data, errors):
    """Return {name: plugin entry} for the marketplace catalog."""
    plugins = {}
    if not isinstance(data, dict):
        errors.append("marketplace.json: top level must be an object")
        return plugins
    if not data.get("name"):
        errors.append("marketplace.json: missing 'name'")
    owner = data.get("owner")
    if not isinstance(owner, dict) or not owner.get("name"):
        errors.append("marketplace.json: 'owner' must be an object with a name")
    entries = data.get("plugins")
    if not isinstance(entries, list):
        errors.append("marketplace.json: 'plugins' must be a list")
        return plugins
    for entry in entries:
        name = entry.get("name") if isinstance(entry, dict) else None
        if not name:
            errors.append(f"marketplace.json: plugin entry without a name: {entry!r}")
            continue
        if name in plugins:
            errors.append(f"marketplace.json: duplicate plugin name '{name}'")
        plugins[name] = entry
        for field in ("description", "version"):
            if not entry.get(field):
                errors.append(f"marketplace.json: '{name}' is missing '{field}'")
        source = entry.get("source")
        if not isinstance(source, dict) or source.get("source") != "github":
            errors.append(
                f"marketplace.json: '{name}' source must be a github source object"
            )
            continue
        repo = source.get("repo", "")
        if not REPO_PATTERN.match(repo):
            errors.append(
                f"marketplace.json: '{name}' source.repo '{repo}' "
                "is not in owner/repo form"
            )
        if not source.get("ref"):
            errors.append(f"marketplace.json: '{name}' source is missing 'ref'")
        sha = source.get("sha", "")
        if not SHA_PATTERN.match(sha):
            errors.append(
                f"marketplace.json: '{name}' source.sha '{sha}' "
                "is not a full 40-character commit SHA"
            )
    return plugins


def check_registry(data, errors):
    """Return {name: skill entry} for the generic registry index."""
    skills = {}
    if not isinstance(data, dict):
        errors.append("registry.json: top level must be an object")
        return skills
    if data.get("schemaVersion") != 1:
        errors.append("registry.json: 'schemaVersion' must be 1")
    if not data.get("name"):
        errors.append("registry.json: missing 'name'")
    entries = data.get("skills")
    if not isinstance(entries, list):
        errors.append("registry.json: 'skills' must be a list")
        return skills
    required = (
        "name",
        "version",
        "description",
        "repository",
        "ref",
        "commit",
        "path",
        "license",
        "homepage",
    )
    for entry in entries:
        name = entry.get("name") if isinstance(entry, dict) else None
        if not name:
            errors.append(f"registry.json: skill entry without a name: {entry!r}")
            continue
        if name in skills:
            errors.append(f"registry.json: duplicate skill name '{name}'")
        skills[name] = entry
        for field in required:
            if not entry.get(field):
                errors.append(f"registry.json: '{name}' is missing '{field}'")
        repo = entry.get("repository", "")
        if repo and not REPO_PATTERN.match(repo):
            errors.append(
                f"registry.json: '{name}' repository '{repo}' "
                "is not in owner/repo form"
            )
        commit = entry.get("commit", "")
        if commit and not SHA_PATTERN.match(commit):
            errors.append(
                f"registry.json: '{name}' commit '{commit}' "
                "is not a full 40-character commit SHA"
            )
    return skills


def check_agreement(plugins, skills, errors):
    for name in sorted(set(plugins) - set(skills)):
        errors.append(f"catalog: '{name}' is in marketplace.json but not registry.json")
    for name in sorted(set(skills) - set(plugins)):
        errors.append(f"catalog: '{name}' is in registry.json but not marketplace.json")
    for name in sorted(set(plugins) & set(skills)):
        plugin, skill = plugins[name], skills[name]
        if plugin.get("version") != skill.get("version"):
            errors.append(
                f"catalog: '{name}' version mismatch: marketplace "
                f"{plugin.get('version')!r} vs registry {skill.get('version')!r}"
            )
        sha = (plugin.get("source") or {}).get("sha")
        if sha != skill.get("commit"):
            errors.append(
                f"catalog: '{name}' commit mismatch: marketplace sha {sha!r} "
                f"vs registry commit {skill.get('commit')!r}"
            )
        repo = (plugin.get("source") or {}).get("repo")
        if repo != skill.get("repository"):
            errors.append(
                f"catalog: '{name}' repository mismatch: marketplace {repo!r} "
                f"vs registry {skill.get('repository')!r}"
            )


def validate(marketplace, registry):
    """Return a list of error strings; empty means the catalog is valid."""
    errors = []
    plugins = check_marketplace(marketplace, errors)
    skills = check_registry(registry, errors)
    check_agreement(plugins, skills, errors)
    return errors


def main():
    errors = []
    marketplace = load_json(MARKETPLACE_PATH, errors)
    registry = load_json(REGISTRY_PATH, errors)
    if marketplace is not None and registry is not None:
        errors.extend(validate(marketplace, registry))
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"catalog validation failed: {len(errors)} problem(s)", file=sys.stderr)
        return 1
    count = len(registry.get("skills", []))
    print(f"catalog OK: {count} skill(s), marketplace and registry agree")
    return 0


if __name__ == "__main__":
    sys.exit(main())
