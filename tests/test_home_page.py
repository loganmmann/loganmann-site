import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

HOME = Path(__file__).resolve().parents[1]

IMPORT = re.compile(r"""(?:import|from)\s*["'](\.[^"']+)["']""")


class Refs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for name in ("href", "src"):
            if name in attrs:
                self.found.append((tag, attrs[name]))


def refs(page):
    parser = Refs()
    parser.feed(page.read_text(encoding="utf-8"))
    return parser.found


def target(page, url):
    return (page.parent / urlsplit(url).path).resolve()


def is_relative(url):
    parts = urlsplit(url)
    return not parts.scheme and not parts.netloc and not url.startswith("/")


def local_assets(page):
    return [url for tag, url in refs(page) if tag in ("link", "script", "img") and is_relative(url)]


def iframe_src():
    iframes = [url for tag, url in refs(HOME / "index.html") if tag == "iframe"]
    assert len(iframes) == 1
    return iframes[0]


def start_planning_href():
    match = re.search(r'<a\b[^>]*href="([^"]+)"[^>]*>\s*Start planning', (HOME / "index.html").read_text(encoding="utf-8"))
    assert match, "Start planning link not found"
    return match.group(1)


def test_iframe_points_at_the_map_in_embed_mode():
    url = iframe_src()
    assert url == "/triplog/?embed"
    assert urlsplit(url).query == "embed"


def test_start_planning_opens_the_map():
    assert start_planning_href() == "/triplog/"


def test_home_page_assets_exist():
    page = HOME / "index.html"
    found = local_assets(page)
    assert "home.css" in found and "js/home.js" in found
    for url in found:
        assert target(page, url).is_file(), url


def test_home_page_modules_exist():
    seen, queue = set(), [HOME / "js" / "home.js"]
    while queue:
        module = queue.pop()
        if module in seen:
            continue
        assert module.is_file(), module
        seen.add(module)
        for url in IMPORT.findall(module.read_text(encoding="utf-8")):
            queue.append((module.parent / url).resolve())
    assert {path.name for path in seen} >= {"home.js", "theme.js", "trips.js", "columns.js", "cover.js", "nav.js", "landing.js"}


def test_trips_json_and_photos_exist():
    trips_json = HOME / "trips" / "trips.json"
    assert trips_json.is_file()
    for trip in json.loads(trips_json.read_text(encoding="utf-8")):
        assert (HOME / "trips" / "photos" / trip["photo"]).is_file(), trip["photo"]


def test_home_js_reads_trips_from_the_trips_folder():
    text = (HOME / "js" / "home.js").read_text(encoding="utf-8")
    assert 'TRIPS_URL = "trips/trips.json"' in text
    assert 'PHOTOS = "trips/photos/"' in text


def test_home_top_bar_links_reach_the_sections():
    page = (HOME / "index.html").read_text(encoding="utf-8")
    assert re.search(r'<a id="navWork" href="#my-trips">My Work</a>', page)
    assert re.search(r'<a id="navTrip" href="#trip-log">Trip Log</a>', page)
    assert re.search(r'<section class="trips" id="my-trips"', page)
    assert re.search(r'<div class="hero" id="trip-log"', page)
    assert page.count('id="my-trips"') == 1 and page.count('id="trip-log"') == 1


def test_home_page_has_no_sidebar():
    page = (HOME / "index.html").read_text(encoding="utf-8")
    assert 'class="site"' not in page
    assert not (HOME / "js" / "sidebar.js").exists()


def test_smooth_scrolling_is_off_for_reduced_motion():
    css = (HOME / "home.css").read_text(encoding="utf-8")
    assert "@media (prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}}" in css
    assert css.count("scroll-behavior") == 1
