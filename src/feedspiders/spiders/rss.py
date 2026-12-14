from collections.abc import Iterator
from importlib.resources import files
from typing import Any

import feedparser
from scrapy.http import Response
from scrapy.linkextractors import LinkExtractor
from scrapy.settings import BaseSettings
from scrapy.spiders import CrawlSpider, Rule

from feedspiders.items import FeedItem


def load_domains(name: str = "popular") -> list[str]:
    """Return the bundled domain list ``name``, without blanks or repeats."""
    text = files("feedspiders").joinpath("domains", f"{name}.txt").read_text("utf-8")
    domains = (line.strip() for line in text.splitlines())
    return list(dict.fromkeys(d for d in domains if d))


class RssSpider(CrawlSpider):
    """Follows the links on each domain's front page and records the feeds."""

    name = "rss"

    rules = (Rule(LinkExtractor(allow=(".*",)), callback="parse_item"),)

    @classmethod
    def update_settings(cls, settings: BaseSettings) -> None:
        super().update_settings(settings)
        # Set here rather than in settings.py: Scrapy merges -o/-O into FEEDS
        # instead of replacing it, which would always write urls.jl too.
        if not settings.getdict("FEEDS"):
            settings.set(
                "FEEDS",
                {"urls.jl": {"format": "jsonlines", "mode": "overwrite"}},
                priority="spider",
            )

    def __init__(self, domain: str | None = None, *args: Any, **kwargs: Any):
        super().__init__(*args, **kwargs)
        domains = [domain] if domain is not None else load_domains()
        self.allowed_domains = domains
        self.start_urls = [f"http://{d}" for d in domains]

    def parse_item(self, response: Response) -> Iterator[FeedItem]:
        try:
            page = feedparser.parse(response.body)
        except Exception:
            self.logger.exception("Failed to parse %s", response.url)
            return
        # feedparser reports ordinary HTML as well-formed (bozo == 0); only
        # real RSS/Atom documents get a version.
        if page.bozo == 0 and page.version:
            self.logger.info("Found feed: %s", response.url)
            yield FeedItem(url=response.url)
