import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

SITE = Path(__file__).parent / "site"


class Page(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.elements = []
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))

    def tags(self, name):
        return [attrs for tag, attrs in self.elements if tag == name]

    @property
    def ids(self):
        return [attrs["id"] for _, attrs in self.elements if "id" in attrs]


def read(name):
    return (SITE / name).read_text(encoding="utf-8")


class SiteTests(unittest.TestCase):
    def setUp(self):
        self.html = read("index.html")
        self.css = read("styles.css")
        self.js = read("script.js")
        self.page = Page(self.html)

    def test_sections_exist(self):
        for tag in ("header", "nav", "footer"):
            self.assertEqual(len(self.page.tags(tag)), 1, tag)
        for section_id in ("home", "bottles", "locations", "contact"):
            self.assertIn(section_id, self.page.ids)

    def test_four_featured_cards(self):
        cards = [a for a in self.page.tags("article") if "card" in a.get("class", "").split()]
        self.assertEqual(len(cards), 4)

    def test_ids_are_unique_and_links_resolve(self):
        ids = self.page.ids
        self.assertEqual(len(ids), len(set(ids)))
        for link in self.page.tags("a"):
            self.assertIn(link["href"].lstrip("#"), ids)

    def test_script_only_uses_ids_that_exist(self):
        for element_id in re.findall(r'getElementById\("([^"]+)"\)', self.js):
            self.assertIn(element_id, self.page.ids)

    def test_no_external_resources(self):
        for source in (self.html, self.css, self.js):
            self.assertNotRegex(source, r"""(https?:)?//[\w-]+\.|@import""")
        self.assertEqual([a["src"] for a in self.page.tags("script")], ["script.js"])
        self.assertEqual([a["href"] for a in self.page.tags("link")], ["styles.css"])
        self.assertEqual(self.page.tags("img"), [])

    def test_age_check(self):
        for element_id in ("age-gate", "age-yes", "age-no", "age-denied"):
            self.assertIn(element_id, self.page.ids)
        self.assertIn("21 or older", self.html)
        self.assertIn("localStorage", self.js)

    def test_hamburger_menu_is_wired_to_the_nav(self):
        toggle = next(a for a in self.page.tags("button") if a.get("id") == "menu-toggle")
        self.assertEqual(toggle["aria-controls"], "menu")
        self.assertEqual(toggle["aria-expanded"], "false")

    def test_reduced_motion_is_respected(self):
        self.assertIn("prefers-reduced-motion: reduce", self.css)


if __name__ == "__main__":
    unittest.main()
