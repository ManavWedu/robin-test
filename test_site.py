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


def luminance(color):
    channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(first, second):
    light, dark = sorted((luminance(first), luminance(second)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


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
            if not link["href"].startswith(("tel:", "mailto:")):
                self.assertIn(link["href"].lstrip("#"), ids)

    def test_script_only_uses_ids_that_exist(self):
        for element_id in re.findall(r'getElementById\("([^"]+)"\)', self.js):
            self.assertIn(element_id, self.page.ids)

    def test_no_external_resources(self):
        for source in (self.html, self.css, self.js):
            self.assertNotRegex(source, r"""(https?:)?//[\w-]+\.|@import""")
        self.assertEqual([a["src"] for a in self.page.tags("script")], ["script.js"])
        self.assertEqual([a["href"] for a in self.page.tags("link")], ["favicon.svg", "styles.css"])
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

    def test_text_is_readable_on_its_background(self):
        colors = dict(re.findall(r"--([\w-]+):\s*(#[0-9a-f]{6});", self.css))
        pairs = [(fg, bg) for fg in ("text", "muted", "accent") for bg in ("bg", "surface")]
        for foreground, background in pairs:
            with self.subTest(foreground=foreground, background=background):
                # 4.5:1 is the WCAG AA minimum for body text.
                self.assertGreaterEqual(contrast(colors[foreground], colors[background]), 4.5)

    def test_homepage_heading(self):
        heading = re.search(r'<h1 id="hero-title">(.*?)</h1>', self.html, re.S).group(1)
        self.assertEqual(" ".join(re.sub(r"<[^>]+>", " ", heading).split()), "Good spirits, great company.")

    def test_homepage_button_text(self):
        self.assertIn('<a class="button" href="#bottles">Shop now</a>', self.html)

    def test_heading_then_button_slide_up_after_the_age_check(self):
        self.assertRegex(self.css, r"\.js\.age-ok \.hero-copy > h1,\s*\.js\.age-ok \.hero-copy > \.button \{\s*animation-name: fade-up;")
        self.assertRegex(self.css, r"\.js\.age-ok \.hero-copy > \.button \{\s*animation-delay: 0\.4s;")

    def test_cards_appear_in_turn_after_the_age_check(self):
        self.assertIn("revealInTurn(entry.target)", self.js)
        self.assertEqual(self.js.count("setUpReveal();"), 2)

    def test_card_lift_only_applies_where_hovering_is_possible(self):
        hover = self.css.index("@media (hover: hover)")
        self.assertGreater(self.css.index(".card:hover"), hover)

    def test_button_glows_slowly(self):
        self.assertRegex(self.css, r"\.hero \.button::after \{[^}]*animation: glow 4s ease-in-out infinite;")

    def test_footer_text(self):
        footer = re.search(r"<footer[^>]*>(.*?)</footer>", self.html, re.S).group(1)
        self.assertIn("<p>Cheers from our shop</p>", footer)

    def test_visit_us_hours_sit_above_the_footer(self):
        section = re.search(r'<section[^>]*id="visit".*?</section>', self.html, re.S)
        self.assertIn('<h2 id="visit-title">Visit us</h2>', section.group(0))
        self.assertIn("<p>Hours differ by shop.</p>", section.group(0))
        self.assertIn('<a class="shop-link" href="#locations">', section.group(0))
        self.assertNotIn("11 am to 9 pm", self.html)
        self.assertRegex(self.html[section.end():], r"^\s*</main>\s*<footer")

    def test_gift_cards_sit_above_visit_us(self):
        section = re.search(r'<section[^>]*id="gift-cards".*?</section>', self.html, re.S)
        self.assertIn('<h2 id="gift-cards-title">Gift cards</h2>', section.group(0))
        self.assertIn("<p>Gift cards are available in all our shops.</p>", section.group(0))
        self.assertIn('<a class="shop-link" href="#locations">Find a shop</a>', section.group(0))
        self.assertRegex(self.html[section.end():], r'^\s*<section[^>]*id="visit"')

    def test_accent_is_forest_green_without_wine_red_leftovers(self):
        self.assertIn("--accent: #1f4d32;", self.css)
        old_colours = ("#7a1f33", "#c4677a", "#d8aab0", "#f3e0dc", "#f1d9d6", "74 20 34")
        for old in old_colours:
            self.assertNotIn(old, self.html + self.css)

    def test_phone_numbers_and_email_can_be_tapped(self):
        links = re.findall(r'<a class="contact-link" href="([^"]+)">([^<]+)</a>', self.html)
        self.assertEqual(links, [
            ("tel:+15550102140", "(555) 010-2140"),
            ("tel:+15550107712", "(555) 010-7712"),
            ("tel:+15550103968", "(555) 010-3968"),
            ("mailto:hello@oakandember.example", "hello@oakandember.example"),
        ])
        self.assertRegex(self.css, r"\.contact-link \{[^}]*display: inline-block;\s*padding-block: 0\.65rem;")

    def test_skip_link_comes_first_and_targets_the_content(self):
        first = self.page.tags("a")[0]
        self.assertEqual((first["class"], first["href"]), ("skip-link", "#main"))
        main = self.page.tags("main")[0]
        self.assertEqual((main["id"], main["tabindex"]), ("main", "-1"))
        self.assertRegex(self.css, r"\.skip-link:focus \{\s*transform: none;")

    def test_focus_moves_to_the_content_after_the_age_check(self):
        self.assertRegex(self.js, r'page\.inert = false;[^}]*getElementById\("main"\)\.focus\(')

    def test_search_and_link_preview_details(self):
        title = re.search(r"<title>(.*?)</title>", self.html).group(1)
        self.assertIn("Whiskey", title)
        metas = self.page.tags("meta")
        description = next(m["content"] for m in metas if m.get("name") == "description")
        self.assertIn("made-up", description)
        og = {m["property"]: m["content"] for m in metas if "property" in m}
        self.assertEqual(og["og:title"], title.replace("&amp;", "&"))
        self.assertEqual(og["og:description"], description)
        self.assertTrue((SITE / "favicon.svg").is_file())

    def test_top_menu_links_to_gift_cards_and_visit_us(self):
        menu = re.search(r'<nav id="menu".*?</nav>', self.html, re.S).group(0)
        links = re.findall(r'<a href="#([\w-]+)">([^<]+)</a>', menu)
        self.assertEqual(links, [
            ("home", "Home"),
            ("bottles", "Bottles"),
            ("locations", "Locations"),
            ("gift-cards", "Gift cards"),
            ("visit", "Visit us"),
            ("contact", "Contact"),
        ])

    def test_reduced_motion_is_respected(self):
        self.assertIn("prefers-reduced-motion: reduce", self.css)

    def test_bottle_search_markup(self):
        self.assertIn("bottle-search", self.page.ids)
        self.assertIn("bottle-search-label", self.page.ids)
        label = next(a for a in self.page.tags("label") if a.get("id") == "bottle-search-label")
        self.assertEqual(label["for"], "bottle-search")
        search = next(a for a in self.page.tags("input") if a.get("id") == "bottle-search")
        self.assertEqual(search.get("type"), "search")
        self.assertIn("bottles-title", search.get("aria-labelledby", "").split())

    def test_bottle_search_filters_cards_in_script(self):
        self.assertIn("setUpBottleSearch", self.js)
        self.assertIn('getElementById("bottle-search")', self.js)
        self.assertIn('getElementById("bottles-cards")', self.js)
        self.assertIn("bottle-search-empty", self.js)


if __name__ == "__main__":
    unittest.main()
