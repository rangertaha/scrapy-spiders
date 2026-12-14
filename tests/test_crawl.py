import json
import subprocess
import sys
import threading
from collections.abc import Iterator
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
from scrapy.http import HtmlResponse

from feedspiders.spiders.rss import RssSpider

FEED = (
    '<?xml version="1.0"?><rss version="2.0"><channel><title>t</title>'
    "<link>http://example.com/</link><description>d</description></channel></rss>"
)

INDEX = """<html>
<head>
  <link rel="alternate" type="application/rss+xml" href="/head.xml">
  <link rel="stylesheet" href="/style.css">
  <link rel="manifest" href="/site.webmanifest">
</head>
<body>
  <a href="/news.rss">News</a>
  <a href="/atom.xml">Atom</a>
  <a href="/about.html">About</a>
</body>
</html>"""


def test_link_extractor_finds_feed_links() -> None:
    response = HtmlResponse(
        url="http://example.com/", body=INDEX.encode(), encoding="utf-8"
    )
    urls = {
        link.url
        for rule in RssSpider.rules
        for link in rule.link_extractor.extract_links(response)
    }

    assert urls == {
        "http://example.com/head.xml",
        "http://example.com/news.rss",
        "http://example.com/atom.xml",
        "http://example.com/about.html",
    }


@pytest.fixture
def site(tmp_path: Path) -> Iterator[str]:
    root = tmp_path / "site"
    root.mkdir()
    (root / "index.html").write_text(INDEX)
    (root / "about.html").write_text("<html><body>About</body></html>")
    (root / "style.css").write_text("body {}")
    for name in ("head.xml", "news.rss", "atom.xml"):
        (root / name).write_text(FEED)

    handler = partial(SimpleHTTPRequestHandler, directory=str(root))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        server.server_close()


def crawl(site: str, cwd: Path, *args: str) -> None:
    result = subprocess.run(
        [sys.executable, "-m", "feedspiders", "crawl", "rss", "-a", f"domain={site}"]
        + ["-s", "ROBOTSTXT_OBEY=False", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "Deprecat" not in result.stderr


def test_crawl_writes_feeds(site: str, tmp_path: Path) -> None:
    crawl(site, tmp_path)

    lines = (tmp_path / "urls.jl").read_text().splitlines()
    assert sorted(json.loads(line)["url"] for line in lines) == [
        f"http://{site}/atom.xml",
        f"http://{site}/head.xml",
        f"http://{site}/news.rss",
    ]


def test_output_option_replaces_urls_jl(site: str, tmp_path: Path) -> None:
    crawl(site, tmp_path, "-O", "feeds.csv")

    assert not (tmp_path / "urls.jl").exists()
    assert len((tmp_path / "feeds.csv").read_text().splitlines()) == 4
