from collections.abc import Iterator
from importlib.resources import files
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import feedparser
from scrapy.http import Response
from scrapy.linkextractors import IGNORED_EXTENSIONS, LinkExtractor
from scrapy.settings import BaseSettings
from scrapy.spiders import CrawlSpider, Rule

from feedspiders.items import FeedItem

BUNDLED_LISTS = ("popular", "google")


def load_domains(source: str = "popular") -> list[str]:
    """Read a domain list, one domain per line, without blanks or repeats.

    ``source`` is the name of a bundled list (``popular`` or ``google``) or
    the path to a file.
    """
    if source in BUNDLED_LISTS:
        text = (
            files("feedspiders").joinpath("domains", f"{source}.txt").read_text("utf-8")
        )
    else:
        text = Path(source).read_text("utf-8")
    domains = (line.strip() for line in text.splitlines())
    return list(dict.fromkeys(d for d in domains if d))


def start_url(domain: str) -> tuple[str, str]:
    """Return the host and start URL for a ``-a domain=`` value.

    Takes a bare host, ``host:port`` or a full URL.
    """
    url = domain if "://" in domain else f"http://{domain}"
    host = urlsplit(url).hostname
    if not host:
        raise ValueError(f"not a domain or URL: {domain!r}")
    return host, url


class RssSpider(CrawlSpider):
    """Follows the links on each domain's front page and records the feeds."""

    name = "rss"

    # Scrapy ignores .rss links by default.
    _extensions = sorted(set(IGNORED_EXTENSIONS) - {"rss"})
    rules = (
        Rule(LinkExtractor(deny_extensions=_extensions), callback="parse_item"),
        Rule(
            LinkExtractor(
                restrict_xpaths='//link[@rel="alternate"]',
                tags=("link",),
                deny_extensions=_extensions,
            ),
            callback="parse_item",
        ),
    )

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

    def __init__(
        self,
        domain: str | None = None,
        domains: str = "popular",
        *args: Any,
        **kwargs: Any,
    ):
        super().__init__(*args, **kwargs)
        hosts = [domain] if domain is not None else load_domains(domains)
        starts = [start_url(d) for d in hosts]
        # OffsiteMiddleware matches hostnames only, so a port or scheme left
        # in allowed_domains would filter out every link.
        self.allowed_domains = list(dict.fromkeys(host for host, _ in starts))
        self.start_urls = [url for _, url in starts]

    def parse_start_url(self, response: Response, **kwargs: Any) -> Iterator[FeedItem]:
        """Check the start page too, for when ``-a domain=`` is a feed URL."""
        return self.parse_item(response)

    def parse_item(self, response: Response) -> Iterator[FeedItem]:
        """Yield a :class:`~feedspiders.items.FeedItem` if the page is a feed."""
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
