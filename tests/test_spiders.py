from pathlib import Path

import feedparser
import pytest
from scrapy.http import HtmlResponse, XmlResponse
from scrapy.settings import Settings

from feedspiders.items import FeedItem
from feedspiders.spiders.rss import RssSpider, load_domains

RSS_BODY = b"""<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0">
  <channel>
    <title>Example Feed</title>
    <link>http://feeds.example.com/</link>
    <description>Test feed</description>
    <item>
      <title>First post</title>
      <link>http://feeds.example.com/first</link>
    </item>
  </channel>
</rss>
"""

ATOM_BODY = b"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>Example Atom Feed</title>
  <id>urn:uuid:00000000-0000-0000-0000-000000000000</id>
  <updated>2016-05-23T00:00:00Z</updated>
</feed>
"""

HTML_BODY = b"""<!DOCTYPE html>
<html>
  <head><title>Just a page</title></head>
  <body><p>No feed here.</p></body>
</html>
"""

FEED_URL = "http://feeds.example.com/rss.xml"


@pytest.mark.parametrize("body", [RSS_BODY, ATOM_BODY], ids=["rss", "atom"])
def test_parse_item_yields_feed(body: bytes) -> None:
    response = XmlResponse(url=FEED_URL, body=body)

    items = list(RssSpider().parse_item(response))

    assert items == [FeedItem(url=FEED_URL)]


def test_parse_item_ignores_html() -> None:
    response = HtmlResponse(url="http://feeds.example.com/", body=HTML_BODY)

    assert list(RssSpider().parse_item(response)) == []


def test_parse_item_logs_parser_errors(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    def fail(body: bytes) -> None:
        raise ValueError("bad document")

    monkeypatch.setattr(feedparser, "parse", fail)
    response = XmlResponse(url=FEED_URL, body=RSS_BODY)

    assert list(RssSpider().parse_item(response)) == []
    assert f"Failed to parse {FEED_URL}" in caplog.text


def test_domain_argument() -> None:
    spider = RssSpider(domain="example.com")

    assert spider.start_urls == ["http://example.com"]
    assert spider.allowed_domains == ["example.com"]


@pytest.mark.parametrize(
    ("domain", "host", "url"),
    [
        ("example.com:8080", "example.com", "http://example.com:8080"),
        ("https://Example.com/blog/", "example.com", "https://Example.com/blog/"),
        ("http://example.com", "example.com", "http://example.com"),
    ],
)
def test_domain_argument_with_port_or_url(domain: str, host: str, url: str) -> None:
    spider = RssSpider(domain=domain)

    assert spider.start_urls == [url]
    assert spider.allowed_domains == [host]


@pytest.mark.parametrize("domain", ["", "http://", "http:///feed.xml"])
def test_domain_argument_rejects_garbage(domain: str) -> None:
    with pytest.raises(ValueError, match="not a domain or URL"):
        RssSpider(domain=domain)


def test_start_url_that_is_a_feed() -> None:
    response = XmlResponse(url=FEED_URL, body=RSS_BODY)

    items = list(RssSpider(domain=FEED_URL).parse_start_url(response))

    assert items == [FeedItem(url=FEED_URL)]


def test_default_domains() -> None:
    spider = RssSpider()

    assert len(spider.start_urls) == 242
    assert spider.start_urls == [f"http://{d}" for d in spider.allowed_domains]


def test_load_domains_skips_blanks_and_repeats() -> None:
    domains = load_domains("google")

    assert "" not in domains
    assert len(domains) == len(set(domains))
    assert domains[0] == "10news.com"


def test_domains_argument_reads_a_file(tmp_path: Path) -> None:
    path = tmp_path / "sites.txt"
    path.write_text("example.com\n\n  example.org  \nexample.com\n")

    spider = RssSpider(domains=str(path))

    assert spider.allowed_domains == ["example.com", "example.org"]
    assert spider.start_urls == ["http://example.com", "http://example.org"]


def test_domains_argument_bundled_list() -> None:
    spider = RssSpider(domains="google")

    assert spider.allowed_domains == load_domains("google")
    assert len(spider.start_urls) > 6000


def test_domains_argument_missing_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        RssSpider(domains=str(tmp_path / "missing.txt"))


def test_default_feed() -> None:
    settings = Settings()

    RssSpider.update_settings(settings)

    assert settings.getdict("FEEDS") == {
        "urls.jl": {"format": "jsonlines", "mode": "overwrite"}
    }


def test_output_option_keeps_its_feed() -> None:
    settings = Settings()
    settings.set("FEEDS", {"feeds.csv": {"format": "csv"}}, priority="cmdline")

    RssSpider.update_settings(settings)

    assert list(settings.getdict("FEEDS")) == ["feeds.csv"]
