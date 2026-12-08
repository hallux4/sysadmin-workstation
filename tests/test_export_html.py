import json
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

from Tools.helpme.export_html import render_catalog


class ReferenceParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.command_ids = []
        self.external_scripts = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "details":
            self.command_ids.append(attributes["id"])
        if tag == "script" and "src" in attributes:
            self.external_scripts.append(attributes["src"])


class HtmlExportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        catalog_path = Path(__file__).resolve().parents[1] / "Documentation" / "commands.json"
        cls.catalog = json.loads(catalog_path.read_text(encoding="utf-8"))

    def test_includes_each_command_once_and_embeds_search(self):
        page = render_catalog(self.catalog)
        parser = ReferenceParser()
        parser.feed(page)
        self.assertEqual(
            Counter(parser.command_ids),
            Counter(entry["id"] for entry in self.catalog["entries"]),
        )
        self.assertEqual(parser.external_scripts, [])
        self.assertIn("jQuery v3.7.1", page)
        self.assertIn(f"{len(parser.command_ids)} commands", page)

    def test_escapes_catalog_content(self):
        entry = {
            **self.catalog["entries"][0],
            "id": 'test."quoted"',
            "name": "<command>",
            "detailed_description": '<script>alert("test")</script> & more',
        }
        page = render_catalog({"schema_version": 1, "entries": [entry]})
        self.assertIn('id="test.&quot;quoted&quot;"', page)
        self.assertIn("&lt;command&gt;", page)
        self.assertIn("&lt;script&gt;alert(&quot;test&quot;)&lt;/script&gt; &amp; more", page)
        self.assertNotIn(entry["detailed_description"], page)
