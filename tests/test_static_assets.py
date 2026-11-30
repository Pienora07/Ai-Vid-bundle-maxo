import json
import pathlib
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE_URL = "https://pienora07.github.io/Ai-Vid-bundle-maxo/"


class MetadataParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta = {}
        self.canonical = []
        self.json_ld = []
        self._in_json_ld = False
        self._json_text = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta":
            key = attrs.get("name") or attrs.get("property")
            if key:
                self.meta[key] = attrs.get("content", "")
        elif tag == "link" and attrs.get("rel") == "canonical":
            self.canonical.append(attrs.get("href", ""))
        elif tag == "script" and attrs.get("type") == "application/ld+json":
            self._in_json_ld = True
            self._json_text = []

    def handle_data(self, data):
        if self._in_json_ld:
            self._json_text.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self._in_json_ld:
            self.json_ld.append(json.loads("".join(self._json_text)))
            self._in_json_ld = False


class StaticSiteAssetsTest(unittest.TestCase):
    def test_sitemap_is_valid_and_lists_the_public_pages(self):
        root = ET.parse(ROOT / "sitemap.xml").getroot()
        namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locations = [node.text for node in root.findall("sm:url/sm:loc", namespace)]
        self.assertEqual(locations, [BASE_URL, BASE_URL + "discover.html"])

    def test_robots_allows_indexing_and_advertises_sitemap(self):
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("User-agent: *", robots)
        self.assertIn("Allow: /", robots)
        self.assertIn(BASE_URL + "sitemap.xml", robots)

    def test_premium_styles_include_responsive_and_accessibility_rules(self):
        css = (ROOT / "premium.css").read_text(encoding="utf-8")
        self.assertIn("@media (max-width: 600px)", css)
        self.assertIn("@media (prefers-reduced-motion: reduce)", css)
        self.assertIn("env(safe-area-inset-bottom)", css)
        self.assertIn("min-height: 44px", css)

    def test_discovery_page_has_unique_metadata_canonical_and_valid_structured_data(self):
        page = (ROOT / "discover.html").read_text(encoding="utf-8")
        parser = MetadataParser()
        parser.feed(page)
        self.assertIn("<title>AI Cartoon Videos &amp; Trending Shorts Packs | Ai bundle maxo</title>", page)
        self.assertTrue(parser.meta.get("description"))
        self.assertEqual(parser.canonical, [BASE_URL + "discover.html"])
        self.assertEqual(parser.meta.get("og:url"), BASE_URL + "discover.html")
        self.assertEqual(parser.meta.get("twitter:card"), "summary_large_image")
        self.assertEqual(parser.json_ld[0]["@type"], "WebPage")
        self.assertEqual(parser.json_ld[0]["breadcrumb"]["@type"], "BreadcrumbList")
        self.assertIn('href="./#bundleGrid"', page)


if __name__ == "__main__":
    unittest.main()
