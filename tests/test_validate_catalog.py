import unittest

from Tools.helpme.validate_catalog import validate_catalog


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.entry = {
            "id": "bash.bashconfig",
            "name": "bashconfig",
            "platform": "bash",
            "category": "Reference",
            "type": "alias",
            "description": "Open the Bash configuration directory.",
            "detailed_description": "Change the current directory to ~/.bashrc.d.",
            "syntax": "bashconfig",
            "examples": ["bashconfig"],
            "notes": [],
        }

    def test_accepts_valid_catalog(self):
        validate_catalog({"schema_version": 1, "entries": [self.entry]})

    def test_rejects_duplicate_id(self):
        catalog = {
            "schema_version": 1,
            "entries": [self.entry, self.entry.copy()],
        }
        with self.assertRaisesRegex(ValueError, "Duplicate command ID"):
            validate_catalog(catalog)
