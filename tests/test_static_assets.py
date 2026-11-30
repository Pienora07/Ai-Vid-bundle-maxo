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
        self.title = []
        self._in_title = False
        self.json_ld = []
        self._in_json_ld = False
        self._json_text = []
        self.links = []
        self.images_without_alt = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta":
            key = attrs.get("name") or attrs.get("property")
            if key:
                self.meta[key] = attrs.get("content", "")
        elif tag == "link" and attrs.get("rel") == "canonical":
            self.canonical.append(attrs.get("href", ""))
        elif tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])
        elif tag == "img" and not attrs.get("alt", "").strip():
            self.images_without_alt += 1
        elif tag == "title":
            self._in_title = True
        elif tag == "script" and attrs.get("type") == "application/ld+json":
            self._in_json_ld = True
            self._json_text = []

    def handle_data(self, data):
        if self._in_title:
            self.title.append(data)
        if self._in_json_ld:
            self._json_text.append(data)

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "script" and self._in_json_ld:
            self.json_ld.append(json.loads("".join(self._json_text)))
            self._in_json_ld = False


class StaticSiteAssetsTest(unittest.TestCase):
    def test_sitemap_is_valid_and_lists_the_crawlable_public_pages(self):
        root = ET.parse(ROOT / "sitemap.xml").getroot()
        self.assertEqual(root.tag, "{http://www.sitemaps.org/schemas/sitemap/0.9}urlset")
        namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locations = [node.text for node in root.findall("sm:url/sm:loc", namespace)]
        self.assertEqual(locations, [BASE_URL, BASE_URL + "discover.html"])
        self.assertEqual(len(locations), len(set(locations)))

    def test_robots_allows_indexing_and_advertises_sitemap(self):
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("User-agent: *", robots)
        self.assertIn("Allow: /", robots)
        self.assertIn("Sitemap: " + BASE_URL + "sitemap.xml", robots)

    def test_premium_styles_include_responsive_and_accessibility_rules(self):
        css = (ROOT / "premium.css").read_text(encoding="utf-8")
        self.assertIn("@media (max-width: 600px)", css)
        self.assertIn("@media (prefers-reduced-motion: reduce)", css)
        self.assertIn("env(safe-area-inset-bottom)", css)
        self.assertIn("min-height: 44px", css)

    def test_discovery_page_metadata_and_schema_are_consistent(self):
        page = (ROOT / "discover.html").read_text(encoding="utf-8")
        parser = MetadataParser()
        parser.feed(page)
        canonical = BASE_URL + "discover.html"
        self.assertEqual(parser.title, ["AI Cartoon Videos & Trending Shorts Packs | Ai bundle maxo"])
        self.assertTrue(parser.meta.get("description"))
        self.assertEqual(parser.canonical, [canonical])
        self.assertEqual(parser.meta.get("og:url"), canonical)
        self.assertEqual(parser.meta.get("og:title"), parser.title[0])
        self.assertEqual(parser.meta.get("twitter:title"), parser.title[0])
        self.assertEqual(parser.meta.get("twitter:card"), "summary_large_image")
        self.assertEqual(parser.json_ld[0]["@type"], "WebPage")
        self.assertEqual(parser.json_ld[0]["url"], canonical)
        self.assertEqual(parser.json_ld[0]["breadcrumb"]["@type"], "BreadcrumbList")
        self.assertIn("./#bundleGrid", parser.links)
        self.assertEqual(parser.images_without_alt, 0)


if __name__ == "__main__":
    unittest.main()
