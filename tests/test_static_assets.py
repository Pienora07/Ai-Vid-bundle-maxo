import pathlib
import unittest
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[1]


class StaticSiteAssetsTest(unittest.TestCase):
    def test_sitemap_is_valid_and_points_at_the_live_site(self):
        root = ET.parse(ROOT / "sitemap.xml").getroot()
        namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locations = [node.text for node in root.findall("sm:url/sm:loc", namespace)]
        self.assertEqual(locations, ["https://pienora07.github.io/Ai-Vid-bundle-maxo/"])

    def test_robots_allows_indexing_and_advertises_sitemap(self):
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("User-agent: *", robots)
        self.assertIn("Allow: /", robots)
        self.assertIn("https://pienora07.github.io/Ai-Vid-bundle-maxo/sitemap.xml", robots)

    def test_premium_styles_include_responsive_and_accessibility_rules(self):
        css = (ROOT / "premium.css").read_text(encoding="utf-8")
        self.assertIn("@media (max-width: 600px)", css)
        self.assertIn("@media (prefers-reduced-motion: reduce)", css)
        self.assertIn("env(safe-area-inset-bottom)", css)
        self.assertIn("min-height: 44px", css)


if __name__ == "__main__":
    unittest.main()
