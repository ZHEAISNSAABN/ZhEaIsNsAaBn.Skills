"""Unit tests for scripts/validate_registry.py (unittest style)."""

import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import validate_registry

SHA = "a" * 40
OTHER_SHA = "b" * 40


def empty_marketplace():
    return {
        "name": "zheaisnsaabn",
        "owner": {"name": "Hassan Mohamed Ragai", "url": "https://hassanragai.dev"},
        "description": "Public catalog of ZhEaIsNsAaBn agent skills and plugins.",
        "plugins": [],
    }


def empty_registry():
    return {"schemaVersion": 1, "name": "zheaisnsaabn", "skills": []}


def one_entry_catalog():
    marketplace = empty_marketplace()
    marketplace["plugins"] = [
        {
            "name": "example-skill",
            "description": "An example skill.",
            "version": "1.0.0",
            "source": {
                "source": "github",
                "repo": "ZHEAISNSAABN/ExampleSkill",
                "ref": "Prod",
                "sha": SHA,
            },
        }
    ]
    registry = empty_registry()
    registry["skills"] = [
        {
            "name": "example-skill",
            "version": "1.0.0",
            "description": "An example skill.",
            "repository": "ZHEAISNSAABN/ExampleSkill",
            "ref": "Prod",
            "commit": SHA,
            "path": "skills/example-skill",
            "license": "MIT",
            "homepage": "https://github.com/ZHEAISNSAABN/ExampleSkill",
        }
    ]
    return marketplace, registry


class ValidateRegistryTest(unittest.TestCase):
    def test_valid_empty_catalog(self):
        errors = validate_registry.validate(empty_marketplace(), empty_registry())
        self.assertEqual(errors, [])

    def test_valid_one_entry_catalog(self):
        marketplace, registry = one_entry_catalog()
        self.assertEqual(validate_registry.validate(marketplace, registry), [])

    def test_sha_mismatch_between_files(self):
        marketplace, registry = one_entry_catalog()
        registry["skills"][0]["commit"] = OTHER_SHA
        errors = validate_registry.validate(marketplace, registry)
        self.assertTrue(any("commit mismatch" in e for e in errors), errors)

    def test_version_mismatch_between_files(self):
        marketplace, registry = one_entry_catalog()
        registry["skills"][0]["version"] = "1.0.1"
        errors = validate_registry.validate(marketplace, registry)
        self.assertTrue(any("version mismatch" in e for e in errors), errors)

    def test_duplicate_name(self):
        marketplace, registry = one_entry_catalog()
        marketplace["plugins"].append(copy.deepcopy(marketplace["plugins"][0]))
        errors = validate_registry.validate(marketplace, registry)
        self.assertTrue(any("duplicate" in e for e in errors), errors)

    def test_bad_sha(self):
        marketplace, registry = one_entry_catalog()
        marketplace["plugins"][0]["source"]["sha"] = "abc123"
        registry["skills"][0]["commit"] = "abc123"
        errors = validate_registry.validate(marketplace, registry)
        self.assertTrue(any("40-character" in e for e in errors), errors)

    def test_entry_in_only_one_file(self):
        marketplace, registry = one_entry_catalog()
        registry["skills"] = []
        errors = validate_registry.validate(marketplace, registry)
        self.assertTrue(any("not registry.json" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
