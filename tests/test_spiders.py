"""Offline tests for the spider parse logic in both projects."""

import feedparser
import pytest
from scrapy.http import HtmlResponse, XmlResponse

from articles.items import ArticleItem
from articles.spiders.url_spider import ArticleSpider
from rss.items import RssItem
from rss.spiders.url_spider import RssSpider

RSS_BODY = b"""<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0">
  <channel>
    <title>Example Feed</title>
    <link>http://feeds.example.com/</link>
    <description>Synthetic feed used by the test suite</description>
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

SPIDERS = [
    pytest.param(RssSpider, RssItem, id="rss"),
    pytest.param(ArticleSpider, ArticleItem, id="articles"),
]


def make_response(
    body: bytes, response_cls=XmlResponse, url="http://feeds.example.com/rss.xml"
):
    return response_cls(url=url, body=body)


@pytest.mark.parametrize(("spider_cls", "item_cls"), SPIDERS)
@pytest.mark.parametrize("body", [RSS_BODY, ATOM_BODY], ids=["rss2.0", "atom"])
def test_parse_item_yields_item_for_feed(spider_cls, item_cls, body):
    spider = spider_cls()
    response = make_response(body)

    items = list(spider.parse_item(response))

    assert len(items) == 1
    item = items[0]
    assert isinstance(item, item_cls)
    assert item["url"] == response.url


@pytest.mark.parametrize(("spider_cls", "item_cls"), SPIDERS)
def test_parse_item_ignores_plain_html(spider_cls, item_cls):
    spider = spider_cls()
    response = make_response(HTML_BODY, HtmlResponse, url="http://feeds.example.com/")

    assert list(spider.parse_item(response)) == []


@pytest.mark.parametrize(("spider_cls", "item_cls"), SPIDERS)
def test_parse_item_swallows_and_logs_parser_errors(spider_cls, item_cls, monkeypatch):
    def boom(body):
        raise ValueError("synthetic parser failure")

    monkeypatch.setattr(feedparser, "parse", boom)
    spider = spider_cls()
    response = make_response(RSS_BODY)

    assert list(spider.parse_item(response)) == []


@pytest.mark.parametrize(("spider_cls", "item_cls"), SPIDERS)
def test_domain_argument_overrides_start_urls(spider_cls, item_cls):
    spider = spider_cls(domain="example.com")

    assert spider.start_urls == ["http://example.com"]
    # The crawl must stay on (and not be offsite-filtered away from) the
    # requested domain, so allowed_domains has to follow start_urls.
    assert spider.allowed_domains == ["example.com"]


@pytest.mark.parametrize(("spider_cls", "item_cls"), SPIDERS)
def test_without_domain_argument_start_urls_are_preserved(spider_cls, item_cls):
    spider = spider_cls()

    assert len(spider.start_urls) == 242
    assert all(url.startswith("http://") for url in spider.start_urls)
    # Regression guard: a missing -a domain=... argument used to leave
    # start_urls == ["http://None"].
    assert "http://None" not in spider.start_urls


@pytest.mark.parametrize(("spider_cls", "item_cls"), SPIDERS)
def test_allowed_domains_match_start_urls(spider_cls, item_cls):
    assert [f"http://{d}" for d in spider_cls.allowed_domains] == list(
        spider_cls.start_urls
    )
